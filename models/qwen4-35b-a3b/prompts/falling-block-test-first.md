# Falling-block game — staged test-first prompts

These are the first two prompts from the staged Ember Stack run in the [M5 Pro pilot](../benchmarks/m5-pro/falling-block-web-game-2026-12-15.md). Substitute the served app URL for `<APP_URL>`. The implementation prompt uses placeholders for the exact brief and generated tests that were passed to the model.

## Phase 1 — write tests

```text
You are the sole author of the tests and game. Phase 1 TESTS ONLY, write before implementation. Design tests for a fresh original falling-block game named Ember Stack: 9 columns x 16 rows, five mixed-size shapes, gravity every 650ms, move/rotate, hard drop, lock and spawn, clear rows, score, pause/resume, restart, and next preview. Define this public contract: Node require('./engine.js') exports createGame(rng) and constants ROWS/COLS. Game has tick(ms), start(), togglePause(), move(dx), rotate(), hardDrop(), and readable board (row arrays with 0 empty), active {x,y,cells:[{x,y}] local coords}, score, paused. Rotation bounds assertions must use absolute board coordinates. Browser URL <APP_URL>, buttons #start, #pause, #restart, main board #board and rendered grid cells #board .cell with data-row and data-col, solid occupied cells also have .filled. Preview #next, score #score. Write runnable Node node:test units and real black-box Playwright headless Chrome end-to-end tests via require('playwright') and chromium.launch({channel:'chrome',headless:true}). Browser tests use visible rendered solid cells on the main board and check their row increases with no input after Start. Use page.clock.install and advance time or reliable polling. Drive pause and hard drop through UI, no internal game state via window or instrumentation. Capture uncaught browser errors. Always close browser in cleanup. Unit tests should cover gravity, pause/resume, collision/rotation, locking/scoring and row clearing using reproducible arrangements. Keep tests short and precise. Output exactly two fenced javascript code bodies, first engine.test.cjs, second browser.test.cjs. No implementation in this phase.
```

## Phase 2 — implement against the tests

```text
Phase 2 IMPLEMENTATION. The tests you authored below already exist unchanged. The baseline fails because engine.js and the app are absent. Implement the complete Ember Stack game from scratch to meet the tests and the brief. Ensure visible board rendering uses the same engine as the units, with real gravity and controls. Before responding, mentally check the exact assertions against your implementation, including test setup, local vs absolute coordinates, stop conditions and the Playwright mock clock. Do not edit tests or claim they ran. Keep the implementation compact. Output exactly two fenced bodies: javascript for engine.js and html for index.html.

Original brief:
<PHASE_1_PROMPT>

Unit suite:
<ENGINE_TEST_SOURCE>

Browser suite:
<BROWSER_TEST_SOURCE>
```

## Run and record

Save the generated files as named in each prompt. Serve the app with a local HTTP server and install Playwright and Chrome for the browser suite. Run both suites from the app directory with `node --test engine.test.cjs browser.test.cjs`. Preserve this first implementation result before sending the failure output back to the model. After each model-authored repair, rerun both suites and record the separate outcome. The pilot used run-specific diagnostic prompts after phase 2.

See the [supervision guide](supervision.md) for recording first attempts and running authorized repair rounds.
