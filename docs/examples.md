# Example circuits

Seven worked examples ship in [`circuits/`](../circuits/). Each one is covered by
headless behavior tests in [`test/examples.test.mjs`](../test/examples.test.mjs) and
[`test/features.test.mjs`](../test/features.test.mjs) — the
tests assert the *electrical behavior* (what picks up, what trips, what can never
energize simultaneously), so the examples double as executable documentation of what the
engine models.

Load them from the **Circuit ▸** dropdown, via the `load_circuit` tool, or
`VOLTLAB_AUTOLOAD=dol-starter node server.js` to boot straight into one.

---

## dol-starter — the canonical demo

![DOL starter, running](media/dol-starter-dark.png)

A complete Direct-On-Line motor starter, laid out like a real panel drawing:

- **Power circuit** (top): supply X1 → breaker Q1 → fuses F1 → contactor KM1 mains →
  thermal overload KK1 → motor M1
- **Control circuit** (fused separately by F4): KK1 NC 95-96 → STOP S0 (NC) → START S1
  (NO) **∥ KM1 aux 13-14 (seal-in)** → coil A1-A2 → N
- **Signalling**: H1 power, H2 run (across the coil), H3 trip (via KK1 NO 97-98)

**What the engine models here:** 6× FLC inrush, class-10 thermal trip curve (~14.5 s at
locked rotor for a 10 A setpoint), seal-in holding across button release, single-phasing
after a phase loss, coast-down, fuse blowing on short circuit.

**Try it:**

1. Press **S1** — KM1 picks up, motor spins, **H2** lights. Release — seal-in holds.
2. Press **S0** — drops, coasts down.
3. **Faults ▸ Stall rotor**, START again → ~15 s later KK1 trips, **H3** lights. Click
   the red **RESET** on KK1 to recover.

![Tripped overload close-up: red elements, full thermal bar, RESET](media/overload-trip.png)

**Exercise:** swap S1's seal-in for a `selector2` in position I and compare behavior —
what happens on power loss and restoration?

---

## reversing-starter

![Reversing starter running forward](media/reversing-starter.png)

Forward/reverse contactors KM1/KM2 with a **phase-swap** on the motor (L1↔L3) and an
**electrical interlock**: each contactor's NC aux 21-22 sits in the other's coil branch,
making simultaneous energizing electrically impossible — pressing Reverse while running
Forward first drops KM1, and only then can KM2 pick up.

**Try it:** run Forward (S1), then press Reverse (S2) and watch the event log — KM1
drops before KM2 may pick. **Exercise:** try adding a *mechanical*-interlock-style
double-coil pushbutton and compare.

---

## timer-sequence

![Timer sequence with both motors running](media/timer-sequence.png)

Conveyor-style sequencing: S1 starts KM1/M1; the same feed energizes on-delay timer
KT1 (3 s); KT1's contact 15-16 then starts KM2/M2. Both overloads (KK1, KK2) sit in a
series chain back to the coils, so **either** trip stops **both** motors.

**Try it:** press S1, watch the ticker — `KT1 timed out — contact 15-16 closed` ≈3 s
later, then `M2 STARTED`. **Exercise:** set `KT1.delay` to 8 s via `set_param` or the
inspector; trip KK2 and confirm M1 stops too.

---

## elevator-2floor

The minimal elevator: call buttons latch per direction, up/down contactors KM1/KM2
drive the hoist between two limit switches, NC cross-interlocks prevent reversing while
moving, KK1 guards the hoist motor. The down contactor **swaps L2/L3**, so the hoist
motor visibly reverses between calls (check the operator panel: clockwise going up,
counter-clockwise going down). Good for understanding the *call-latch* pattern
before looking at ten floors of it.

**Try it:** call the car from the other floor, watch the direction contactor latch,
the motor spin the other way, and the limit switch kill the run contactor at arrival.

---

## elevator-10floor — the showcase

![10-story relay elevator overview](media/elevator-10floor.png)

A **full 10-story relay elevator** in plain relay logic — 46 components, 174 wires, and
no microcontroller anywhere. Built by [`scripts/generate_elevator10.py`](../scripts/generate_elevator10.py);
its per-floor branches are a great study in generated-but-readable schematics.

Key ideas:

- **5-deck floor cam (`CAM1`)** coupled to hoist motor `M1`: Deck A is COM→F(*position*);
  decks B/C close G/GH and H/HH contacts for every floor **except** the current one —
  the per-floor isolation that a shared junction can't give you.
  Deck D (ICOM→IF) is an isolated indicator deck — wire a floor display there and it
  can never backfeed the control decks. Deck E (P1..10→UP/DN) routes calls above the car
  to `UP` and calls below the car to `DN`, selecting hoist direction automatically (while
  `SelUp`/`SelDn` remain available for manual override/interlock testing).
- **Per-floor call relays K1–K10** latch on car/hall button presses (S1–S10) with their own
  seal-ins and lamps H1–H10.
