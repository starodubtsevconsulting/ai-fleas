# Coder handoff strategies

Admin selects one strategy per bounded Coder assignment. Every packet states the outcome, verified project and branch,
allowed write roots, allowed read-only reference roots, starting files, governing contract, excluded effects, completion
evidence, and a stop condition. Starting files are leads, not a complete inventory. Coder may investigate within the
read scope and iterate on its own implementation within the write scope; Admin waits for the declared result or blocker
instead of approving each small step.

When a profile approves multiple targets, see the shared [delegate model routing design](../../../_common/agents/delegate-model-routing.md) for selection before dispatch.

Before selection, resolve the selected **delegate target model** and its registered
[strategy config](model-profiles/README.md). A workflow's `local_ai.model` selects the caller's Hermes model; it does
not select the strategy for a distinct Coder target. In the configured Dev route, `qwen-coder` resolves
`qwen3-coder-next-q5km` for the Hermes Admin caller, while `execution_delegates.dev.coder.model: qwen-coder-bounded`
resolves the same provider model through its separate proposal-only strategy. The `qwen-bounded-coder` catalog entry
retains Qwen3.6 35B for targeted comparison. GPT Admin invokes the bounded model launcher directly, with no Hermes
caller hop. Hermes Q5 callers use the same target strategy when invoking that route.
Every model-to-model route must resolve the selected strategy's required
[expertise profile](model-profiles/README.md#target-model-expertise) and apply its scoped `communication` guidance.
This is a target-model contract, not a transport feature: changing between CLI, A2A, or a direct-model call must not
drop the extracted knowledge. The launchers validate the strategy/profile binding and automatically include the
communication contract in actual handoffs; Admin still translates the task itself so the concrete assignment follows
that guidance. Missing or invalid target expertise blocks dispatch. The expertise does not replace the selected
route, transport rules, file authority, or independent acceptance checks.

For Hermes agent delegates, the profile's `gpt-agents` command config selects the Hermes transport. A bounded-model
delegate instead uses its declared direct-model route; its target model strategy and runtime timeout are separate
settings. The observed bounded route uses a 120-second profile timeout and a 4,096-token output cap; the strategy's
output limit records the same cap, while the live launcher reads the profile binding. The strategy does not change
the target model, transport, or sampling.
When a GPT coordinator operates a Hermes delegate from outside the Hermes workflow, use the
[external coordinator contract](../../../../ai-commands/system/hermes-agents/external-coordinator.md) for transport
lifecycle calls. Its direct adapter operations take precedence over internal Manager handoffs for that external
transport control; they do not change workflow role ownership or project authorization.
Use `cli-oneshot` with [its transport strategy](transports/hermes-cli-oneshot.strategy.yml) for one bounded process per
assignment, or `a2a` with [its transport strategy](transports/hermes-a2a.strategy.yml) for protocol task IDs and future
session-oriented use. Change `strategy_transport_config` to match the selected transport. The model strategy remains
the same. Run the launcher `check --project ID` after switching and use the same launcher `run --project ID` for the
assignment; do not bypass the configured route. A CLI `check` currently validates the binding but does not prove an
inference turn can complete. A2A status does not prove its gateway turn has stopped after a timeout. Independently
inspect files and the active process/session before retrying either route.

- [Focused implementation](focused-implementation.md): the code path and expected change are known.
- [Bounded exploration and implementation](bounded-exploration.md): Coder must trace related code before editing.
- [Goal-backed continuation](goal-backed-continuation.md): several Coder turns are useful and the transport has a
  verified persistent goal and task-status mechanism.

For domain-sensitive coding tasks, apply the [Domain Context Handoff](domain-context-handoff.md) when the target
expertise profile calls for translation. It translates the minimum domain model into invariants, examples, and a code
boundary; it does not add file authority or replace independent acceptance checks.

Use read-only discovery before implementation when the write scope or required behavior is uncertain. A strategy never
grants new file authority or transfers testing, review, or acceptance ownership to Coder. Check the launcher's actual
restrictions before dispatch. If transport fails, inspect the task state and visible diff before considering a retry.

Use this compact packet shape; omit fields that do not apply, rather than adding a long repository tour:

```text
Strategy and outcome:
Project, branch, and allowed write roots:
Allowed read-only reference roots and starting files:
Behavior to preserve, constraints, and explicit exclusions:
Internal iteration: investigate, edit, inspect the diff, and retry within scope before reporting.
Completion evidence and checks owned by another role:
Stop and report when: outcome met, scope/design blocker, or transport budget reached.
```
