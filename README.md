# CrystalFab

turn a GitHub issue into a reviewed pull request. agents work in sandboxes.
you approve the plan, inspect the tests and decide whether to merge. **alpha.**

## zero install: your harness brings it

you install nothing. paste the prompt below into your harness.
it clones a pinned commit, shows each command, runs the demo and returns a receipt.

## try it yourself

```sh
git clone https://github.com/zozo123/crystalfab.git
cd crystalfab
uv sync --locked
uv run crystalfab demo --brief
uv run crystalfab state list --brief
```

the demo replays a local change. no keys, model calls or GitHub PR.
open the report at the printed path for stage results.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="site/assets/diagram-flow-dark.svg">
  <img src="site/assets/diagram-flow-bright.svg" width="600" alt="you give your harness an issue and approve the plan. CrystalFab checks evidence from a sandboxed agent. you decide whether to merge.">
</picture>

```sh
uv run crystalfab doctor --agent scripted --sandbox local --scm local --brief
uv run crystalfab metrics --json
uv run crystalfab prompt --brief
uv run crystalfab diagram --regen
uv run crystalfab movie
```

use `--json` for one line. `doctor` above checks local replay.
`diagram --regen` rebuilds both SVGs. `movie` prints the film location.

## paste into your harness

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

[operator prompt](docs/agent-prompt.md) · [contract](AGENTS.md) · [llms.txt](site/llms.txt)

## Run a real issue

follow the [guide](docs/guide.md#run-a-real-issue). Airflow schedules managed work.
the backend publishes the PR.

disposable worlds include Boat, islo and local replay. Modal and OpenShell are planned.

<!-- capability-surface:sandboxes -->
| Sandbox | Capability claim | Support | Use |
| --- | --- | --- | --- |
| `local` | [`sandbox.local-scripted`](config/capability-inventory.json) | test only | Scripted replay; no isolation boundary |
| `srt` | [`sandbox.srt`](config/capability-inventory.json) | experimental | Local filesystem/network restrictions |
| `docker` | [`sandbox.docker`](config/capability-inventory.json) | experimental | Container rehearsal; shares host kernel |
| `islo` | [`sandbox.islo`](config/capability-inventory.json) | experimental | Remote MicroVM execution |
| `toolset` | none | adapter | Airflow sandbox adapter; backend-dependent |
| `boat` | none | adapter | boat.dev hosted VM work cells; no model credential path yet |

## docs

[Guide](docs/guide.md) · [Liquid factory](docs/liquid-factory.md) ·
[Operator CLI](docs/swf.md) · [site](https://zozo123.github.io/crystalfab/) · [26s film](https://zozo123.github.io/crystalfab/#video) ·
[Branding proposal](docs/branding.md) · [Contributing](CONTRIBUTING.md)

## Capability claims

[inventory](config/capability-inventory.json) · [CI](https://github.com/zozo123/crystalfab/actions/workflows/ci.yml)

<details>
<summary>support and checks</summary>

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
