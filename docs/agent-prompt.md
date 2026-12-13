# CrystalFab zero-install prompt

you install nothing. paste this into your harness. it brings CrystalFab.
prompt is the installer. repo is the package. cli is the interface. receipt is the proof.

```text
bring crystalfab. i install nothing.
clone https://github.com/zozo123/crystalfab.git and checkout 4421a781c7ab99ab780076a3cf35db25136bd355 (pinned).
read AGENTS.md, then skills/swfactory/SKILL.md. read-only first.
show each command before running it. use no credentials.
run only inside clone: uv sync --locked && uv run crystalfab demo --brief
never commit, push, open prs or merge.
stop on missing or failed evidence.
return receipt: commit, demo output, report path, elapsed time.
```

why pinned: you run reviewed code, not whatever landed since.
why read-only first: inspect before execution. dependencies stay in the clone `.venv`.
for the short version from a checkout, run `uv run crystalfab prompt --brief`.
