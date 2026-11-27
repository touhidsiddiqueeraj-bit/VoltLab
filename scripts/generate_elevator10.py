#!/usr/bin/env python3
"""Generate circuits/elevator-10floor.json and circuits/elevator-cop.json.

5-deck floor cam (CAM1, bound to hoist motor M1):
  Deck A (COM -> F1..10): routes 'call stop check' to the current floor
  Deck B (G1..10 -> GH1..10): complement deck for floors != pos (call registration + seal-in)
  Deck C (H1..10 -> HH1..10): complement deck for floors != pos (KP dispatch chain)
  Deck D (ICOM -> IF1..10): isolated indicator deck for floor display FD1
  Deck E (P1..10 -> UP / DN): direction demand (P{n}->UP for n>pos, P{n}->DN for n<pos)

Per floor n:
  register   F4.T -> CAM1.GH(n)-G(n) -> [S(n) // K(n).13-14] -> K(n).A1
  dispatch   K(n).14 -> K(n).43-44 -> CAM1.H(n)-HH(n) -> KP.A1
  stop/run   F4.T -> KP.43-44 -> CAM1.COM -> CAM1.F(n) -> K(n).21-22 -> R1 -> KP.13-14 -> KT_dwell
  direction  KM_run.13-14 -> K(n).L1-T1 -> CAM1.P(n) -> {CAM1.UP | CAM1.DN} (+ SelUp/SelDn manual overrides)
  interlock  CAM1.UP -> KM_dn.21-22 -> KM_up.A1;  CAM1.DN -> KM_up.21-22 -> KM_dn.A1
  power      X1 -> Q1 -> F1 -> KM_run -> {KM_up | KM_dn (L2/L3 swapped)} -> KK1 -> M1
"""
import json


