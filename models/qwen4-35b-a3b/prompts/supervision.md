# Supervising a local coding model

Use this guide with the [one-shot prompts](falling-block-one-shot.md) or the [staged test-first prompts](falling-block-test-first.md). The supervisor relays the task, records what the model sends back, runs authorized checks, and reports the observed results. The model authors the game, tests, and fixes.

## Choose the supervision mode before the run

| Mode | Supervisor actions |
| --- | --- |
| First attempt | Send one request with the agreed requirements. Save the exact prompt, raw response, and any cutoff or timeout. If the operator requested tests, extract the files and run the model's code and tests unchanged. Stop and report the result before sending feedback. |
| Test-first with repairs | Request the unit and headless-browser tests, run them against the baseline, then request the implementation. Run the suites and share the actual failures with the model. Let it author the repairs, then rerun the complete suite. Record each round separately. |
| Review | When requested, compare the result with the acceptance criteria and describe what the tests establish. Identify any missing checks separately from failures. |

Changing modes changes what the result means. Ask the operator before adding a repair round or giving a diagnostic hint during a first-attempt evaluation.

## Run the checks

1. Keep the prompt, model response, model build, runtime settings, and elapsed time with the run. Save the initial result before applying repairs.
2. Use a scoped workspace and inspect generated code before executing it. Extract file contents as returned. Record an incomplete file, invalid patch, timeout, or missing dependency as its own outcome.
3. Run the unit and headless-browser suites when requested. For a landing regression, start the game, let the first piece land under gravity, and verify through the rendered board that it locks, the next piece appears, and that piece continues falling. Counting filled cells after landing only establishes that cells are present.
4. Report the command, counts, and exact failures. Record whether the supervisor applied a patch, supplied diagnostic hints, changed a test, or used a separate manual check. If the model could not execute tools, attribute test execution to the supervisor.

## Relay a repair request

Use this prompt only in a repair round the operator requested. Start with the failed assertion and relevant source. Send a diagnosis only if the operator wants a guided run, and record it in the result.

```text
The runner executed your current implementation and the existing tests.

Expected player-visible behavior:
<ACCEPTANCE_CRITERIA>

Observed result and exact test output:
<FAILURES_AND_COUNTS>

Current relevant files:
<SOURCE_AND_TESTS>

Return the smallest applicable patch. Preserve the existing acceptance criteria. If you think a test is invalid, explain why and propose its correction separately. The runner will apply the patch and rerun the full unit and headless-browser suites. State what you could verify with the tools available to you.
```
