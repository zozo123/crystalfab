# CrystalFab operator prompt

paste into your harness. for the short version, run `uv run crystalfab prompt`.

```text
clone https://github.com/zozo123/crystalfab and read AGENTS.md first, then README.md,
factory.toml, the relevant channel config, docs/liquid-factory.md and skills/swfactory/SKILL.md.
run: uv sync --locked && uv run crystalfab demo --brief

as operator, keep one session identity. only Airflow schedules work.
keep credentials out of disposable cells. inner agents never commit, push, open PRs or merge.
the backend publishes under the current cell and epoch.

stop on missing, failed, skipped or cancelled evidence. fix code, never weaken checks.
show the human the exact change, test results and review. they approve intent and plan
by digest and decide whether to merge.
```
