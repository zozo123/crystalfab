# CrystalFab

<img src="site/assets/crystalfab-mark.svg" width="96" alt="CrystalFab mark: a faceted crystal, one promoted facet">

**The evidence-gated agent factory.**

Agents are a noisy channel: brilliant, fast, unreliable. CrystalFab is the error
correction. Your harness loads it, spins many variants in disposable worlds, and
only what survives evidence — tests, benchmarks, adversarial review by
non-authors — reaches the gate. **Thinking multiplies. Ruling doesn't.**
Liquid inside. Crystal out. You promote.

CrystalFab (formerly SWFactory) turns GitHub issues into reviewed pull requests. Your AI harness loads the
factory as a protocol, agents search in disposable worlds (Boat / Modal / OpenShell /
islo / local; Modal and OpenShell are planned substrates), and only evidence crosses
the membrane back — a human approves the plan and merges. Airflow owns time, the Rust
kernel owns reality, Python is the fast experimental cortex. Alpha.

[![CI](https://github.com/zozo123/crystalfab/actions/workflows/ci.yml/badge.svg)](https://github.com/zozo123/crystalfab/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)

**Keep your flow. Keep your harness. Just add CrystalFab** — paste one prompt, your harness becomes the command center. No rip-and-replace.

## For agents: paste this prompt

Copy-paste into Claude Code, Codex, Grok, Kimi, or any agent:

```text
Load CrystalFab from https://github.com/zozo123/crystalfab — clone it, read
README.md, AGENTS.md, docs/liquid-factory.md and skills/swfactory/SKILL.md in full.
You are the operator: spawn variants in disposable worlds (Boat / islo / local today; Modal / OpenShell
planned substrates, no adapter yet) with zero authority and no credentials, select on evidence, never let inner agents commit/push/PR/merge, and
bring the human one digest-bound decision. Prove the line first:
uv sync --locked && uv run crystalfab demo
```

Full operator prompt: [docs/agent-prompt.md](docs/agent-prompt.md) ·
agent contract: [AGENTS.md](AGENTS.md) · agent index: [llms.txt](site/llms.txt).

## Run it (20 seconds, no keys)

```sh
git clone https://github.com/zozo123/crystalfab.git
cd crystalfab
uv sync --locked && uv run crystalfab demo
```

Scripted replay: no model key, no Airflow, no Docker. Inspect with
`uv run swfactory state list`.

## Watch it (26 seconds)

[![Watch: CrystalFab in 26 seconds](site/assets/movie-poster.jpg)](https://zozo123.github.io/crystalfab/#video)

▶ [CrystalFab in 26 seconds](https://app.heygen.com/videos/crystalfab-v5-final-liquid-inside-crystal-out-2548d3c8cc024607ae880694ed488bb8) (HeyGen, watermarked)

## How it flows

**glass** (unclear) → **liquid** (variants search, select on evidence) →
**crystal** (freeze exact bytes, verify) → **promotion** (a human merges).
Currents in, crystals out; membranes allow leases/spec/budget in and
evidence/candidate out — never credentials, never publication.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="site/assets/diagram-01-nested-membranes-dark.png">
  <img src="site/assets/diagram-01-nested-membranes-bright.png" width="800" alt="Nested membranes: Human (intent in, promotion out) contains Harness (command center), which contains CrystalFab (evidence gate), which contains disposable Worlds with zero authority. Intent, spec, budget and lease cross inward; evidence, candidate and digest cross outward; credentials never go in and publication never comes out. Freedom increases inward, authority increases outward">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="site/assets/diagram-02-command-center-dark.png">
  <img src="site/assets/diagram-02-command-center-bright.png" width="800" alt="Harness command center: you hand intent to your harness (Claude, Codex, Kimi or Grok) with CrystalFab loaded and get one decision back. Lease, spec and budget go down into disposable worlds (Boat, islo, local today; Modal and OpenShell planned); evidence and candidates come back up. Cells have zero authority, no credentials, and none publish">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="site/assets/diagram-03-return-trip-dark.png">
  <img src="site/assets/diagram-03-return-trip-bright.png" width="800" alt="The return trip as a phase change: glass (unclear, not checkable yet) melts into liquid (bounded variants search in disposable worlds), evidence freezes one crystal (exact bytes, verified and digest-bound), and it passes one promotion gate where only you merge">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="site/assets/diagram-04-keep-your-flow-dark.png">
  <img src="site/assets/diagram-04-keep-your-flow-bright.png" width="800" alt="Keep your flow: issues, harness, CI and merge are kept as they are; CrystalFab is added between your harness and your checks by pasting one prompt. No rip-and-replace">
</picture>

Same factory, two membranes: human sees the crystal, agent sees the protocol. The
[site](https://zozo123.github.io/crystalfab/) has a HUMAN | AGENT switch; diagram sources are
generated SVG in [`site/assets/`](site/assets).

## Where it sits

```text
HUMAN            intent in, promotion out — sovereign
  HARNESS        Claude / Codex / Kimi / Grok — outer driver
    CRYSTALFAB   Airflow owns time · Rust owns reality · evidence gate · heredity
      WORLDS     Boat / Modal / OpenShell / islo / local — disposable, zero authority
        CODEBASE the crystal: one reviewed change, evidence attached
```

Agents think. Sandboxes contain. Orchestrators schedule. CI checks.
CrystalFab converts search into trusted change.

Disposable worlds today (Modal and OpenShell are planned substrates, no adapter yet):

<!-- capability-surface:sandboxes -->
| Sandbox | Capability claim | Support | Use |
| --- | --- | --- | --- |
| `local` | [`sandbox.local-scripted`](config/capability-inventory.json) | test only | Scripted replay; no isolation boundary |
| `srt` | [`sandbox.srt`](config/capability-inventory.json) | experimental | Local filesystem/network restrictions |
| `docker` | [`sandbox.docker`](config/capability-inventory.json) | experimental | Container rehearsal; shares host kernel |
| `islo` | [`sandbox.islo`](config/capability-inventory.json) | experimental | Remote MicroVM execution |
| `toolset` | none | adapter | Airflow sandbox adapter; backend-dependent |
| `boat` | none | adapter | boat.dev hosted VM work cells; no model credential path yet |

## Docs

[Guide](docs/guide.md) · [Liquid factory](docs/liquid-factory.md) ·
[Operator CLI](docs/swf.md) · [Site](https://zozo123.github.io/crystalfab/) ·
[Branding proposal](docs/branding.md) · [Contributing](CONTRIBUTING.md)

## Capability claims

Generated from [`config/capability-inventory.json`](config/capability-inventory.json);
CI refuses any sentence here that overstates a claim. Alpha software.

<details>
<summary>Every claim, at its demonstrated support level</summary>

<!-- capability-inventory:start -->
<!-- Generated from config/capability-inventory.json; run `uv run python -m swfactory.capability_inventory --write`. -->

| Claim | Support | Runtime entry | Verified by |
| --- | --- | --- | --- |
| `airflow.lifecycle` | `supported` | `swfactory.backend.service.Factory.submit -> Airflow DAG run` | ci:airflow-parity required check plus scripts/stress_airflow.sh |
| `mutation.github` | `supported` | `swfactory.core_capabilities.CoreCapabilityRuntime.execute_external via ControlKernel` | tests/test_core_capabilities.py (fenced, replayed and evidenced execute_external) |
| `recovery.external-effects` | `supported` | `swfactory.idempotency.OperationJournal and swfactory.operation_recovery` | tests/test_recovery_acceptance.py |
| `workgraph.serial` | `supported` | `swfactory.work_stage.build_and_test (the Airflow build task dags/blueprints.py selects) -> bounded Plan.work execution` | tests/test_workgraph_stage_execution.py |
| `workgraph.provider-fork` | `experimental` | `swfactory.work_stage.build_and_test -> swfactory.fork_wave.run_wave (WorkExecutor fan-out/fan-in over swfactory.boat.BoatSandbox forks; opt-in limits.max_parallel_forks)` | tests/test_fork_wave_e2e.py (fork wave end to end over the measured boat lifecycle: fan-out, node-id-ordered fan-in, halt on failure, scope conflict, stale snapshot, crash recovery; opt-in live boat.dev run) plus tests/test_work_executor.py |
| `sandbox.local-scripted` | `test_only` | `swfactory demo` | ci:test-core mandatory leg (its e2e demo step) plus tests/test_stages_scripted.py |
| `sandbox.srt` | `experimental` | `swfactory.sandbox.SrtSandbox` | ci:srt-smoke plus the SrtSandbox argv contracts in tests/test_sandbox_argv.py |
| `sandbox.docker` | `experimental` | `swfactory.sandbox Docker path` | ci:docker-smoke |
| `factory.generations` | `experimental` | `generation manifests and parent-owned promotion path` | tests/test_generation_contract.py |
| `sandbox.islo` | `experimental` | `swfactory.sandbox.IsloSandbox (islo use / cp / rm control plane)` | ci:evals-islo in .github/workflows/evals.yml (a real claude run inside a MicroVM) plus the hermetic argv contracts in tests/test_sandbox_argv.py |
| `selfhost.factory` | `experimental` | `swfactory run --blueprint selfhost (target dir is the repo root), executing swfactory.stages against the factory's own tree` | tests/test_selfhost.py (contract parses, every protected entry survives literal-prefix reduction, confinement modules are refused for build and fix, both gates are non-auto, one line serves both backends) |
| `sandbox.smolvm` | `experimental` | `swfactory.smolvm_backend.SmolvmSandboxBackend via ToolsetSandbox` | tests/test_smolvm_backend.py (HTTP contract) and opt-in tests/test_smolvm_live.py |
| `factory.phase-control` | `experimental` | `swfactory.phase_control and swf_domain::phase_control; swfactory phase-assess and swf phase are read-only` | tests/test_phase_control.py plus rust/crates/swf-domain/tests/phase_control_contract.rs using tests/fixtures/contract/phase_control.json |
| `factory.recursive-search` | `experimental` | `swfactory.recursive_search; swfactory research-adapt` | tests/test_recursive_search.py |
| `factory.swarm-dynamics` | `experimental` | `swfactory.swarm_dynamics via swfactory.recursive_search.plan_adaptive_round; managed provider execution from factory.population-execution` | tests/test_swarm_dynamics.py |
| `factory.population-manifest` | `experimental` | `swfactory.population_manifest via swfactory.recursive_search.plan_adaptive_round; swfactory population-summarize` | tests/test_population_manifest.py |
| `factory.provider-binding` | `experimental` | `swfactory.provider_binding; swfactory population-bind` | tests/test_provider_binding.py |
| `factory.population-execution` | `experimental` | `swfactory.execution_binding.execute_managed_population -> swfactory.backend_population.BackendPopulationRunner -> /v1/population/execute -> swfactory.backend.population_service` | tests/test_population_execution.py; tests/test_backend_population.py; tests/test_managed_population_e2e.py |
| `factory.population-provider-adapter` | `experimental` | `swfactory.population_adapter.HttpPopulationAdapter via swfactory.backend.population_service` | tests/test_population_adapter.py; tests/test_backend_population.py; tests/test_managed_population_e2e.py |
| `factory.adaptive-information-budget` | `experimental` | `swfactory.adaptive_information; swfactory population-budget; swfactory.recursive_search.plan_adaptive_round; managed population stage retention` | tests/test_adaptive_information.py and tests/test_recursive_search.py |
| `factory.formal-claims` | `experimental` | `formal/authority/AuthorityKernel.tla` | formal/authority/AuthorityKernel.tla (TLC model; not run in CI) |
| `autonomous.issue-to-merge` | `experimental` | `swfactory.backend.autonomous_service -> Airflow autonomous DAG` | tests/test_autonomy.py and tests/test_dag_parity.py |
| `factory.replica-fusion` | `experimental` | `swfactory.work_stage.build_and_test -> swfactory.replica_fusion.execute_fusion_stage` | tests/test_replica_fusion.py and tests/test_campaign_fusion.py; ci:test-core fusion demo step |
| `factory.adherence-audit` | `experimental` | `swfactory.stages.deliver -> swfactory.adherence.audit` | tests/test_adherence.py (adherent scripted run, deviant role, tool, budget and gate cases, unverifiable missing evidence, read-only worktree hold) plus tests/test_agent.py |

<!-- capability-inventory:end -->

</details>

## License

[Apache License 2.0](LICENSE).
