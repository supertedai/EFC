#!/usr/bin/env python3
"""TDL fase 1.2: vent på de 17 pool-jobbene (bestill_kule.sh), bestill en rad som
feiler én gang til med samme kode (PREREG §6), og kjør analyse_fase12.py fra
main når alt er ferdig. Morten 2026-12-10: «kjør analysen når radene er ferdige»."""
import json, os, re, subprocess, sys, time
D = "/opt/agent-work/tdl12-eps"
RP = "/opt/hermes-opus/efc-arbeid/regnepool.py"
PY = "/opt/venvs/t_6f7ae030/bin/python"
FRIST = time.time() + 3 * 86400
os.environ.update(REGN_KORT="t_6f7ae030", REGN_MODELL="claude-opus-5-5")
logg = open(f"{D}/analyse.log", "a", buffering=1)
def log(*a): print(time.strftime("%FT%TZ", time.gmtime()), *a, file=logg)
def slutt(status):
    open(f"{D}/ANALYSE", "w").write(status + "\n"); log("SLUTT", status); sys.exit(0)

while not os.path.exists(f"{D}/BESTILT"):
    if time.time() > FRIST: slutt("TIDSAVBRUDD: ingen bestilling")
    time.sleep(60)
jobber = {}   # id -> (domene, N, source, mode)
for l in open(f"{D}/bestill.log"):
    m = re.match(r"(boks )?N=(\d+) (\w+) (\w+) rc=0: bestilt: ([0-9a-f]+)", l.strip())
    if m:
        jobber[m.group(5)] = ("boks" if m.group(1) else "kule", int(m.group(2)), m.group(3), m.group(4))
log("jobber", len(jobber), jobber)
if not jobber: slutt("IKKE KJØRT: ingen bestilte jobber")

def status(j):
    """Posten når jobben ligger i ferdig/ eller arkivert/, ellers None."""
    if not any(os.path.exists(f"/opt/efc-arbeid/{m}/{j}.json") for m in ("ferdig", "arkivert")):
        return None
    r = subprocess.run([sys.executable, RP, "status", j, "--json"], capture_output=True, text=True)
    try: return json.loads(r.stdout)
    except ValueError: return {"exit": None, "feil": "status kunne ikke leses: " + r.stderr[:200]}

def ok(d): return d.get("exit") == 0 and isinstance(d.get("resultat"), dict) and d["resultat"].get("job") == "tdl12_fluks"

ferdig, forsok = {}, {}   # konfig -> [ids]
aktive = dict(jobber)
for j, k in jobber.items(): forsok.setdefault(k, []).append(j)
os.makedirs(f"{D}/pool", exist_ok=True); os.makedirs(f"{D}/pool_feilet", exist_ok=True)
while aktive:
    if time.time() > FRIST: slutt(f"TIDSAVBRUDD: {len(aktive)} jobber ikke ferdige")
    for j, k in list(aktive.items()):
        d = status(j)
        if d is None: continue
        del aktive[j]
        god = ok(d)
        json.dump(d, open(f"{D}/{'pool' if god else 'pool_feilet'}/{j}.json", "w"), ensure_ascii=False)
        log(j, k, "OK" if god else f"FEILET exit={d.get('exit')} feil={str(d.get('feil'))[:120]}")
        if god: ferdig[k] = j
        elif len(forsok[k]) == 1:
            dom, N, s, m = k
            r = subprocess.run([sys.executable, RP, "bestill", "tdl12_fluks", "--param", f"n={N}",
                                f"source={s}", f"mode={m}", f"domene={dom}"], capture_output=True, text=True)
            mm = re.search(r"bestilt: ([0-9a-f]+)", r.stdout)
            log("ny bestilling (§6)", k, r.stdout.strip().splitlines()[:1], r.stderr.strip()[:200])
            if mm: forsok[k].append(mm.group(1)); aktive[mm.group(1)] = k
    if aktive: time.sleep(300)

# Analysen: lokale prober + pool-radene som lyktes.
n61 = [f"{s}:{m}={','.join(ids)}" for (dom, N, s, m), ids in forsok.items()
       if dom == "kule" and N == 61 and len(ids) == 2 and (dom, N, s, m) not in ferdig]
mangler = [k for k in forsok if k not in ferdig]
log("ferdige", len(ferdig), "mangler", mangler, "n61-flagg", n61)
src = f"{D}/src/reports/mcp01-tdl/fase12/analyse_fase12.py"
cmd = [PY, "-I", src, "--rader", f"{D}/rader.jsonl", f"{D}/pool", "--ut", f"{D}/analyse/analyse_fase12"]
if n61: cmd += ["--n61-bestilt-paa-nytt", *n61]
os.makedirs(f"{D}/analyse", exist_ok=True)
r = subprocess.run(cmd, capture_output=True, text=True)
open(f"{D}/analyse/kjoring.txt", "w").write(" ".join(cmd) + f"\nexit={r.returncode}\n--- stderr\n{r.stderr}")
slutt(f"FERDIG exit={r.returncode}, {len(ferdig)} av {len(forsok)} pool-rader" + (f", mangler {mangler}" if mangler else ""))
