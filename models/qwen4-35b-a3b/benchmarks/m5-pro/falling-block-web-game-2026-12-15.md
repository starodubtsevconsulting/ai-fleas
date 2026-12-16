# Qwen4-35B-A3B on M5 Pro — local coding delegation pilot

This exploratory pilot asked whether a local model could take a bounded web-development assignment, produce usable code and tests, and revise its output after receiving real failures. The task was an original falling-block browser game. Acceptance required visibly falling pieces, playable controls, and passing engine and headless-browser checks. Prompts and acceptance coverage changed between runs, so these results do not rank models or represent a controlled benchmark.

## Deployment and measurement

| Field | Observed configuration |
| --- | --- |
| Hardware | Apple M5 Pro, 48 GiB unified memory |
| OS and runtime | macOS 27.2.1, llama.cpp 1.1.1-dev build 13355, commit `94f0743eb` |
| Model | Qwen4-35B-A3B, Unsloth GGUF `UD-IQ2_XXS` at 2.0625 bits per weight |
| Weight files | 23.40 GB, or 21.79 GiB, across two shards |
| Configured context | 4,096 tokens initially, then 65,536 tokens with one server slot and no separate server output cap |
| Harness and tools | Direct llama.cpp chat-completions endpoint. No autonomous agent harness, tools exposed to the model, or separate judge. An external coordinator supplied files, applied model-authored patches, ran Node.js and Playwright in headless Chrome, and sometimes provided diagnostic guidance. |
| Short inference sample | 42 input tokens and 1,150 generated tokens. Runtime reported 145 tokens/s for the uncached prompt, 60.5 tokens/s generation, and 19.0 s generation time. TTFT and end-to-end wall time were not recorded for this sample. |
| Resident memory | 12.9 GiB warm idle and 12.5 GiB during generation, including resident mapped pages |
| macOS physical footprint | 6.0 GiB warm idle and 6.5 GiB during generation. This is a different accounting metric from resident memory. |

Memory values are snapshots, not a cold-load or sustained long-context peak. Swap was present. The short-prompt measurement does not establish memory requirements at full configured context. Power and accelerator utilization were not recorded. [Model card](https://huggingface.co/Qwen/Qwen4-35B-A3B) · [GGUF build](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF)

## Reuse the prompts

- [One-shot prompts](../../prompts/falling-block-one-shot.md) includes the first single-file request and the later request for unit and headless-browser tests in one reply.
- [Staged test-first prompts](../../prompts/falling-block-test-first.md) includes the prompt that generated the unit and browser suites before implementation, plus the follow-up that used those suites as the contract.

- [Supervision guide](../../prompts/supervision.md) explains when to record a first attempt, run regression checks, and relay test failures in an authorized repair round.

## Results by run

| Run | Outcome |
| --- | --- |
| Initial single-file build | An explicit 3,100-token request cap cut off the response mid-function after about 54 seconds. The coordinator completed the event loop and controls. A separate rendering error stopped gravity until a guided model patch corrected it. |
| Fresh build with unit tests first | One complete 12,486-token reply, about 213 seconds of generation. The first suite passed 23/26. The browser board was blank even though gravity unit tests passed. The page expected the board dimensions on `window`, where the engine had not published them. A subsequent model-authored browser regression reproduced the failure and passed after a guided export fix. |
| Fresh build with unit and browser tests | One complete 4,691-token reply, about 75 seconds of generation. The unit suite passed 7/8 and the headless-browser suite passed 4/4. The failed rotation test compared piece-local coordinates against board bounds. Some browser checks inspected internal state. A separate visual check confirmed a piece fell. |
| Staged test-first build with feedback | Model-authored tests preceded implementation. First implementation passed 30/40. After several feedback and repair turns, two full runs passed 31 unit and 9 headless-browser tests. Repairs included browser exports, live engine state and a deterministic fixture for testing two piece sizes. These results include coordinator guidance. |
| Follow-up features | The first color patch assigned colors by spawn order. After guided revisions, 42/42 tests passed. A later single-response audio patch passed all five new audio tests. Full regression passed 46/47, with an existing console-error check detecting a missing favicon HTTP 404. |

The first implementation and the final passing state answer different questions. A complete reply establishes that this deployment can return a substantial patch. Passing results after prompted revisions establish that a coordinator can use it in an iterative workflow. They do not establish unattended delivery or autonomous tool use.

## Remaining gaps

The final staged suite covered gravity, pause and resume, hard drop, restart and DOM rendering. Row-clear assertions did not establish that rows shift correctly or that the correct bonus is awarded. Game-over and wall-kick behavior lacked targeted acceptance checks. The audio test detected an oscillator event at natural landing and filled cells afterward, but did not establish that a second piece visibly spawned and continued falling. A separate user report of a first-landing freeze was not independently reproduced in the original browser session. The diagnosis request timed out after 130 seconds.

For a repeatable delegation trial, preserve the original prompt and first response, give the worker a scoped runner that returns failures, and score first-pass browser acceptance separately from repair rounds. Compare harnesses only after rerunning the same task and acceptance checks under each harness.
