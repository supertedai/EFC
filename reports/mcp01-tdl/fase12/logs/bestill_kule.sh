#!/bin/bash
# TDL fase 1.2, PREREG §6: bestill kula N = 41, 51, 61 x 4 armer (12 jobber), så boksen (5 jobber),
# når ε-probene (kjor_eps.sh) er ferdige. Morten 2026-12-10: «bestill kule-radene i poolen når probene er ferdige».
set -u
D=/opt/agent-work/tdl12-eps; RP=/opt/hermes-opus/efc-arbeid/regnepool.py
exec >>"$D/bestill.log" 2>&1
echo "start $(date -u +%FT%TZ)"
for i in $(seq 1 120); do [ -s "$D/STATUS" ] && break; sleep 60; done
S=$(cat "$D/STATUS" 2>/dev/null)
echo "probestatus: ${S:-ingen}"
case "$S" in FERDIG|DELVIS*) ;; *) echo "IKKE BESTILT: probene er ikke ferdige (${S:-ingen status})"; echo "IKKE BESTILT" >"$D/BESTILT"; exit 1;; esac
# 2026-12-11: PR #738 (merge 22db6c5f, 07:28:46Z) ga parameteren n. Vent til poolen ser det nye manifestet.
for i in $(seq 1 180); do python3 $RP liste 2>/dev/null | grep -A1 "^  tdl12_fluks " | grep -q "n=41" && break; sleep 60; done
python3 $RP liste 2>/dev/null | grep -A1 "^  tdl12_fluks " | grep -q "n=41" || { echo "IKKE BESTILT: poolen ser ikke manifestet fra #738"; echo "IKKE BESTILT" >"$D/BESTILT"; exit 1; }
echo "manifest fra #738 synlig: $(date -u +%FT%TZ)"
export REGN_KORT=t_6f7ae030 REGN_MODELL=claude-opus-5-5
ok=0
for N in 41 51 61; do for S in centred dipole; do for M in edge face; do
  out=$(python3 $RP bestill tdl12_fluks --param n=$N source=$S mode=$M domene=kule 2>&1); rc=$?
  echo "N=$N $S $M rc=$rc: $(echo "$out" | head -1)"
  [ $rc -eq 0 ] && ok=$((ok+1))
done; done; done
# Boksen (PREREG §3.6, §6): de fem manglende radene, etter kula. Morten 2026-12-10: «bestill boks-radene også».
for arg in "61 centred edge" "61 centred face" "61 dipole edge" "61 dipole face" "51 dipole face"; do
  set -- $arg
  out=$(python3 $RP bestill tdl12_fluks --param n=$1 source=$2 mode=$3 domene=boks 2>&1); rc=$?
  echo "boks N=$1 $2 $3 rc=$rc: $(echo "$out" | head -1)"
  [ $rc -eq 0 ] && ok=$((ok+1))
done
echo "bestilt $ok av 17 (12 kule + 5 boks); slutt $(date -u +%FT%TZ)"
echo "$ok av 17" >"$D/BESTILT"
