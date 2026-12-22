#!/bin/bash
# 2026-12-11: boks N=61 gikk over 6600 s to ganger paa alle fire nodene. Morten: «Ja, gjoer det i
# samme vindu», «Ja, hev til 4 t». Poolens tak er 4 t (Hetzner #2203), tdl12_fluks har 14400 s
# (EFC#748). Denne tredje kjoeringen er UTENFOR PREREG §6 og bare beskrivende (§3.6).
# Startes av Mac-vakten naar alle fire nodene har godkjent manifestet med 14400 s.
# Vil ikke bestille foer koeen kjoerer koe.py med KJORER_DOED_S paa 5 t (ellers dobbelt-bestilling).
set -u
D=/opt/agent-work/tdl12-eps; RP=/opt/hermes-opus/efc-arbeid/regnepool.py
exec >>"$D/bestill.log" 2>&1
export REGN_KORT=t_6f7ae030 REGN_MODELL=claude-opus-5-5
echo "tredje start $(date -u +%FT%TZ)"
frist=$(( $(date +%s) + 2*86400 ))
while :; do
  doed=$(python3 -c 'import sys;sys.path.insert(0,"/opt/hermes-opus/efc-arbeid");import koe;print(koe.KJORER_DOED_S)')
  pid=$(systemctl --user show efc-arbeidskoe -p MainPID --value)
  start=$(stat -c %Y /proc/$pid 2>/dev/null || echo 0); fil=$(stat -c %Y /opt/hermes-opus/efc-arbeid/koe.py)
  [ "$doed" -ge 18000 ] && [ "$start" -ge "$fil" ] && break
  [ $(date +%s) -gt $frist ] && { echo "TREDJE TIDSAVBRUDD: koeen har ikke ny doedgrense (doed=$doed)"; exit 1; }
  echo "venter paa koeen: doed=$doed start=$start fil=$fil"; sleep 600
done
ts=$(date -u +%Y%m%dT%H%M%SZ)
[ -d "$D/analyse" ] && mv "$D/analyse" "$D/analyse_13av17_$ts"
[ -f "$D/ANALYSE" ] && mv "$D/ANALYSE" "$D/ANALYSE.13av17_$ts"
for r in "61 centred edge" "61 centred face" "61 dipole edge" "61 dipole face"; do
  set -- $r
  while :; do
    out=$(python3 $RP bestill tdl12_fluks --param n=$1 source=$2 mode=$3 domene=boks 2>&1); rc=$?
    if [ $rc -eq 0 ]; then echo "boks N=$1 $2 $3 rc=0: $(echo "$out" | head -1)"; break; fi
    if echo "$out" | grep -q "tak 5"; then
      [ $(date +%s) -gt $frist ] && { echo "TREDJE TIDSAVBRUDD ved $r"; exit 1; }
      sleep 120; continue
    fi
    echo "boks N=$1 $2 $3 rc=$rc: $(echo "$out" | head -1)"; break
  done
done
echo "tredje slutt $(date -u +%FT%TZ)"
cd "$D" && nohup /usr/bin/python3 analyse_naar_ferdig.py >/dev/null 2>&1 &
echo "analysator startet paa nytt (tredje)"
