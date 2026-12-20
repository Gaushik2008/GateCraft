# GateCraft

Fixed-grid digital logic simulator.

[Official challenge brief](https://geekhaven-scriptwars-2026.vercel.app/tasks/gatecraft)

## Working application

**[Open live demo](https://gatecraft-liard.vercel.app)**

![GateCraft real Chromium screenshot](screenshot.jpg)

[Passing browser and engine verification run](https://github.com/Gaushik2008/GateCraft/actions/runs/50660457653).

## Run locally
Open an HTTP server in the repository:
```sh
python3 -m http.server 8000
```
Visit http://localhost:8000. All application code is vanilla HTML, CSS and JavaScript; no runtime dependencies.

## Features and implementation
- SVG workspace with placement, drag, pin-to-pin wiring, click-to-remove wires and gate deletion.
- AND, OR, NOT, XOR, NOR, input toggle, LED, optional clock; HIGH/LOW indicators.
- Play/pause/step, 1–30 ticks/sec; Half Adder and SR latch presets; JSON import/export and auto-save.

### Technical answers
1. `stepSimulation(g)` reads node values into prev, maps each directed input pin to its previous source value, computes next, then commits all values. In the NOR latch starting Q=1, NQ=0, set R=1 and S=0: tick one Q becomes 0, NQ remains 0 because it still reads old Q=1. Tick two NQ becomes 1 because it reads Q=0. Returning R=0 preserves Q=0, NQ=1. Direct mutation makes outcomes depend on iteration order and breaks synchronous propagation.
2. `Engine.remove()` filters the selected node and every wire whose source or destination matches its ID. The app cancels pending wire source, clears selection, saves and rerenders. `Engine.validate()` rejects duplicate IDs, invalid pins, dangling edges and oversized circuits. New gates use crypto.randomUUID(), avoiding collisions with imported IDs in normal operation.
   
### JSON schema
`{nodes:[{id,type,x,y,value}],wires:[{from,to,pin}],tick}`. Values are 0/1, pin indices zero-based; positions are bounded within the grid. One incoming wire per pin. Unconnected pins read 0.

### Limitations
This is a discrete synchronous teaching simulator, not analog electronics. Feedback can oscillate in invalid latch states (both inputs asserted). No recursive evaluation is used.

## Challenge acceptance evidence

| Area | Implementation |
|---|---|
| Workspace | Place, drag and delete gates on fixed SVG grid |
| Wiring | Pin-to-pin connection, individual wire deletion, HIGH/LOW colors |
| Simulation | Double-buffered ticks; play, pause, step, speed |
| Feedback | SR latch and clock, plus half adder preset |
| Persistence | JSON import/export, local auto-save and validation |
| Optional stories | Clock pulse and undo/redo |

The passing verification run covers engine regressions, simulated DOM interactions, actual Chromium smoke tests and 390px layout overflow checks. See Limitations for remaining edge cases.

## Tests
```sh
node --check engine.js
node --check app.js
node test.js
```
Expanded engine tests, simulated DOM integration and real Chromium smoke checks passed on GitHub Actions. Browser smoke exercised the primary workflow, checked JavaScript console/page errors, and checked horizontal overflow at 390px. This is targeted verification, not proof of every possible browser/device combination.

## Judge demo (60 seconds)
Load Half adder, select an input and toggle it, then step twice and examine live SUM and CARRY. Play the SR latch, inspect its outputs, delete a gate, undo and redo, then export/import the circuit.

## Verified regression coverage
1,000 circuit ordering/JSON cases, truth tables, 10,000 feedback ticks, simulated DOM gate selection, live output, undo/redo and preset loading.

Run the optional DOM integration smoke test with Node.js and jsdom installed in the testing environment: `node dom_smoke.cjs`. This dependency is used only for tests, never by the application.

## Deployment
Import this repository into Vercel. Select **Other**, leave build command empty and serve the repository root. No environment variables. Alternatively deploy as any static HTTPS site. Current production URL: [https://gatecraft-liard.vercel.app](https://gatecraft-liard.vercel.app). Open it and verify the user stories after each deployment.

## Submission status
Source implementation, local tests, Chromium CI and screenshot evidence completed. Public Vercel application opened successfully in Chromium on 20 December 2026. Live page availability was verified; the detailed browser acceptance suite ran against the candidate source, not every production interaction. Verify organizer AI-assistance/disclosure rules before submitting. Implementation was AI-assisted.

Optional browser smoke script: install Playwright for Python and Chromium in your test environment (not application dependencies), start the local server, and run `python browser_smoke.py`. It captures a screenshot after interaction checks. The script passed in GitHub Actions; local execution requires a supported Chromium installation.

## Quality sprint changes

Alternative explicit output/input pin selectors with replacement feedback and undo, plus a fit-to-viewport board mode. Added exact replacement/rollback and narrow-viewport browser checks. Existing drag-and-click pin wiring remains available.

New browser regression checks are included in the verification workflow. Test results for these changes should be confirmed against the associated commit before submission.