def build_elevator(with_cop=False):
    comps = [
        {"id": "X1", "type": "supply3", "label": "X1", "x": 40, "y": 40},
        {"id": "Q1", "type": "breaker3", "label": "Q1", "x": 180, "y": 160, "state": {"closed": True}},
        {"id": "F1", "type": "fuse3", "label": "F1", "x": 320, "y": 320},
        {"id": "KM_run", "type": "contactor", "label": "KM_run", "x": 460, "y": 460},
        {"id": "KM_up", "type": "contactor", "label": "KM_up", "x": 860, "y": 460},
        {"id": "KM_dn", "type": "contactor", "label": "KM_dn", "x": 860, "y": 740},
        {"id": "KK1", "type": "overload", "label": "KK1", "x": 1140, "y": 580, "params": {"flc": 15, "trip_class": 10}},
        {"id": "M1", "type": "motor3", "label": "M1 Hoist", "x": 1410, "y": 600, "params": {"flc": 15, "load": 0.9}},
        {"id": "F4", "type": "fuse1", "label": "F4", "x": 1220, "y": 290},
        {"id": "CAM1", "type": "cam10", "label": "CAM1 Car pos", "x": 1680, "y": 440,
         "params": {"motor": "M1", "floor_time": 1.4}, "state": {"position": 1}},
        {"id": "SelUp", "type": "selector2", "label": "SelUp (man)", "x": 1160, "y": 820, "state": {"pos": "0"}},
        {"id": "SelDn", "type": "selector2", "label": "SelDn (man)", "x": 1260, "y": 820, "state": {"pos": "0"}},
        {"id": "KP", "type": "contactor", "label": "KP Dispatch", "x": 1260, "y": 970},
        {"id": "KT_dwell", "type": "timer_on", "label": "KT_dwell", "x": 1260, "y": 1220, "params": {"delay": 1.5}},
        {"id": "R1", "type": "junction", "label": "R (run)", "x": 1180, "y": 1010},
        {"id": "N1", "type": "junction", "label": "N", "x": 80, "y": 1240},
    ]

    wires = [
        # Power path: X1 -> Q1 -> F1 -> KM_run -> {KM_up | KM_dn} -> KK1 -> M1
        {"from": "X1.L1", "to": "Q1.L1"},
        {"from": "X1.L2", "to": "Q1.L2"},
        {"from": "X1.L3", "to": "Q1.L3"},
        {"from": "Q1.T1", "to": "F1.L1"},
        {"from": "Q1.T2", "to": "F1.L2"},
        {"from": "Q1.T3", "to": "F1.L3"},
        {"from": "F1.T1", "to": "KM_run.L1"},
        {"from": "F1.T2", "to": "KM_run.L2"},
        {"from": "F1.T3", "to": "KM_run.L3"},
        # KM_run -> KM_up
        {"from": "KM_run.T1", "to": "KM_up.L1", "waypoints": [[480, 585], [660, 585], [660, 440], [880, 440]]},
        {"from": "KM_run.T2", "to": "KM_up.L2", "waypoints": [[510, 595], [670, 595], [670, 448], [910, 448]]},
        {"from": "KM_run.T3", "to": "KM_up.L3", "waypoints": [[540, 605], [680, 605], [680, 456], [940, 456]]},
        # KM_run -> KM_dn
        {"from": "KM_run.T1", "to": "KM_dn.L1", "waypoints": [[480, 625], [650, 625], [650, 720], [880, 720]]},
        {"from": "KM_run.T2", "to": "KM_dn.L2", "waypoints": [[510, 635], [640, 635], [640, 728], [910, 728]]},
        {"from": "KM_run.T3", "to": "KM_dn.L3", "waypoints": [[540, 645], [630, 645], [630, 736], [940, 736]]},
        # KM_up -> KK1 (straight through)
        {"from": "KM_up.T1", "to": "KK1.L1", "waypoints": [[880, 575], [1075, 575], [1075, 560], [1160, 560]]},
        {"from": "KM_up.T2", "to": "KK1.L2", "waypoints": [[910, 585], [1085, 585], [1085, 568], [1190, 568]]},
        {"from": "KM_up.T3", "to": "KK1.L3", "waypoints": [[940, 595], [1095, 595], [1095, 576], [1220, 576]]},
        # KM_dn -> KK1 (L2/L3 swapped for reversal)
        {"from": "KM_dn.T1", "to": "KK1.L1", "waypoints": [[880, 865], [1075, 865], [1075, 560]]},
        {"from": "KM_dn.T2", "to": "KK1.L3", "waypoints": [[910, 875], [1095, 875], [1095, 576]]},
        {"from": "KM_dn.T3", "to": "KK1.L2", "waypoints": [[940, 885], [1085, 885], [1085, 568]]},
        # KK1 -> M1
        {"from": "KK1.T1", "to": "M1.U", "waypoints": [[1160, 725], [1370, 725], [1370, 580], [1430, 580]]},
        {"from": "KK1.T2", "to": "M1.V", "waypoints": [[1190, 735], [1380, 735], [1380, 588], [1460, 588]]},
        {"from": "KK1.T3", "to": "M1.W", "waypoints": [[1220, 745], [1390, 745], [1390, 596], [1490, 596]]},
    ]

    # Control feed (with SE1 e-stop in COP variant)
    wires.append({"from": "F1.T1", "to": "KK1.95", "waypoints": [[340, 430], [1115, 430], [1115, 600], [1265, 600]]})
    if with_cop:
        comps.append({"id": "SE1", "type": "estop", "label": "SE1 E-STOP", "x": 1360, "y": 270})
        wires += [
            {"from": "KK1.96", "to": "SE1.11", "waypoints": [[1345, 600], [1345, 250], [1380, 250]]},
            {"from": "SE1.12", "to": "F4.L", "waypoints": [[1380, 410], [1295, 410], [1295, 275], [1240, 275]]},
        ]
    else:
        wires.append({"from": "KK1.96", "to": "F4.L", "waypoints": [[1335, 600], [1335, 275], [1240, 275]]})

    # Direction feed: KM_run.13-14 gates both auto demand (CAM1.UP/DN) and manual overrides (SelUp/SelDn)
    wires += [
        {"from": "F4.T", "to": "KM_run.13", "waypoints": [[1240, 395], [700, 395], [700, 480], [570, 480]]},
        {"from": "KM_run.14", "to": "SelUp.13", "waypoints": [[700, 510], [700, 920], [1145, 920], [1145, 810], [1190, 810]]},
        {"from": "KM_run.14", "to": "SelDn.13", "waypoints": [[1145, 810], [1290, 810]]},
        # Manual overrides + CAM1 auto-demand -> cross-interlocked coils
        {"from": "SelUp.14", "to": "KM_dn.21", "waypoints": [[1190, 935], [1050, 935], [1050, 790], [970, 790]]},
        {"from": "CAM1.UP", "to": "KM_dn.21", "waypoints": [[1995, 410], [1565, 410], [1565, 935], [1050, 935]]},
        {"from": "KM_dn.22", "to": "KM_up.A1", "waypoints": [[1035, 790], [1035, 570], [995, 570]]},
        {"from": "SelDn.14", "to": "KM_up.21", "waypoints": [[1290, 935], [1120, 935], [1120, 510], [970, 510]]},
        {"from": "CAM1.DN", "to": "KM_up.21", "waypoints": [[2030, 420], [1575, 420], [1575, 945], [1120, 945], [1120, 510]]},
        {"from": "KM_up.22", "to": "KM_dn.A1", "waypoints": [[1045, 510], [1045, 850], [995, 850]]},
    ]

    # Dispatch chain, dwell timer, and neutral return trunk
    wires += [
        {"from": "KP.A2", "to": "N1.T", "waypoints": [[1395, 1185], [120, 1185], [120, 1250]]},
        {"from": "R1.T", "to": "KP.13", "waypoints": [[1230, 1020], [1230, 990], [1370, 990]]},
        {"from": "KP.14", "to": "KT_dwell.A1", "waypoints": [[1440, 990], [1440, 1205], [1290, 1205]]},
        {"from": "KT_dwell.A2", "to": "N1.T", "waypoints": [[1290, 1280], [1220, 1280], [1220, 1185]]},
        {"from": "R1.T", "to": "KT_dwell.15", "waypoints": [[1190, 1310]]},
        {"from": "KT_dwell.16", "to": "KM_run.A1", "waypoints": [[1290, 1375], [645, 1375], [645, 570], [595, 570]]},
        {"from": "F4.T", "to": "KP.43", "waypoints": [[1240, 395], [1545, 395], [1545, 1050], [1370, 1050]]},
        {"from": "KP.44", "to": "CAM1.COM", "waypoints": [[1460, 1050], [1595, 1050], [1595, 455], [1700, 455]]},
        {"from": "KM_run.A2", "to": "N1.T", "waypoints": [[595, 680], [120, 680], [120, 1250]]},
        {"from": "KM_up.A2", "to": "N1.T", "waypoints": [[995, 690], [120, 690], [120, 1250]]},
        {"from": "KM_dn.A2", "to": "N1.T", "waypoints": [[995, 965], [120, 965], [120, 1250]]},
        {"from": "X1.N", "to": "N1.T", "waypoints": [[150, 100], [150, 1250]]},
    ]

    # Per-floor branches (1..10)
    for n in range(1, 11):
        row = n - 1
        y0 = 1100 + row * 230
        comps += [
            {"id": f"S{n}", "type": "pushbutton_no", "label": f"S{n} Floor {n}", "x": 740, "y": y0},
            {"id": f"K{n}", "type": "contactor", "label": f"K{n}", "x": 420, "y": y0},
            {"id": f"H{n}", "type": "lamp", "label": f"H{n}", "x": 940, "y": y0, "params": {"color": "#ffb454"}},
        ]
        cam_y = 440 + 70 + row * 33
        wires += [
            # Stop check: CAM1.F(n) -> K(n).21 -> K(n).22 -> R1.T
            {"from": f"CAM1.F{n}", "to": f"K{n}.21",
             "waypoints": [[1620, cam_y], [1620, y0 + 50]]},
            {"from": f"K{n}.22", "to": "R1.T",
             "waypoints": [[610, y0 + 50], [610, 1020]]},
            # Call registration + seal-in via Deck B (G-GH)
            {"from": "F4.T", "to": f"CAM1.GH{n}",
             "waypoints": [[1605, 395], [1605, cam_y]]},
            {"from": f"CAM1.G{n}", "to": f"S{n}.13",
             "waypoints": [[1775, cam_y], [1050, cam_y], [1050, y0 - 15], [770, y0 - 15]]},
            {"from": f"CAM1.G{n}", "to": f"K{n}.13",
             "waypoints": [[1050, y0 - 15], [530, y0 - 15]]},
            {"from": f"S{n}.14", "to": f"K{n}.14",
             "waypoints": [[770, y0 + 95], [580, y0 + 95], [580, y0 + 20]]},
            {"from": f"K{n}.14", "to": f"K{n}.A1",
             "waypoints": [[580, y0 + 20], [580, y0 + 110], [555, y0 + 110]]},
            # Any-call dispatch via Deck C (H-HH -> KP.A1)
            {"from": f"K{n}.14", "to": f"K{n}.43",
             "waypoints": [[580, y0 + 80]]},
            {"from": f"K{n}.44", "to": f"CAM1.H{n}",
             "waypoints": [[1065, y0 + 80], [1065, cam_y]]},
            {"from": f"CAM1.HH{n}", "to": "KP.A1",
             "waypoints": [[1890, cam_y], [1890, 1080]]},
            # Direction demand via Deck E (KM_run.14 -> K(n).L1-T1 -> CAM1.P(n))
            {"from": "KM_run.14", "to": f"K{n}.L1",
             "waypoints": [[380, 510], [380, y0 - 20], [440, y0 - 20]]},
            {"from": f"K{n}.T1", "to": f"CAM1.P{n}",
             "waypoints": [[440, y0 + 130], [1090, y0 + 130], [1090, 895], [2075, 895], [2075, cam_y]]},
            # Lamp + Neutral returns
            {"from": f"K{n}.A1", "to": f"H{n}.1",
             "waypoints": [[555, y0 + 110], [700, y0 + 110], [700, y0], [965, y0]]},
            {"from": f"K{n}.A2", "to": "N1.T",
             "waypoints": [[555, y0 + 205], [120, y0 + 205]]},
            {"from": f"H{n}.2", "to": "N1.T",
             "waypoints": [[965, y0 + 205], [120, y0 + 205]]},
        ]

    if with_cop:
        comps += [
            {"id": "CS1", "type": "floorselector", "label": "CS1 Car calls", "x": 2160, "y": 620,
             "params": {"floors": 10, "cam": "CAM1"}},
            {"id": "FD1", "type": "floordisplay", "label": "FD1 Indicator", "x": 2160, "y": 270},
        ]
        wires += [
            {"from": "F4.T", "to": "CS1.COM", "waypoints": [[2180, 395], [2180, 650]]},
            {"from": "F4.T", "to": "CAM1.ICOM", "waypoints": [[1945, 395]]},
            {"from": "FD1.N", "to": "N1.T", "waypoints": [[2295, 240], [2380, 240], [2380, 3420], [120, 3420]]},
            {"from": "F4.T", "to": "KM_up.43", "waypoints": [[970, 395], [970, 540]]},
            {"from": "KM_up.44", "to": "FD1.U", "waypoints": [[1020, 230], [2175, 230]]},
            {"from": "F4.T", "to": "KM_dn.43", "waypoints": [[970, 395], [1055, 395], [1055, 820], [970, 820]]},
            {"from": "KM_dn.44", "to": "FD1.D", "waypoints": [[1065, 820], [1065, 245], [2195, 245]]},
        ]
        for n in range(1, 11):
            row = n - 1
            y0 = 1100 + row * 230
            cam_y = 440 + 70 + row * 33
            cs_y = 620 + 70 + row * 26
            fd_x = 2160 + 55 + row * 8
            wires += [
                {"from": f"CS1.{n}", "to": f"S{n}.14",
                 "waypoints": [[2285 + row * 7, cs_y], [2285 + row * 7, 1020 + row * 8], [2110 - row * 5, 1020 + row * 8], [2110 - row * 5, y0 + 95], [770, y0 + 95]]},
                {"from": f"CAM1.IF{n}", "to": f"FD1.{n}",
                 "waypoints": [[1965 + row * 8, cam_y], [1965 + row * 8, 430 - row * 3], [fd_x, 430 - row * 3], [fd_x, 408]]},
            ]

    demo = [
        {"caption": "VoltLab — 10-story relay elevator (car at floor 1)"},
        {"wait": 2.0},
        {"caption": "Passenger calls floor 5 — hoist drives UP automatically"},
        {"press": "S5"}, {"wait": 1.0}, {"release": "S5"},
        {"wait": 7.5},
        {"caption": "Arrived at floor 5 — call auto-resets"},
        {"wait": 2.0},
        {"caption": "Call floor 2 from floor 5 — hoist reverses DOWN automatically"},
        {"press": "S2"}, {"wait": 1.0}, {"release": "S2"},
        {"wait": 6.5},
        {"caption": "Floor 2 served — end of demo"},
        {"wait": 2.0},
    ]

    if with_cop:
        name = "elevator-cop"
        desc = ("10-story relay elevator with Car Operating Panel (CS1), 7-segment Floor Indicator (FD1), "
                "E-Stop (SE1), and automatic up/down dispatch. Press floor calls on the Car panel or hall buttons: "
                "the hoist motor drives CAM1 floor-by-floor automatically, reverses direction for down calls, "
                "clears each served call on arrival, and re-dispatches remaining calls after dwell.")
    else:
        name = "elevator-10floor"
        desc = ("Full 10-story relay elevator in pure relay logic: 5-deck floor cam (CAM1) coupled to hoist motor M1 "
                "models car position, per-floor isolation (G/GH, H/HH), and up/down direction demand (Deck E: P->UP/DN). "
                "Calls latch in K1..K10 (H1..H10), dwell 1.5s, drive M1 up or down automatically, clear on arrival, "
                "and re-dispatch remaining calls. Cross-interlocked KM_up/KM_dn + KK1 overload protection.")

    return {"name": name, "description": desc, "components": comps, "wires": wires, "demo": demo}


for with_cop, path in [(False, "circuits/elevator-10floor.json"), (True, "circuits/elevator-cop.json")]:
    data = build_elevator(with_cop=with_cop)
    with open(path, "w") as f:
        json.dump(data, f, indent=1)
    print(f"{path}: {len(data['components'])} components, {len(data['wires'])} wires")
