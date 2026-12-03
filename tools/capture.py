#!/usr/bin/env python3
"""Log everything a MIDI device sends, live, to a file. Reconnects if the port disappears (untested on hardware unplug).

    python tools/capture.py <seconds> <out.txt> "<port name or part of it>"
    python tools/capture.py --list

One line per message: "<seconds since start> <mido message>". Clock and active-sensing are
skipped. mido prints channels 0-15; the maps use MIDI channels 1-16 (capture channel + 1).
The port can be given as any part of its name (some systems add suffixes to port names).

Sharing the port (general platform behavior, not tested here): macOS (CoreMIDI) and Linux (ALSA)
usually let several programs read one port, so
this can run beside a DAW. On Windows, classic MIDI ports are usually exclusive: close the
DAW or DJ software first.

Method: start the capture, operate ONE control at a time through its
full range (and again with SHIFT held), note what you touched and when, then segment the log.
Requires: pip install -r tools/requirements.txt
"""
import sys, time
import mido

if len(sys.argv) >= 2 and sys.argv[1] == "--list":
    print("\n".join(mido.get_input_names()) or "(no MIDI input ports)"); sys.exit(0)
if len(sys.argv) < 4:
    print(__doc__); sys.exit(64)
dur, path, want = float(sys.argv[1]), sys.argv[2], sys.argv[3]


def find_port():
    names = mido.get_input_names()
    exact = [n for n in names if n == want]
    part = [n for n in names if want.lower() in n.lower()]
    return (exact or part or [None])[0], names


t0 = time.time()
with open(path, "w", buffering=1) as f:
    f.write("listening\n")
    warned = False
    while time.time() - t0 < dur:
        name, names = find_port()
        if name is None:
            if not warned:
                print(f"no port matching {want!r}; available: {names}", file=sys.stderr); warned = True
            f.write(f"{time.time()-t0:9.3f} port missing\n"); time.sleep(1); continue
        try:
            with mido.open_input(name) as p:
                f.write(f"{time.time()-t0:9.3f} port open: {name}\n")
                while time.time() - t0 < dur:
                    for m in p.iter_pending():
                        if m.type not in ("clock", "active_sensing"):
                            f.write(f"{time.time()-t0:9.3f} {m}\n")
                    time.sleep(0.002)
        except Exception as e:
            f.write(f"{time.time()-t0:9.3f} port gone: {e}\n"); time.sleep(1)
