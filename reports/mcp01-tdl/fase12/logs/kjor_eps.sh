#!/bin/bash
# TDL fase 1.2, PREREG_fase12 §3.2 + §6: ε-prober og kula ved N = 21, 31, lokalt på Hermes.
# Kjøres av at(1) etter karantenen (merge fdfa126f 2026-12-10 18:55:10 UTC + 6 t).
set -u
D=/opt/agent-work/tdl12-eps; PY=/opt/venvs/t_6f7ae030/bin/python
REPO=/opt/agent-work/EFC; MERGE=fdfa126f650fd3485e69071f5827c0bc14d8c61d
exec >>"$D/kjor.log" 2>&1
echo "start $(date -u +%FT%TZ)"
GRENSE=$(date -u -d "2026-12-11 00:55:10" +%s)
[ "$(date -u +%s)" -ge "$GRENSE" ] || { echo "AVBRUTT: før karantenen er over"; echo AVBRUTT >"$D/STATUS"; exit 1; }
git -C $REPO fetch -q origin main || { echo "AVBRUTT: fetch"; echo AVBRUTT >"$D/STATUS"; exit 1; }
MAIN=$(git -C $REPO rev-parse origin/main)
STIER="reports/mcp01-tdl/pool_fluks12.py reports/mcp01-tdl/fase12 reports/mcp01-tdl/fase11/lib_flux.py reports/mcp01-tdl/fase11/lib_tdl.py reports/mcp01-tdl/fase11/lib_chain.py pipelines/efc/native_v2_graph regnepool/manifest.json"
if ! git -C $REPO diff --quiet $MERGE $MAIN -- $STIER; then
  echo "AVBRUTT: filene er endret på main etter $MERGE (karantenen starter på nytt)"; echo AVBRUTT >"$D/STATUS"; exit 1
fi
rm -rf "$D/src" && mkdir -p "$D/src" "$D/rader"
git -C $REPO archive $MAIN reports/mcp01-tdl pipelines/efc/native_v2_graph regnepool | tar -x -C "$D/src"
echo "main $MAIN; pool_fluks12 $(sha256sum $D/src/reports/mcp01-tdl/pool_fluks12.py | cut -c1-16)"
cd "$D/src"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
jobs=()
for N in 21 31; do
  H=$($PY -c "print(20/($N-1))")
  RM=$($PY -c "print(9-$H/4)"); RP=$($PY -c "print(9+$H/4)")
  for S in centred dipole; do for M in edge face; do
    jobs+=("$N $S $M nominell 9.0 1e-4" "$N $S $M nominell 9.0 1e-5" "$N $S $M minus_h4 $RM 1e-4" "$N $S $M pluss_h4 $RP 1e-4")
  done; done
done
kjor() { set -- $1; ut="$D/rader/N$1_$2_$3_$4_tol$6.log"
  timeout 3000 $PY reports/mcp01-tdl/pool_fluks12.py --N $1 --source $2 --mode $3 --domene kule --R $5 --tol $6 >"$ut" 2>&1
  echo "exit=$? $1 $2 $3 $4 tol=$6" >>"$ut"; }
export -f kjor; export PY D
printf '%s\n' "${jobs[@]}" | xargs -P 6 -I{} bash -c 'kjor "{}"'
grep -h '^RESULTAT_JSON ' "$D"/rader/*.log > "$D/rader.jsonl"
n=$(wc -l < "$D/rader.jsonl"); echo "rader $n av ${#jobs[@]}; slutt $(date -u +%FT%TZ)"
[ "$n" -eq "${#jobs[@]}" ] && echo FERDIG >"$D/STATUS" || echo "DELVIS $n" >"$D/STATUS"
