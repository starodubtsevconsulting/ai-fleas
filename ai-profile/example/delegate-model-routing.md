# Example role model lists

This is an **illustrative configuration shape** for the
[delegate model routing design](../../ai-workflows/_common/agents/delegate-model-routing.md).
The current adapters do not read the shared route entries below. The
[runnable Pi example](commands-config/pi-agents/config.yml) uses the supported
`workflows.dev.model_choices` setting. Select `--model dedicated-coder` or
`--model shared-gpu` when preparing or launching the Dev Coder with that
example profile. These switches select the Coder's model before launch.
The Pi example uses `loopback` for the workstation endpoint and `lan` for
the separate GPU host.

Each role lists the routes it may use, in preference order. A route identifies a
delegate platform and an inference binding. Multiple roles can reference the
same route. The provider catalog resolves the host, connection, and exact model
ID for a self-hosted entry. The managed cloud entry uses a platform model ID.

```yaml
# Illustrative only
routes:
  workstation:
    platform: pi-cli
    model: inherit
  gpu-host:
    platform: pi-cli
    provider: rtx-3080-ti-model-provider
    connection: lan
    model: qwen-hermes
  cloud:
    platform: codex-app
    provider: openai
    model: gpt-6.2-sol
    reasoning: low

roles:
  coder:
    routes: [workstation, gpu-host, cloud]
  designer-reviewer:
    routes: [gpu-host, cloud, workstation]
  command-runner:
    routes: [workstation, gpu-host]
```

- **Workstation** uses the calling Pi session's active provider and model. In
  this example that session starts on a model hosted on the workstation.
- **GPU host** uses the LAN connection in the [example provider catalog](local-ai-providers.yml).
  Its model alias resolves to `qwen3.5-9b-q4_k_m`. The catalog's
  `remote` connection would reach the same host through its external endpoint.
- **Cloud** uses a Codex App model with Low reasoning. This entry is eligible
  only when the coordinator can launch that platform and the assignment may use
  managed cloud inference.

If the workstation has no free slot and the GPU route is healthy and idle,
the coordinator can send Coder to the GPU. If the user says “use the GPU,”
an unavailable GPU blocks that assignment. Model selection leaves Command
Runner subject to the same registered command and project checks.
