// test/elevator10.test.mjs — the 10-story relay elevator.
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Engine } from '../sim/engine.js';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const j = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'circuits', 'elevator-10floor.json'), 'utf8'));

function load() {
  const e = new Engine();
  e.loadCircuit(j, 'elevator-10floor');
  e.step(0.1);
  return e;
}
const st = (e, id) => e.components.get(id).state;
const travel = (e, from, to) => {
  const step = from < to ? 1 : -1;
  for (let f = from + step; f !== to + step; f += step) {
    e.setPosition('CAM1', f);
    e.step(0.15);
  }
};

test('idle car: no calls, nothing runs', () => {
  const e = load();
  assert.equal(st(e, 'KM_run').energized, false);
  assert.equal(st(e, 'KP').energized, false);
  assert.equal(st(e, 'M1').speed, 0);
});

test('call registers, car runs, serves the floor and resets', () => {
  const e = load();
  e.pressButton('S5');
  e.advance(2); // 1.5s dispatch dwell + relay chain
  assert.equal(st(e, 'K5').energized, true, 'call 5 latched');
  assert.equal(st(e, 'H5').lit, true, 'floor 5 lamp lit');
  assert.equal(st(e, 'KM_run').energized, true, 'run contactor engaged');
  assert.equal(st(e, 'KM_up').energized, true, 'up contactor engaged (SelUp on)');
  assert.equal(st(e, 'M1').dir, 1, 'phase order through KM_up drives the motor forward');
  assert.ok(st(e, 'M1').speed > 0.2, `hoist motor running up (speed ${st(e, 'M1').speed.toFixed(2)})`);
  e.pressButton('S5', false);
  e.advance(2);
  assert.equal(st(e, 'KM_run').energized, true, 'still running mid-shaft');
  assert.equal(st(e, 'K5').energized, true, 'call held while traveling');
  travel(e, 1, 5);
  e.step(0.3);
  assert.equal(st(e, 'KM_run').energized, false, 'stopped at floor 5');
  assert.equal(st(e, 'K5').energized, false, 'call auto-reset on arrival');
  assert.equal(st(e, 'H5').lit, false);
  e.advance(6);
  assert.ok(st(e, 'M1').speed < 0.06, 'motor coasted down');
  e.advance(2);
  assert.equal(st(e, 'KM_run').energized, false, 'car holds with no pending calls');
});

test('pending calls re-dispatch automatically after a stop', () => {
  const e = load();
  e.pressButton('S8'); e.advance(2); e.pressButton('S8', false);
  e.pressButton('S9'); e.advance(2); e.pressButton('S9', false);
  assert.equal(st(e, 'KM_run').energized, true);
  travel(e, 1, 8);
  e.advance(0.6);
  assert.equal(st(e, 'KM_run').energized, false, 'stopped at 8 (dwell)');
  assert.equal(st(e, 'K8').energized, false, 'floor 8 served and reset');
  assert.equal(st(e, 'K9').energized, true, 'floor 9 call still pending');
  e.advance(2);
  assert.equal(st(e, 'KM_run').energized, true, 'auto re-dispatch toward 9 after dwell');
  assert.ok(st(e, 'M1').speed > 0.2, 'motor running again');
  travel(e, 8, 9);
  e.advance(0.6);
  e.advance(3);
  assert.equal(st(e, 'K9').energized, false, 'floor 9 served');
  assert.equal(st(e, 'KM_run').energized, false, 'holds at 9 — no calls left');
});

test('down direction: automatic reversal when called below car position', () => {
  const e = load();
  e.setPosition('CAM1', 7);
  e.step(0.1);
  e.pressButton('S3');
  e.advance(2);
  e.pressButton('S3', false);
  assert.equal(st(e, 'KM_dn').energized, true, 'down contactor engaged automatically');
  assert.equal(st(e, 'KM_up').energized, false, 'up contactor off');
  assert.equal(st(e, 'M1').dir, -1, 'KM_dn swaps L2/L3 — motor actually reverses');
  assert.ok(st(e, 'M1').speed < -0.2, `hoist motor running down (speed ${st(e, 'M1').speed.toFixed(2)})`);
  travel(e, 7, 3);
  e.step(0.3);
  assert.equal(st(e, 'KM_run').energized, false);
  assert.equal(st(e, 'K3').energized, false);
});

