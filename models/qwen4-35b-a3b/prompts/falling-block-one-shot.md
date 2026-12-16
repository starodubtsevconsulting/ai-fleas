# Falling-block game — one-shot prompts

These are prompts from two separate runs in the [M5 Pro pilot](../benchmarks/m5-pro/falling-block-web-game-2026-12-15.md). Use a fresh model conversation per prompt. The first run used a 3,100-token API output limit. The second used a 65,536-token context with no separate API output cap. To reproduce the second run, substitute the URL of the served game for `<APP_URL>`.

## Initial single-file prompt

```text
You are the implementation agent. In one response, build an original falling-block puzzle web game called Block Foundry, in the same genre as Tetris, with a distinct visual identity, board dimensions and piece set. Return only a complete, standalone HTML document with inline CSS and JavaScript, no network dependencies. Aim for polished and compact. Include falling mixed-size pieces, rotation and collision, clearing complete rows, scoring, increasing speed, next piece, pause and restart, keyboard and touch controls, and game over. Use an original board and piece set. Make it playable immediately. Keep your answer below 3000 tokens.
```

## One-shot prompt with unit and headless-browser tests

```text
Fresh project, no prior code. Build FOUNDRY SHIFT, an original falling-block browser puzzle on a 9x16 board with five original mixed-size shapes, automatic gravity (about 650 ms per row), movement, rotation, hard drop, row clear, scoring, next-piece preview, pause/resume and restart. The player must see bright blocks descend on the main board after Start without further input. Provide an original dark copper visual treatment. Keep it compact, aiming for fewer than 4200 output tokens, but finish all files. Work test-first by writing two suites before the implementation: (1) Node node:test engine units for elapsed-time gravity, pause, collision, lock/spawn, row clearing and score; (2) Node node:test plus Playwright headless installed Chrome (chromium.launch({channel:'chrome',headless:true})) to open the actual URL <APP_URL>, capture page errors, click Start, confirm colored main-board pixels appear and move downward without further input, then verify pause or hard drop. Use a reliable deterministic browser clock with Playwright page.clock where practical or bounded polling. Always close browser in cleanup so failures terminate. Browser test must verify visible main-board pixels or cells, not just engine state or next panel. Use a shared engine in engine.js that works in both Node and browser (if using module.exports guard it, and explicitly export through a guarded browser namespace). The operator will run the tests, so do not claim to have run them. Output exactly four fenced bodies and no other text: javascript (engine.test.cjs), javascript (browser.test.cjs), javascript (engine.js), html (index.html). All game assets local, no dependencies for playing.
```
