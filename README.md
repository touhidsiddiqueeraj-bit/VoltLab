# <picture><source media="(prefers-color-scheme: dark)" srcset="docs/media/icon-64.png"><img src="docs/media/icon-64.png" width="64" align="left" alt="VoltLab logo"></picture> VoltLab — Motor Control Circuit Simulator

[![CI](https://github.com/touhidsiddiqueeraj-bit/VoltLab/actions/workflows/ci.yml/badge.svg)](https://github.com/touhidsiddiqueeraj-bit/VoltLab/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Node](https://img.shields.io/badge/node-%E2%89%A518-brightgreen)](package.json)
[![Electron](https://img.shields.io/badge/electron-33-47848F?logo=electron&logoColor=white)](https://www.electronjs.org/)
[![MCP](https://img.shields.io/badge/MCP-server-8A2BE2)](https://modelcontextprotocol.io/)

A minimal, cross-platform simulator for **electromechanical motor-control circuits** —
DOL starters, interlocks, seal-in logic, on-delay sequencing, reversing starters, even a
full 10-story relay elevator with a car operating panel. Place contactors, thermal
overloads, push buttons, lamps and 3-phase motors on a schematic, wire them
terminal-by-terminal, and watch the live simulation: phase-colored wires, inrush current,
overload trips, coast-down. Drive it like a machine: a **variable frequency drive** with an
**accelerator pedal** and **service brake** for vehicle designs, **e-stop mushrooms**,
floor indicators and car-call panels for elevator designs — all real electrical devices,
not decoration.

And the twist: the whole app is **agent-controllable over MCP** — an LLM agent can build,
wire, break, fault, document and film circuits entirely through tool calls.

<img src="docs/media/logo-card.png" width="240" align="right" alt="VoltLab logo">

![VoltLab running the DOL starter demo](docs/media/dol-starter-dark.png)

https://github.com/touhidsiddiqueeraj-bit/VoltLab/raw/main/docs/media/dol-starter-demo.mp4

> *The app scripting its own demo video: press START → seal-in holds → STOP → coast-down.*
> *(Click the link above to play — GitHub doesn't inline-play repo videos.)*

---

## Highlights

- **Live physics, not animation** — a real per-tick solver: union-find netlists, phase
  propagation, 6× FLC inrush, class-10 thermal trip curves, single-phasing after phase
  loss, motor coast-down, fuse blowing on short circuit.
- **23 device types** with IEC-style SVG symbols drawn in-phase-colors: supplies,
  breakers, fuses, contactors (main + NO/NC aux + coil), thermal overloads (95-96 / 97-98),
  on-delay timers, NO/NC push buttons, selectors (2- and 3-position), **e-stop**,
  **accelerator/brake pedals**, **variable frequency drive** (synthesized rotating field,
  frequency ramp, FWD/REV inputs), lamps, buzzer, **floor indicators**,
  **car-call panels**, 4-deck floor cams, junctions.
- **Operator console** — the bottom panel is device-driven: it grows real controls for
  whatever the circuit contains: hold-to-press buttons, drag-able throttle/brake pedals,
  drive Hz + direction readouts, a floor indicator with travel arrows, car-call grids,
  move-the-car demo buttons and a big e-stop mushroom.
- **MCP agent layer** — 29 tools over stdio JSON-RPC or plain HTTP. Point Claude/ZCode/any
  MCP client at it and it runs the panel like a virtual training bench.
- **Self-documenting exports** — the app produces an IEC 61082-1-style multi-sheet PDF
  drawing set (zone grids, title blocks, sheet index) and a scripted 720p demo video of
  any circuit, on demand, from the GUI *or* from an agent tool call.
- **Light + dark themes**, minimal chrome, zoom (25–300 %, Ctrl+wheel, Fit), inspector,
  collapsible event log, and an **11-step interactive tutorial** with action gates.
- **Zero runtime dependencies** — the server, simulator and MCP bridge are pure Node
  stdlib. Electron is the only (dev) dependency.

## Quick start

**⚡ Live demo, zero install:** the `docs/` folder doubles as a
[GitHub Pages](https://pages.github.com/) site with the **real simulator running in your
browser** — enable *Settings → Pages → Deploy from branch → `main` → `/docs`* and open
`https://<user>.github.io/VoltLab/`. The demo page embeds the actual `sim/engine.js`
(client-side; no backend needed for the interactive tour).

```bash
git clone https://github.com/touhidsiddiqueeraj-bit/VoltLab.git
cd VoltLab

npm run serve          # browser mode → http://127.0.0.1:8123  (zero npm dependencies)

# Optional — only needed if running the local Electron window:
npm install
npm start              # Electron desktop window (same app, same API)
```

The UI is deliberately minimal: one toolbar (run / step / advance + **Faults** and
**Circuit** menus), a text palette on the left, an inspector on the right, and a
collapsible event-log drawer with a live ticker. Click a palette entry, click the canvas
to place; click two terminals to wire. The 🎓 button starts the interactive tutorial.

### First scenario (60 seconds)

1. The **DOL starter** demo loads running — breaker Q1 on, **H1** power lamp lit.
2. Click the **S1 START** button → contactor **KM1** picks up, the motor spins up,
   **H2** lights. Release — the seal-in aux contact 13-14 keeps it running.
3. Click **S0 STOP** → contactor drops, motor coasts down.
4. **Faults ▸ Stall rotor**, then START again → locked rotor draws ~60 A → after ~15 s
   **KK1 trips**, the contactor drops and **H3** lights. Click the red **RESET** on the
   overload to recover.

![Overload trip: red heating elements, full thermal bar, RESET button](docs/media/overload-trip.png)

## Example circuits

Seven worked examples ship in [`circuits/`](circuits/) — each validated headlessly in
[`test/examples.test.mjs`](test/examples.test.mjs) and
[`test/features.test.mjs`](test/features.test.mjs). Ideas, wiring walk-throughs and
exercises per circuit live in [`docs/examples.md`](docs/examples.md).

| Circuit | What it demonstrates |
|---|---|
| `dol-starter` | Direct-On-Line start/stop, seal-in holding, class-10 overload trip, trip lamp |
| `reversing-starter` | Forward/reverse contactors, phase-swap wiring, electrical interlock that makes simultaneous energizing impossible |
| `timer-sequence` | On-delay timer starts a second conveyor motor 3 s after the first |
| `elevator-2floor` | Call latching for up/down contactors, travel limits, NC cross-interlock, hoist overload |
| `elevator-10floor` | **Full 10-story relay elevator**: 4-deck floor cam = car position, per-floor call relays K1–K10, auto-reset via complement decks, dispatch chain with dwell timer, reversing contactors with phase swap + NC cross-interlock — 46 components, 174 wires |
| `vehicle-drive` | **Electric vehicle drive**: VFD with synthesized rotating field, accelerator pedal as analog speed reference (drag it in the console), service brake with NC drive interlock + mechanical deceleration + brake lamps, key switch, FWD/OFF/REV selector, pedal dead-man interlock, e-stop |
| `elevator-cop` | **Elevator with car operating panel**: the 10-story machine plus a car-call panel (floorselector), a floor indicator with up/down travel arrows (floordisplay + the cam's isolated indicator deck) and an e-stop in the control feed |

![The 10-story relay elevator circuit](docs/media/elevator-10floor.png)

*The 10-story elevator — the dispatch bank: run contactor, thermal overload, up/down
contactors and the 4-deck floor cam.*

![Elevator contactor bank detail](docs/media/elevator-detail.png)

## Documentation

| Doc | Contents |
|---|---|
| [Live demo](https://touhidsiddiqueeraj-bit.github.io/VoltLab/) | The real engine running on GitHub Pages — no install |
| [docs/architecture.md](docs/architecture.md) | How the engine, host, UI and MCP layer fit together; the solver model; design constraints |
| [docs/mcp.md](docs/mcp.md) | Complete 29-tool MCP reference + raw HTTP equivalents + worked agent session |
| [docs/circuit-format.md](docs/circuit-format.md) | The circuit JSON schema — components, wires, waypoints, demo scripts |
| [docs/examples.md](docs/examples.md) | Guided tour of every example circuit with scenarios to try |
| [docs/apk.md](docs/apk.md) | VoltLab on Android — **Tier 1 + Tier 2 shipped**: operator demo (1.1.0) and the full offline editor (1.2.0) |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Dev setup, test layout, how to add devices and circuits |

## Agent control (MCP)

Start the app (either mode), then register the stdio bridge with your MCP client:

```json
{
  "mcpServers": {
    "voltlab": {
      "command": "node",
      "args": ["/path/to/voltlab/mcp/server.mjs"],
      "env": { "VOLTLAB_URL": "http://127.0.0.1:8123" }
    }
  }
}
```

The bridge is dependency-free, speaks newline-delimited JSON-RPC 2.0 over stdio, and
serves the tool catalog verbatim from [`sim/api.js`](sim/api.js) — the single source of
truth shared with the HTTP API. The toolbar **MCP** button shows the live connection
status and this exact config, ready to copy:

![MCP status panel with ready-to-paste client config](docs/media/mcp-panel.png)

A taste of the 29 tools (full reference in [docs/mcp.md](docs/mcp.md)):

| Group | Tools |
|---|---|
| Build | `add_component`, `connect`, `disconnect`, `move_component`, `remove_component`, `list_terminals` |
| Operate | `press_button`, `release_button`, `set_switch`, `set_selector`, `set_pedal`, `set_position`, `set_floor`, `set_param` |
| Break | `inject_fault` (phase_loss / overload / stall / short_circuit), `clear_fault`, `replace_fuses`, `reset_overload` |
| Observe | `get_state`, `list_components`, `list_wires`, `get_log`, `sim_control` (run/pause/step/advance/reset) |
| Library | `load_circuit`, `save_circuit`, `clear_circuit` |
| Document | `export_pdf`, `export_video`, `screenshot` |

The same catalog is reachable without MCP — plain HTTP:

```bash
curl -X POST http://127.0.0.1:8123/api/command \
  -H 'Content-Type: application/json' \
  -d '{"tool": "press_button", "args": {"id": "S1"}}'

curl http://127.0.0.1:8123/api/state | jq    # full snapshot (or stream /api/events via SSE)
```

## Self-documenting exports

**Circuit ▸ Export PDF report** produces a proper drawing set, not a shrunken screenshot:

- **Sheet 1 — index**: title block, full-circuit overview with numbered tile map, sheet index (zone → sheet)
- **Sheets 2…n — schematic** tiled 1:1 across A4-landscape sheets with overlap, IEC-style zone reference grids and per-sheet title blocks
- Then symbol legend, component list and event log, in a light print theme

![PDF drawing set index sheet](docs/media/report-index.png)
![PDF schematic sheet with zone grid and title block](docs/media/report-sheet.png)

**Circuit ▸ Record demo video** makes the app *perform its own circuit*: per the circuit's
`demo` script it presses every button on the live simulation while recording 720p @ 25 fps
with per-step captions and a camera that eases toward whatever it's operating. Saved as
webm, transcoded to mp4 when ffmpeg is available.

Both exports are also agent tools (`export_pdf`, `export_video`) — an agent can document
any circuit it builds.

### Where your files go

Exports and saved circuits are written to the OS data directory — never inside the
(read-only) install — so they survive updates and work from an AppImage:

| | Path |
|---|---|
| Linux | `~/.config/voltlab/exports`, `~/.config/voltlab/circuits`, `~/.config/voltlab/mcp/server.mjs` |
| Windows | `%APPDATA%\voltlab\exports`, `%APPDATA%\voltlab\circuits`, `%APPDATA%\voltlab\mcp\server.mjs` |
| macOS | `~/Library/Application Support/voltlab/exports`, `.../circuits`, `.../mcp/server.mjs` |
| `node server.js` | writable checkout uses `exports/`, `circuits/`, and its own `<install>/mcp/server.mjs` |

The Electron log line `exports → …` prints the exact location at startup.

## Tutorial

The 🎓 button runs an 11-step interactive tutorial: palette + placement, wiring terminals,
running the DOL starter (press START, watch seal-in, STOP), overload faults and reset,
then tours of the Circuit/MCP menus. Steps marked 👆 stay locked until you actually
perform the action.

![Interactive tutorial with spotlight and completion gate](docs/media/tutorial.png)

## Tests & CI/CD

```bash
npm test                        # engine + circuits + features + local-api + packaging + MCP e2e (70 tests)
node --test test/dol.test.mjs   # just the DOL physics scenario (14 tests)
npm run test:mcp                # MCP JSON-RPC end-to-end (24 checks)
npm run check:syntax            # syntax-check all JS/ESM modules
npm start -- --smoke            # optional: local Electron headless self-test → SMOKE OK
```

### CI/CD pipeline & GitHub Electron build worker

Desktop Electron compilation and packaging run in **GitHub Actions** instead of local developer builds:

- **CI ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)):** on every push to `main`, pull request, or manual dispatch, verifies JS syntax, confirms `docs/demo/` matches source, builds the offline web bundle, runs all **70 tests** across Node 18/20/22, and dispatches the reusable cross-platform worker in `unpackaged` mode (uploading CI build bundles and running `xvfb-run --smoke` on Linux).
- **Build worker ([`.github/workflows/electron-worker.yml`](.github/workflows/electron-worker.yml)):** reusable `workflow_call` matrix across `ubuntu-latest`, `windows-latest`, and `macos-latest` runners executing `npm run ci:build` (`electron-builder --publish never`), checking bundled `mcp/server.mjs`, and verifying packaged Linux boot + `userData` MCP staging.
- **Release CD ([`.github/workflows/release.yml`](.github/workflows/release.yml)):** on every `v*` tag push (or *Actions → Release → Run workflow*), invokes the worker matrix in `installers` mode, packages the offline web bundle, generates `SHA256SUMS.txt`, and attaches all artifacts to a GitHub Release ([latest release](https://github.com/touhidsiddiqueeraj-bit/VoltLab/releases/latest)):

| Platform | Artifacts |
|---|---|
| Windows | `VoltLab-Setup-x.y.z-x64.exe` (NSIS installer) + `VoltLab-Portable-x.y.z-x64.exe` |
| macOS | `VoltLab-x.y.z-arm64.dmg` (Apple Silicon) + `VoltLab-x.y.z.dmg` (Intel, x64) — unsigned, right-click → Open |
| Linux | `VoltLab-x.y.z-x86_64.AppImage` + `voltlab_x.y.z_amd64.deb` |
| Web (offline) | `VoltLab-offline-x.y.z.tar.gz` — self-contained browser editor (`?local=1`) |
| Checksums | `SHA256SUMS.txt` |
| Android | `VoltLab-x.y.z.apk` — built with Capacitor ([details](docs/apk.md)) |

Plain `git tag v1.3.2 && git push --tags` triggers the full CI/CD release pipeline.

- Engine tests drive the real DOL scenario headlessly: pick-up, seal-in, trip timing,
  phase loss, fuse blowing — no browser involved.
- `test/mcp.e2e.mjs` spawns the real HTTP host **and** the real MCP stdio server, then
  drives the full user scenario purely through `tools/call` (24 checks).
- `test/packaging.test.mjs` pins read-only-install fallbacks, dynamic `/api/health`
  `mcpScript` resolution, and the mobile fit floor.

## Project layout

```
.github/workflows/ CI, Release CD, and reusable cross-platform Electron build worker
sim/devices.js     device registry: terminals, params, defaults (shared by engine & renderer)
sim/engine.js      the solver: per-tick DSU netlist, phase propagation, thermal model
sim/api.js         tool catalog + dispatcher — single source of truth for HTTP and MCP
server.js          dependency-free HTTP host: static app/, /api/*, SSE state stream
app/               the web UI (IEC SVG symbols, palette, wiring, inspector, log drawer)
electron/main.mjs  Electron shell (+ --smoke / --screenshot / --headless / --check modes)
mcp/server.mjs     MCP stdio server → proxies tools/call to the HTTP API
circuits/          circuit library (7 examples, JSON)
scripts/           demo-page sync, syntax verification, offline bundle & APK build scripts
test/              engine, circuit, feature, local-host, packaging & MCP E2E tests
docs/              GitHub Pages site: landing page + live demo + deep-dive docs
```

## Environment variables

| Variable | Purpose |
|---|---|
| `VOLTLAB_PORT` | Server port (default 8123; Electron prints its port if 8123 was taken) |
| `VOLTLAB_AUTOLOAD=none` | Start with an empty canvas instead of the DOL demo |
| `VOLTLAB_URL` | MCP bridge → app URL (default `http://127.0.0.1:8123`) |
| `VOLTLAB_MCP_SCRIPT` | Override the MCP script path advertised by `/api/health` and the MCP panel |
| `VOLTLAB_EXPORTS_DIR` | Override where `node server.js` writes exports (packaged apps always use the OS data dir) |
| `VL_CHROMIUM_FLAGS` | Comma-separated extra Chromium switches for the Electron shell |

## Acknowledgments

VoltLab is an open, cross-platform reimagining of the ideas behind the classic Windows
EKTS (Electrical Control Techniques Simulator). All code in this repository is original.

## License

[MIT](LICENSE) © 2026 Touhid Siddiquee Raj