test('cross-interlock: both selectors on cannot energize both contactors', () => {
  const e = load();
  e.setSwitch('SelUp', true);
  e.setSwitch('SelDn', true);
  e.pressButton('S5');
  e.advance(2);
  e.pressButton('S5', false);
  assert.equal(st(e, 'KM_run').energized, true);
  const up = st(e, 'KM_up').energized, dn = st(e, 'KM_dn').energized;
  assert.ok(up !== dn, `NC cross-interlock: not both energized (up=${up}, dn=${dn})`);
  // whichever picked up, the other's path is broken by its NC aux
  assert.equal(up ? st(e, 'KM_dn').energized : st(e, 'KM_up').energized, false);
});

test('auto-travel: hoist motor advances CAM1 up and down automatically', () => {
  const e = load();
  e.pressButton('S4'); e.step(0.2); e.pressButton('S4', false);
  e.advance(8);
  assert.equal(st(e, 'CAM1').position, 4, 'motor drove car from floor 1 to floor 4');
  assert.equal(st(e, 'K4').energized, false, 'floor 4 call cleared on arrival');
  assert.equal(st(e, 'KM_run').energized, false, 'stopped cleanly at floor 4');

  e.pressButton('S2'); e.step(0.2); e.pressButton('S2', false);
  e.advance(7);
  assert.equal(st(e, 'CAM1').position, 2, 'motor automatically reversed and drove car to floor 2');
  assert.equal(st(e, 'K2').energized, false, 'floor 2 call cleared on arrival');
  assert.equal(st(e, 'KM_run').energized, false, 'stopped cleanly at floor 2');
});

test('mixed up and down calls serve one direction then reverse automatically', () => {
  const e = load();
  e.setPosition('CAM1', 5);
  e.step(0.1);
  e.pressButton('S8'); e.step(0.2); e.pressButton('S8', false);
  e.pressButton('S2'); e.step(0.2); e.pressButton('S2', false);
  e.advance(2);
  assert.equal(st(e, 'KM_up').energized, true, 'serves upper call first');
  e.advance(7);
  assert.equal(st(e, 'CAM1').position, 8, 'arrived at floor 8');
  assert.equal(st(e, 'K8').energized, false, 'floor 8 served');
  assert.equal(st(e, 'K2').energized, true, 'floor 2 call still latched');
  e.advance(13);
  assert.equal(st(e, 'CAM1').position, 2, 'automatically reversed and served floor 2');
  assert.equal(st(e, 'K2').energized, false, 'floor 2 served');
  assert.equal(st(e, 'KM_run').energized, false, 'idle at floor 2');
});

test('calls for the car\'s current floor cannot register (car is there)', () => {
  const e = load();
  e.setPosition('CAM1', 7);
  e.step(0.1);
  e.pressButton('S7');
  e.step(0.2);
  assert.equal(st(e, 'K7').energized, false, 'deck B opens the own-floor register path');
  assert.equal(st(e, 'KM_run').energized, false);
});

test('overload kills the run regardless of pending calls', () => {
  const e = load();
  e.pressButton('S5'); e.step(0.2); e.pressButton('S5', false);
  e.advance(0.5);
  e.injectFault('stall', { target: 'M1' });
  e.advance(35);
  assert.equal(st(e, 'KK1').tripped, true, 'overload tripped');
  assert.equal(st(e, 'KM_run').energized, false, 'run contactor dropped (95-96 kills control feed)');
  e.pressButton('S9');
  e.advance(2);
  e.pressButton('S9', false);
  assert.equal(st(e, 'KM_run').energized, false, 'no re-dispatch while tripped');
});
