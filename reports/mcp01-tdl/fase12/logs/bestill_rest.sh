#!/bin/bash
# 2026-12-11: bestill_kule.sh fikk 5 av 17 — køen tar maks 5 ventende/kjørende per bestiller.
# Bestill de 12 avviste radene etter hvert som plassene blir ledige, i samme rekkefølge og samme
# loggformat, og start analysatoren på nytt når alle 17 er bestilt. Morten 2026-12-11: «Ja, sett i gang».
set -u
D=/opt/agent-work/tdl12-eps; RP=/opt/hermes-opus/efc-arbeid/regnepool.py
exec >>"$D/bestill.log" 2>&1
export REGN_KORT=t_6f7ae030 REGN_MODELL=claude-opus-5-5
echo "rest start $(date -u +%FT%TZ)"
rader=( "kule 51 centred face" "kule 51 dipole edge" "kule 51 dipole face"
        "kule 61 centred edge" "kule 61 centred face" "kule 61 dipole edge" "kule 61 dipole face"
        "boks 61 centred edge" "boks 61 centred face" "boks 61 dipole edge" "boks 61 dipole face" "boks 51 dipole face" )
frist=$(( $(date +%s) + 3*86400 ))
for r in "${rader[@]}"; do
  set -- $r
  pre=""; [ "$1" = boks ] && pre="boks "
  while :; do
    out=$(python3 $RP bestill tdl12_fluks --param n=$2 source=$3 mode=$4 domene=$1 2>&1); rc=$?
    if [ $rc -eq 0 ]; then echo "${pre}N=$2 $3 $4 rc=0: $(echo "$out" | head -1)"; break; fi
    if echo "$out" | grep -q "tak 5"; then
      [ $(date +%s) -gt $frist ] && { echo "TIDSAVBRUDD ved $r"; echo "REST TIDSAVBRUDD" >"$D/BESTILT"; exit 1; }
      sleep 120; continue
    fi
    echo "${pre}N=$2 $3 $4 rc=$rc: $(echo "$out" | head -1)"; break
  done
done
n=$(grep -cE "rc=0: bestilt:" "$D/bestill.log")
echo "rest slutt $(date -u +%FT%TZ): $n bestilt i alt"
echo "$n av 17" >"$D/BESTILT"
cd "$D" && nohup /usr/bin/python3 analyse_naar_ferdig.py >/dev/null 2>&1 &
echo "analysator startet på nytt"
