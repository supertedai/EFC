# Explanation of the trailing "5.29" in logs/p3_stdout.txt

The committed `fase11/logs/p3_stdout.txt` ends with

    seconds 52.66
    5.29

`p3_residual.py` prints the per-case lines, the test dict and finally
`print("seconds", res["seconds_total"])` (p3_residual.py:137). There is no
statement after it and nothing in `lib_flux.py` / `lib_tdl.py` prints a bare
float. A re-run (2026-12-09) ends at `seconds 49.86` with no trailing line:

    command: /opt/venvs/t_123ed6d9/bin/python fase11/p3_residual.py > /tmp/p3_rerun.txt

The re-run also reproduces the numbers: `out/p3.json` and the re-run JSON are
identical in every field except the per-row `seconds` and `seconds_total`
timing entries (compared recursively with the timing keys stripped):

    committed out/p3.json sha256 b4b7600eecf1bd8beafe5f93d23bb1ba0e4aec7ef283d71d7882dc06606a82b9
    re-run    out/p3.json sha256 53a5717a25aae1c3e4885bf5fd797a626f71203e99b0d42a1f334afc680d826e
    (differs only in the timing fields)

The committed JSON was restored after the check and still matches the hash in
MANIFEST.json.

Conclusion: `5.29` is not program output. It is a stray line from the shell
invocation that wrote the log. The raw log is left exactly as it was recorded
(editing raw logs would make them worthless as evidence); this note is the
explanation.
