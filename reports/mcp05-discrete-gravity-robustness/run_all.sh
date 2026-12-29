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
echo "ALL DONE $(date +%H:%M:%S)"
