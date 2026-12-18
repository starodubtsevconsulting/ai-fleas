# Model routing for delegated assignments

This design applies to bounded assignments delegated by Pi, Codex, or another
agent platform. It describes selection before dispatch. Adapters may support
different parts of this policy.

## Where the rules live

| Owner | Defines |
| --- | --- |
| Workflow and role contract | The role that owns the assignment, its permissions, and the evidence it must return |
| Shared delegation policy | How to filter, rank, reserve, dispatch, and retry eligible routes |
| Work profile | Each role's approved routes, preferences, concurrency limits, and permitted fallbacks |
| Provider catalog | The inference machine or managed service, available connections, model aliases, and exact provider model IDs |
| Platform adapter | The routes it can actually launch, their available capacity signals, and the lifecycle operations it supports |

A route is a combination of execution platform and transport, inference
provider and connection, model alias, and reasoning setting. The adapter
resolves the alias to the exact model ID. The same model on two inference
hosts is two routes. The same inference server reached by LAN and tunnel
shares one capacity pool. Credentials stay in the provider's configured
secret binding.

## What the coordinator needs to see

Expose the selected workflow role, its available model choices, and its default
before the coordinator delegates. Give each choice a stable ID, a description
of when to select it, and the provider/model binding it resolves to. A role may
have several choices or only its default. If the default is inheritance,
describe the active provider and model as the source of that choice.

A machine label can identify a choice in a user request. The adapter must still
resolve that label through the role's approved choices. Match an explicit
request to an approved choice and report a blocked selection if the role
cannot use it. For an ordinary request with no model preference, use the
configured default. The model running the coordinator can change without
changing these rules.

In the result, report the role, selected choice, exact model, inference
machine or managed provider, connection, and execution workspace when known.
A connection fallback can change how the adapter reaches an inference
machine. It does not change where the assignment's tools execute or add
inference capacity.

## Pick a route before launching

1. Resolve the assigned role and authorized project and effects. Filter the
   role's approved routes by task needs such as tool access, context size,
   data location, and whether the adapter can satisfy those requirements.
   Apply the target model's handoff strategy where the workflow requires one.
2. Honor an explicit route or model pin within that approved set. If no
   matching route is usable, report the blocker. An unpinned assignment can
   use another approved route.
3. Exclude routes with failed readiness checks. Prefer an eligible route
   with a free inference slot or a shorter queue. If there is no reliable
   capacity signal, use the configured preference and the dispatcher's
   known in-flight reservations, recording that provider load is unknown.
   GPU utilization alone does not establish that a server has no free slot.
   SC Dev Admin skips a busy local Coder location and checks only other models
   explicitly listed for Coder. Changing the connection to the same busy
   inference location does not provide an alternative. A pinned assignment
   or an assignment with no ready approved alternative stops before dispatch.
4. Reserve capacity before dispatch. Use the profile's preference order to
   break ties. If every eligible route is busy, queue the assignment within
   its configured wait budget or report that no slot is available.
5. Record the selected route, reason, role, and task ID. Release the
   reservation on a verified terminal result or confirmed pre-dispatch
   failure.

A Pi route may explicitly inherit the active provider and model. The resolved
pair must meet the role's policy. A Codex route can use a supported cloud model
or an authorized external delegate. Inference location can change while the
agent's working directory and scoped file permissions stay the same.

## Parallel work and failure

The coordinator can dispatch independent assignments at the same time when
both the workflow and the transports support it. Shared-workspace writes need
disjoint authorized paths. Sequence work when write scopes overlap or when an
assignment depends on another assignment's result.

An unpinned assignment can move to the next approved route after a confirmed
failure before the child accepted work. Slow progress or a lost connection
after launch does not make the assignment safe to replay. Check the original
task ID and its status, confirm it has stopped, and inspect any partial
effects before creating a replacement. Surface whether an error was a
readiness failure, queue timeout, execution timeout, or unknown task state.

Managed workflows still dispatch through their authorized Router. Route
selection applies only where the workflow and adapter permit choosing a
worker or delegate. It does not grant authority to replace an exact managed
instance or bypass a role, command, or approval gate.

## Example

See the [public example role model lists](../../../ai-profile/example/delegate-model-routing.md) for an illustrative configuration.

A profile approves inherited workstation inference, a self-hosted GPU
delegate, and a managed cloud route for Coder. The parent is using the
workstation's only inference slot. The GPU delegate reports a free slot, so
the coordinator reserves it for an independent Coder assignment. If the GPU
endpoint is unreachable, the cloud route is eligible only if the profile
allows the assignment's data and tools there. If the user pinned the GPU,
the coordinator reports that it cannot start the assignment on that route.
