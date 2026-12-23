#!/bin/bash
# Sequential runner for the robustness protocol (each stage writes its own JSON).
set -u
cd "$(dirname "$0")"
PY=/home/morten/.venvs/efc-mcp05/bin/python
for s in s1_s2.py s6d_record.py s6c_fine.py s3_bc_source.py s4_convergence.py s7_scale.py; do
  echo "=================== $s  $(date +%H:%M:%S)"
  $PY -u "$s" > "${s%.py}.log" 2>&1
  echo "exit=$? $(date +%H:%M:%S)"
done
echo "=================== summaries  $(date +%H:%M:%S)"
$PY -u summarize.py > summarize.log 2>&1

# Revision r3: KT4, KT5 and P4 -- the three numbers the package hard-codes.
# kt4_superposition.py merges into an existing results_kt4.json, so this stage
# order is what produces the file; run the whole loop to reproduce it.
echo "=================== p4_growth.py  $(date +%H:%M:%S)"
$PY -u p4_growth.py > p4_growth.log 2>&1
echo "exit=$? $(date +%H:%M:%S)"
for s in a0 variants smearing controls gauge separation boxsat papera0; do
  echo "=================== kt4_superposition.py --stage $s  $(date +%H:%M:%S)"
  $PY -u kt4_superposition.py --stage "$s" >> kt4_superposition.log 2>&1
  echo "exit=$? $(date +%H:%M:%S)"
done
echo "=================== kt5_efe.py  $(date +%H:%M:%S)"
$PY -u kt5_efe.py > kt5_efe.log 2>&1
echo "exit=$? $(date +%H:%M:%S)"
echo "=================== summaries  $(date +%H:%M:%S)"
$PY -u summarize_p4_kt4_kt5.py > summarize_p4_kt4_kt5.log 2>&1
echo "ALL DONE $(date +%H:%M:%S)"
