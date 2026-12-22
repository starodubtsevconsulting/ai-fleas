# End-to-end release testing

Use this strategy from the [Testing flow](../flows/testing.flow.md) and [Deployment flow](../flows/deployment.flow.md). Resolve the project's rollout procedure and business scenarios before selecting checks. CI, a deployment console, and an operator runner can implement the same sequence.

```mermaid
flowchart TD
    Local["🧪 Local or CI verification"] --> Candidate["🔒 Private candidate smoke"]
    Candidate -->|Pass| Switch["🚦 Switch production traffic"]
    Candidate -->|Fail or blocked| Hold["🛑 Hold release and notify"]
    Switch --> Public["🌐 Verify live revision and smoke"]
    Public -->|Pass| Complete["✅ Record release accepted"]
    Public -->|Fail or blocked| Recovery["↩️ Notify and apply recovery policy"]
    Complete --> Scheduled["🕒 Run scheduled production smoke"]
    Scheduled -->|Fail or blocked| Incident["🔔 Notify and investigate"]
```

| Checkpoint | Evidence |
| --- | --- |
| Local or CI | Build, unit and integration tests, and browser journeys with isolated fixtures. Exercise error paths and write flows here. |
| Private candidate | Run the required production-safe smoke against the exact release artifact while the current release serves users. Verify candidate identity and check the production configuration it can safely exercise. |
| Public after cutover | Verify the exact revision through public DNS, TLS, ingress, and the serving workloads. Repeat the core smoke through that path and run any checks that require live routing. |
| Scheduled production | Reuse the core read-only smoke to detect regressions between releases, including dependency and data changes. |
| Tests with real side effects | Use a separately authorized schedule or deliberate run for charges, bookings, and external messages. Record test ownership, cleanup or reconciliation, and safe frequency. |

Repeating the smoke verifies two different paths. A private candidate can preserve the public hostname for browser behavior while bypassing the real ingress. The public run verifies the cutover, public routing, and dependencies through the actual serving path. Record any scenario that cannot run privately and where it is covered.

## Required release evidence

- Keep one canonical definition for the required recurring smoke, including its scenario IDs, selection, and pass criteria. Reuse it in the release gate and scheduler. Verify the scheduled runner's suite revision against the release-tested definition and record how it is updated. Keep optional checks explicit.
- Record the target, artifact or source revision, phase, suite revision, run ID, terminal result, and safe report reference. A failed, blocked, or missing required check cannot count as a pass.
- Define immediate release failure notification with the phase, revision, and evidence link. After a failed live check, follow the approved recovery policy. When automatic rollback is supported and authorized, restore the previous verified release and check its live behavior. Report a failed or unverified rollback separately from the original test failure.
- Scheduled failures report an incident for investigation. A scheduled check by itself does not authorize rollback. Record the notification route and verify delivery for integrations that claim to send notifications.

For each application, document which gates are enforced, which are manual, where to find evidence, and who owns recovery. Record missing coverage or delivery as a gap in that application’s procedure.