- **Dispatch chain:** a call at floor n → K(n) → KP (dispatch) → KM_run, gated by the
  cam decks so the car only starts when called *away* from its current floor.
- **Real reversing power path:** KM_run feeds both direction contactors; KM_up passes
  the phases straight through while KM_dn swaps L2/L3, so the hoist motor genuinely
  reverses on down travel. NC aux cross-interlocks (KM_up 21-22 in the KM_dn coil
  path and vice versa) make simultaneous energizing electrically impossible.
- **Auto-travel & auto-reset:** as `M1` runs, it advances `CAM1` floor-by-floor automatically.
  When the cam reaches a called floor, that call resets through the complement deck;
  remaining calls re-dispatch automatically in the appropriate direction after a 1.5 s dwell
  (`KT_dwell`).
- **Protection:** an overload trip locks out dispatch entirely.

**Try it:** press car buttons for floors 8 and 3, watch the call lamps latch, the run
contactor pick, the dwell at each floor, and the calls extinguish in order.
`set_position` moves the car instantly if you want to jump around.

![Contactor bank + floor cam detail](media/elevator-detail.png)

**Exercise:** trip KK1 mid-run, reset it, and confirm dispatch resumes only after the
overload is healthy.

---

## vehicle-drive — the operator's bench

An electric-vehicle / industrial-truck traction drive — the first example built around
the **variable frequency drive** (`vfd`) instead of contactor-on-mains:

- **Power:** X1 → Q1 → F1 → **U1 (VFD)** → M1. The drive synthesizes its own rotating
  field on U/V/W with a configurable ramp (default 25 Hz/s), so the motor starts softly
  and follows the drive's frequency — no inrush slam, no overload relay needed (the drive
  protects itself).
- **Speed reference:** the **accelerator pedal P1** emits a 0–100 % analog reference on
  R+/R- straight into the VFD — drag the pedal in the operator console and watch the Hz
  readout ramp and the motor follow. Its 13-14 pole also acts as a dead-man interlock:
  no foot, no drive.
- **Commands:** key switch SK → P1 interlock → **brake NC pole** P2 → 3-position selector
  SD (**0 = off, I = forward, II = reverse**) → VFD FWD/REV inputs. Switching direction
  mid-drive genuinely plugs the motor through zero.
- **Service brake P2:** the NC pole cuts the drive command, the NO pole lights the brake
  lamps H2/H3, and the pedal mechanically decelerates M1 (bound via its `motor` param) —
  while fighting the drive it pulls extra current, exactly like real brake-against-drive.
- **Safety:** the e-stop SE1 kills the control chain (drive output off, coast-down) and
  lights H4; brake lights stay available even tripped, like a real truck.

**Try it:** key on, SD to I, then drag the throttle to 60 % — watch the drive ramp to
30 Hz and the motor settle at 60 % speed. Flip SD to II mid-drive for plugging. Stand
on the brake. Trip the e-stop and twist it back.

**Exercise:** wire a second pedal in parallel with P1's reference — or replace P1's
analog wiring with the VFD's `ref` parameter and drive it from an agent with `set_param`.

---

## elevator-cop — the elevator with a car operating panel

The full 10-story machine from `elevator-10floor`, plus the operator experience:

- **CS1 (car call panel):** a multi-call floor-selector bound to `CAM1` — press any floors
  in the Car section of the operator console (or on the symbol) and COM-*k* closes in parallel
  with hall button S*k*. Each served floor call automatically clears when the car arrives,
  preventing lockups and letting subsequent hall or car calls dispatch normally.
- **FD1 (floor indicator):** the digit + travel arrows, fed from the cam's new
  **isolated indicator deck** (ICOM-IF1..10) — a separate deck so the display can never
  backfeed the control logic through the run-seal chain. Arrows come from KM_up/KM_dn
  aux contacts, so they show actual travel direction.
- **SE1 (e-stop):** wired into the control feed ahead of F4, so a trip drops calls,
  dispatch, the indicator — everything but supply power. The motor coasts down.

**Try it:** press a car call, watch the arrow light and the dispatch dwell run, then
  walk the car up with the *move car* demo buttons — the digit follows, the arrival
  logic stops the car at the called floor, and the call stays held until cancelled.
  Mid-travel, trip SE1.

**Exercise:** call two floors from *different* sources (hall button + car panel) for the
  same destination and explain why the relay treats them identically.

---

## The PDF drawing set

Any of these can be exported (**Circuit ▸ Export PDF report**) as an IEC 61082-1-style
drawing set — sheet index with tile map, 1:1 tiled A4-landscape schematic sheets with
zone grids, title blocks, legend, component list and event log. The elevator set runs
17 schematic sheets:

![Drawing set index sheet](media/report-index.png)
![Schematic sheet, zone B2: contactors, hoist motor, floor cam](media/report-sheet.png)
