#!/usr/bin/env python3
"""Check a map against its raw captures, in both directions.

    python tools/verify_captures.py            # all devices
    python tools/verify_captures.py --control  # also prove each check can fail

1. Forward, SHIFT-aware: every value marked verified=measured must appear in the captures
   in the stated SHIFT state. midi = seen with SHIFT up (or held, for only_with_shift);
   shift = seen with SHIFT held; shift "same" = the midi message seen with SHIFT held.
   SHIFT state is tracked from the map's shift_key messages (press = velocity > 0).
2. Reverse: every message seen in the captures must be in the map (a control's midi, shift
   or alternates, or other_messages). This catches values the map is missing.

What it can't prove: which physical control sent a message (the logs record messages, not
hands). LED values are excluded: they are sent TO the device and never appear in a capture.
Exit 1 on any failure. Standard library only.
"""
import copy, gzip, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINE = re.compile(r"(note_on|note_off|control_change) channel=(\d+) (?:note|control)=(\d+) (?:velocity|value)=(\d+)")


def read_captures(capdir, shift_keys):
    up, held = set(), set()
    for f in sorted(capdir.glob("*.txt*")):
        opener = gzip.open if f.suffix == ".gz" else open
        state = {k: False for k in shift_keys}
        with opener(f, "rt", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                m = LINE.search(line)
                if not m: continue
                key = ("cc" if m[1] == "control_change" else "note", int(m[2]) + 1, int(m[3]))
                if key in state:
                    state[key] = m[1] == "note_on" and int(m[4]) > 0
                (held if any(state.values()) else up).add(key)
    return up, held


def mkey(m): return (m["kind"], m["channel"], m["number"])


def check(doc, up, held):
    errs, mapped = [], set()
    def need(m, where, pool, state):
        if m.get("verified", "measured") != "measured": return
        if mkey(m) not in pool:
            errs.append(f"{where}: ch {m['channel']} {m['kind']} {m['number']} never seen with SHIFT {state}")
    for c in doc["controls"]:
        m = c.get("midi")
        if m:
            mapped.add(mkey(m))
            pool, state = (held, "held") if c.get("only_with_shift") else (up, "up")
            need(m, f"{c['id']}.midi", pool, state)
            if m.get("encoding") == "absolute_14bit":  # the LSB must be seen too, not just mapped
                lsb = {"kind": "cc", "channel": m["channel"], "number": m["lsb"], "verified": m.get("verified", "measured")}
                mapped.add(mkey(lsb))
                need(lsb, f"{c['id']}.midi.lsb", up | held, "up or held")
        s = c.get("shift")
        if s == "same" and m:
            need(m, f"{c['id']}.shift(same)", held, "held")
        elif isinstance(s, dict):
            mapped.add(mkey(s))
            need(s, f"{c['id']}.shift", held, "held")
        for a in c.get("alternates", []):
            mapped.add(mkey(a))
            need(a, f"{c['id']}.alternate", held if a.get("layer") == "shift" else up, "held" if a.get("layer") == "shift" else "up")
    for o in doc.get("other_messages", []):
        m = o["message"]
        mapped.add(mkey(m))
        if m.get("encoding") == "absolute_14bit": mapped.add(("cc", m["channel"], m["lsb"]))
        if m.get("verified", "measured") == "measured" and mkey(m) not in (up | held):
            errs.append(f"other_messages: ch {m['channel']} {m['kind']} {m['number']} never seen")
    unmapped = sorted((up | held) - mapped)
    errs += [f"in captures but not in the map: ch {k[1]} {k[0]} {k[2]}" for k in unmapped]
    return errs


def main():
    control = "--control" in sys.argv
    bad = False
    for devdir in sorted(p for p in (ROOT / "devices").iterdir() if (p / "map.json").exists()):
        doc = json.loads((devdir / "map.json").read_text(encoding="utf-8"))
        shift_keys = {mkey(m) for m in doc.get("shift_key", [])}
        up, held = read_captures(devdir / "captures", shift_keys)
        if not (up | held):
            print(f"{devdir.name}: no captures found"); bad = True; continue
        errs = check(doc, up, held)
        print(f"{devdir.name}: {len(up | held)} distinct messages in the captures; {len(errs)} problem(s)")
        for e in errs: print("  FAIL", e)
        bad |= bool(errs)
        if control:
            fwd = copy.deepcopy(doc)  # a value nobody sent must be caught
            fwd["controls"].append({"id": "fake", "midi": {"kind": "cc", "channel": 16, "number": 127, "verified": "measured"}})
            f_ok = any("fake.midi" in e for e in check(fwd, up, held))
            rev = copy.deepcopy(doc)  # a seen message dropped from the map must be caught
            victim = next(c for c in rev["controls"] if c.get("midi") and c["midi"]["kind"] == "note")
            vk = mkey(victim["midi"]); victim["midi"] = None
            r_ok = any(f"ch {vk[1]} note {vk[2]}" in e and "not in the map" in e for e in check(rev, up, held))
            sh = copy.deepcopy(doc)  # a SHIFT value moved to the wrong layer must be caught
            tgt = next(c for c in sh["controls"] if isinstance(c.get("shift"), dict) and c["shift"].get("verified") == "measured"
                       and mkey(c["shift"]) not in up)
            tgt["midi"], tgt["shift"] = tgt["shift"], tgt["midi"]
            s_ok = any(e.startswith(tgt["id"]) for e in check(sh, up, held))
            ls = copy.deepcopy(doc)  # a 14-bit control whose LSB was never sent must be caught
            l14 = next((c for c in ls["controls"] if (c.get("midi") or {}).get("encoding") == "absolute_14bit"), None)
            l_ok = True
            if l14:
                unseen = next(n for n in range(127, -1, -1) if ("cc", l14["midi"]["channel"], n) not in (up | held))
                l14["midi"]["lsb"] = unseen
                l_ok = any(e.startswith(f"{l14['id']}.midi.lsb") for e in check(ls, up, held))
            for name, ok in (("forward (fake value)", f_ok), (f"reverse (dropped {victim['id']})", r_ok), (f"SHIFT layer (swapped {tgt['id']})", s_ok),
                             (f"14-bit LSB (never-sent LSB on {l14['id'] if l14 else '-'})", l_ok)):
                print(f"  control {name}: {'caught' if ok else 'NOT CAUGHT - check is broken'}")
                bad |= not ok
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
