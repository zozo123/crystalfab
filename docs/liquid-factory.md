# The liquid factory

SWFactory is an **evolution engine for software factories**, operated from inside an AI
harness. It is not a hosted service the harness calls, and it is not another agent loop.
The harness loads the factory as a protocol — membrane, kernel, and evidence rules — and
becomes its operator: it spins disposable worlds up and down, runs variants, selects on
evidence, and brings only crystallized changes to a human for promotion.

```text
                         HUMAN  (promotion sovereign)
                           ^  digest gates · merge
                           |
  OUTER LOOP   evolution: heredity · shadow experiments · selection · promotion
  ┌────────────────────────────────────────────────────────────────────────┐
  │  HARNESS (Claude Code / Codex / any agent) — the operator             │
  │  loads this protocol, drives time, spawns and kills worlds            │
  │                                                                        │
  │  FACTORY LOOP   Airflow = time · Rust = reality/fence · backend = law  │
  │  ┌──────────────────────────────────────────────────────────────────┐  │
  │  │  INNER LOOP (per Cell, disposable world: Boat / Modal / OpenShell / islo / local)     │  │
  │  │  agent searches: intent → PRODUCT/TECH spec → plan → build/test  │  │
  │  │  → review → verify-vs-spec. No authority. No credentials.        │  │
  │  └──────────────────────────────────────────────────────────────────┘  │
  │     lease in ──▶ │ membrane │ ──▶ evidence out (crystal)               │
  └────────────────────────────────────────────────────────────────────────┘
```

## Three nested loops, three kinds of truth

| Loop | Who runs it | What it may do | What it may never do |
| --- | --- | --- | --- |
| Inner (cell) | A coding agent in a sandbox | Search: write intent/spec/plan/code, run tests, review | Commit, push, open PRs, merge, hold credentials, grant itself authority |
| Factory | Airflow (time) + Rust kernel + trusted backend (law) | Schedule, fence by Cell+epoch, verify evidence, publish PRs | Invent intent, approve its own gates, promote itself |
| Outer (evolution) | The harness, under a human | Spawn variants/worlds, select on evidence, run shadow experiments, propose factory changes | Merge without human promotion; let search results mint truth |

Entropy lives in search. Authority is singular. Computation cannot mint truth or
authority — it can only produce evidence a gate can check.

## Membranes: controls at the boundaries

Every crossing is explicit and checked:

- **Lease in** — a cell receives a scoped, expiring capability (model access, network,
  files), bound to Cell identity + epoch. No ambient tokens. The dark-worker NEVER-list
  is executable (`swfactory doctor`), not a promise.
- **Digest gate** — intent and plan are approved by digest. What was approved is what
  runs; drift re-opens the gate.
- **Epoch fence** — external mutations are fenced to the current Cell epoch. A stale
  worker cannot publish over a newer one.
- **Evidence out** — what leaves a cell is a crystal: intent, PRODUCT.md/TECH.md with
  digest binding, plan, approvals, review, verify.json, metrics, agent envelopes,
  committed with the change under `docs/factory/<issue>/`.
- **Promotion** — a human merges. Publication is not acceptance.

## Phases, not layers

Work changes phase; it does not climb a stack.

```text
  glass ──▶ liquid ──▶ crystal ──▶ (human) ──▶ merged reality
  frozen     searching    evidence     promotion
  intent     variants     bound,       sovereign
  unclear    in worlds    checkable
     ▲                        │
     └──── failure memory ◀───┘   (prior information, never authority)
```

- **Glass**: intent is frozen or unclear. Triage says so (`needs-info` / `wait`) instead
  of dispatching. The queue governor bounds how much glass reaches human gates.
- **Liquid**: variants search in disposable worlds. Parallelism is entropy with a
  budget: bounded attempts, bounded spend, failure memory as prior.
- **Crystal**: evidence is bound and checkable — tests ran on this commit, review and
  verify-vs-spec verdicts travel with the diff, adherence is audited.
- **Promotion**: only a human turns a crystal into reality (merge). The factory also
  develops itself this way: shadow proposals, never self-adoption.

## The substrates

- **Airflow owns time.** One lifecycle scheduler: retries, mapping, audit history.
  Nothing else schedules. Ever.
- **Rust owns durable reality.** The operator-side kernel (`rust/crates/*`, `swf`)
  holds identity, fencing, and contract invariants; Python ideas graduate
  idea → evidence → contract → Rust invariant. Rust never runs inside a work cell.
- **Python is the experimental cortex.** Stages, search, and selection evolve fast in
  Python; what survives evidence gets frozen into contracts and Rust.
- **Boat / Modal / OpenShell / islo / local are disposable worlds.** Spawn, fork, kill.
  Worlds are cheap; evidence is what survives them. The sandbox kinds the code accepts
  today are local, SRT, Docker, islo, toolset, and Boat. Modal Sandboxes and OpenShell
  fit the same cell contract (spawn/kill, zero authority, evidence out) and are planned
  adapters on the roadmap — the capability inventory is the truth for support claims.
- **Formal rungs** (TLA+ model today; Lean/Anneal-style receipts as the next rung, see
  `docs/formal-correctness.md`) prove kernel invariants. A proof receipt is evidence
  input to a crystal — never a substitute for tests, review, or human promotion.

## The harness is the operator

Load the factory into your harness with the copy-paste prompt in `README.md`
("For AI agents"). The harness then:

1. Runs `uv run swfactory demo` to prove the line works with no keys.
2. Submits work (`swf submit …`), answers no gate it was not asked to answer, and
   inspects evidence (`swf herd`, `swfactory state …`) instead of trusting agent prose.
3. Spawns variants as separate Cells/worlds, compares crystals, kills losers.
4. Brings the human a digest-bound decision, not a transcript.

Inner agents never commit, push, open PRs, or merge. The backend publishes; the human
promotes. That separation is the product.

## Design principles (mechanism, not metaphor)

- **Requisite variety, bounded** (Ashby): variants must span the problem's variety, but
  the queue governor caps how much variety reaches human gates. Entropy with a budget.
- **Correlated evidence is not independent confirmation** (Pearl): review and
  verify-vs-spec by the same model family share failure modes; the crystal records who
  checked what so independence is auditable, not assumed.
- **Producer never checks itself** (von Neumann): trusted code runs tests; the backend
  publishes; the cell that wrote the patch holds no authority over its acceptance.
- **Claims must cost something** (Landauer): a claim with no evidence referent is free
  and worthless. Every crystal claim binds to a digest, a test run, or a receipt.
- **Graduated sanctions** (Ostrom): wait / needs-info / blocked / rejected evidence PRs
  are distinct outcomes, not a binary gate — the factory says *how* work failed.
- **Precision-weighted attention** (Friston): human gates sit where uncertainty is
  highest (intent, plan, promotion), not uniformly over every stage.
