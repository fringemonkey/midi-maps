#!/usr/bin/env python3
"""Render the human-readable docs from the machine-readable maps, and check they agree.

    python tools/render.py           # validate every devices/*/map.json, write the READMEs + llms.txt
    python tools/render.py --check   # validate, and exit 1 if any generated file is stale

The JSON is the source of truth. The device READMEs, the device index in the top README and
llms.txt are generated from it. Validation is a hand-written check that overlaps
schema/device-map.schema.json: unknown keys and missing required fields are errors, and it is
stricter in places (14-bit lsb must be number + 32, no message listed twice). Standard library only.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEVICES = ROOT / "devices"
ENC_TEXT = {"button": "", "absolute_7bit": "7-bit", "absolute_14bit": "14-bit pair",
            "relative_offset64": "relative, 64 = still", "relative_twos_complement": "relative, two's complement"}
SECTION_ORDER = ["center", "center top", "left strip", "right strip", "left deck", "right deck",
                 "left loop", "right loop", "left pads", "right pads", "FX 1 (left)", "FX 2 (right)"]
INDEX_BEGIN, INDEX_END = "<!-- device-index:begin -->", "<!-- device-index:end -->"
TOP_KEYS = {"$schema", "schema_version", "device", "provenance", "conventions", "channel_layout", "shift_key",
            "behaviors", "controls", "other_messages", "open_questions"}
CONTROL_KEYS = {"id", "section", "label", "shift_label", "midi", "shift", "only_with_shift", "alternates", "led", "notes"}
MSG_KEYS = {"kind", "channel", "number", "encoding", "lsb", "layer", "when", "verified"}
LED_KEYS = {"feedback", "message", "on_velocity", "off_velocity", "verified", "note"}
VERIFIED = {"measured", "observed", "inferred"}
WORDS = {"midi": "MIDI", "leds": "LEDs", "led": "LED", "usb": "USB", "fx": "FX"}


def nice(key):
    words = [WORDS.get(w, w) for w in key.split("_")]
    return " ".join([words[0][0].upper() + words[0][1:]] + words[1:])


# ---------------------------------------------------------------- validate ----
def check_msg(m, where, errs, need_encoding=True):
    if not isinstance(m, dict):
        errs.append(f"{where}: message must be an object"); return
    for k in set(m) - MSG_KEYS: errs.append(f"{where}: unknown key {k!r}")
    if m.get("kind") not in ("note", "cc"): errs.append(f"{where}: kind must be note|cc")
    if not (isinstance(m.get("channel"), int) and 1 <= m["channel"] <= 16): errs.append(f"{where}: channel must be 1-16")
    if not (isinstance(m.get("number"), int) and 0 <= m["number"] <= 127): errs.append(f"{where}: number must be 0-127")
    if need_encoding and m.get("encoding") not in ENC_TEXT: errs.append(f"{where}: bad encoding {m.get('encoding')!r}")
    if m.get("encoding") == "absolute_14bit" and m.get("lsb") != m.get("number", 0) + 32:
        errs.append(f"{where}: 14-bit lsb should be number + 32")
    if "verified" in m and m["verified"] not in VERIFIED: errs.append(f"{where}: bad verified {m['verified']!r}")
    if "layer" in m and m["layer"] not in ("normal", "shift"): errs.append(f"{where}: bad layer")


def validate(doc, name):
    errs, warns = [], []
    for k in set(doc) - TOP_KEYS: errs.append(f"{name}: unknown top-level key {k!r}")
    for k in ("schema_version", "device", "provenance", "conventions", "controls"):
        if k not in doc: errs.append(f"{name}: missing {k}")
    if doc.get("schema_version") != 1: errs.append(f"{name}: schema_version must be 1")
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(doc.get("provenance", {}).get("measured", ""))):
        errs.append(f"{name}: provenance.measured must be YYYY-MM-DD")
    dev, prov = doc.get("device", {}), doc.get("provenance", {})
    for k in set(dev) - {"manufacturer", "model", "aliases", "category", "usb"}: errs.append(f"{name}.device: unknown key {k!r}")
    for k in ("manufacturer", "model"):
        if not dev.get(k): errs.append(f"{name}.device: missing {k}")
    for k in set(prov) - {"measured", "units_measured", "host", "firmware", "method", "captures"}: errs.append(f"{name}.provenance: unknown key {k!r}")
    if not (isinstance(prov.get("units_measured"), int) and prov["units_measured"] >= 1): errs.append(f"{name}.provenance: units_measured must be an integer >= 1")
    if not prov.get("method"): errs.append(f"{name}.provenance: missing method")
    for j, b in enumerate(doc.get("behaviors", [])):
        for k in set(b) - {"topic", "text"}: errs.append(f"{name}.behaviors[{j}]: unknown key {k!r}")
        if not (b.get("topic") and b.get("text")): errs.append(f"{name}.behaviors[{j}]: needs topic and text")
    for m in doc.get("shift_key", []): check_msg(m, f"{name}.shift_key", errs, need_encoding=False)
    seen_ids, seen_msgs = set(), {}
    for i, c in enumerate(doc.get("controls", [])):
        cid = c.get("id", f"#{i}")
        for k in set(c) - CONTROL_KEYS: errs.append(f"{name}:{cid}: unknown key {k!r}")
        for k in ("id", "section", "label"):
            if not c.get(k): errs.append(f"{name}:{cid}: missing {k}")
        if not re.match(r"^[a-z0-9_]+$", cid): errs.append(f"{name}:{cid}: id must be [a-z0-9_]")
        if cid in seen_ids: errs.append(f"{name}:{cid}: duplicate id")
        seen_ids.add(cid)
        if "midi" not in c: errs.append(f"{name}:{cid}: midi is required (null = no MIDI seen)")
        layers = [("midi", c.get("midi"))] + ([("shift", c["shift"])] if isinstance(c.get("shift"), dict) else [])
        if "shift" in c and not isinstance(c["shift"], dict) and c["shift"] != "same":
            errs.append(f"{name}:{cid}: shift must be a message or \"same\"")
        for j, a in enumerate(c.get("alternates", [])): layers.append((f"alternates[{j}]", a))
        for layer, m in layers:
            if m is None: continue
            check_msg(m, f"{name}:{cid}.{layer}", errs)
            key = (m.get("kind"), m.get("channel"), m.get("number"))
            if key in seen_msgs and seen_msgs[key] != f"{cid}.{layer}":
                errs.append(f"{name}: {key} is listed for both {seen_msgs[key]} and {cid}.{layer}")
            seen_msgs.setdefault(key, f"{cid}.{layer}")
        led = c.get("led")
        if led:
            for k in set(led) - LED_KEYS: errs.append(f"{name}:{cid}.led: unknown key {k!r}")
            if led.get("feedback") not in ("own_message", "other_message", "none_found"): errs.append(f"{name}:{cid}.led: bad feedback")
            if led.get("feedback") == "other_message": check_msg(led.get("message"), f"{name}:{cid}.led.message", errs, need_encoding=False)
            if led.get("verified", "observed") not in VERIFIED: errs.append(f"{name}:{cid}.led: bad verified")
    for j, o in enumerate(doc.get("other_messages", [])):
        for k in set(o) - {"message", "meaning", "seen"}: errs.append(f"{name}:other_messages[{j}]: unknown key {k!r}")
        check_msg(o.get("message"), f"{name}:other_messages[{j}]", errs)
    return errs, warns


# ------------------------------------------------------------------ render ----
MARK = {"inferred": " (inferred)", "observed": ""}


def fmt_msg(m):
    if m is None: return "no MIDI seen"
    s = f"ch {m['channel']} {'note' if m['kind'] == 'note' else 'CC'} {m['number']}"
    enc = ENC_TEXT.get(m.get("encoding", ""), "")
    if m.get("encoding") == "absolute_14bit": enc += f", LSB CC {m['lsb']}"
    if enc: s += f" ({enc})"
    return s + MARK.get(m.get("verified", "measured"), "")


def fmt_shift(c):
    s = c.get("shift")
    if s is None: return "" if c.get("midi") is None else "not tested"
    if s == "same": return "same message"
    return fmt_msg(s)


def fmt_led(led):
    if not led: return "not tested"
    vel = f"{led.get('on_velocity', 127)} on / {led.get('off_velocity', 0)} off"
    how = {"observed": "seen on the unit", "inferred": "inferred", "measured": "logged"}.get(led.get("verified", "observed"), "")
    if led["feedback"] == "own_message": return f"own message, {vel} ({how})"
    if led["feedback"] == "other_message": return f"via {fmt_msg({k: v for k, v in led['message'].items() if k != 'verified'})}, {vel} ({how})"
    return "not lit by its own message"


def cell(s): return str(s).replace("|", "\\|").replace("\n", " ")


def render_device(doc, rel):
    d, p = doc["device"], doc["provenance"]
    name = f"{d['manufacturer']} {d['model']}"
    n_in = sum(1 for c in doc["controls"] if c["midi"] is not None and not c.get("only_with_shift"))
    L = [f"# {name} MIDI map (measured on hardware)", "",
         f"The MIDI messages the **{name}** sends, measured on a real unit on {p['measured']}: the CC and note number of "
         f"each control ({n_in} physical inputs, plus SHIFT-only messages), its SHIFT message, LED feedback, high-resolution pairs and jog encoding. "
         f"Every value seen in the raw logs is listed, including a state dump; what is still unknown is under Open questions. "
         "Machine-readable version: [`map.json`](map.json) (schema: [`device-map.schema.json`](../../schema/device-map.schema.json)).", ""]
    if d.get("aliases"): L += [f"Also searched as: {', '.join(d['aliases'])}.", ""]
    if d.get("category"): L += [f"**Device:** {d['category']}.", ""]
    usb = d.get("usb") or {}
    if usb: L += ["**USB:** " + "; ".join(f"{nice(k)}: {v}" for k, v in usb.items()) + ".", ""]
    L += ["> Generated from `map.json` by `tools/render.py`. Edit the JSON, not this file.", ""]

    if doc.get("channel_layout"):
        L += ["## Channel layout", "", "| MIDI channel | Used for |", "|---|---|"]
        L += [f"| {ch} | {cell(v)} |" for ch, v in sorted(doc["channel_layout"].items(), key=lambda kv: int(kv[0]))]
        L += [""]

    if doc.get("behaviors"):
        L += ["## How it behaves", "", "The facts a plain message list leaves out.", ""]
        L += [f"- **{nice(b['topic'])}.** {b['text']}" for b in doc["behaviors"]]
        L += [""]

    controls = doc["controls"]
    sections = sorted({c["section"] for c in controls},
                      key=lambda s: (SECTION_ORDER.index(s) if s in SECTION_ORDER else 99, s))
    L += ["## Controls", "",
          "Values are measured (seen in the raw logs, in that SHIFT state) unless marked *(inferred)*. "
          "\"not tested\" means nobody tried it. LED results were seen on the unit; messages sent to it were not logged. "
          "Channels are 1-16; raw MIDI bytes use channel - 1.", ""]
    for s in sections:
        L += [f"### {s[0].upper() + s[1:]}", "", "| Control | MIDI | With SHIFT | LED | Notes |", "|---|---|---|---|---|"]
        for c in (c for c in controls if c["section"] == s):
            sl = c.get("shift_label")
            label = c["label"] + (f" (SHIFT: {sl})" if sl else "")
            notes = list(c.get("notes", []))
            if c.get("only_with_shift"): notes.insert(0, "Only sent while SHIFT is held.")
            if c.get("alternates"):
                notes.append("Also sends: " + "; ".join(f"{fmt_msg(a)}{' with SHIFT' if a.get('layer') == 'shift' else ''}" for a in c["alternates"]) + ".")
            if (c.get("led") or {}).get("note"): notes.append(c["led"]["note"])
            L.append(f"| {cell(label)} `{c['id']}` | {cell(fmt_msg(c['midi']))} | {cell(fmt_shift(c))} | "
                     f"{cell(fmt_led(c.get('led')) if c['midi'] is not None or c.get('led') else '')} | {cell(' '.join(notes))} |")
        L += [""]

    if doc.get("other_messages"):
        L += ["## Other messages", "", "Seen in the logs but belonging to no single control.", "",
              "| Message | Meaning | Seen |", "|---|---|---|"]
        L += [f"| {cell(fmt_msg(o['message']))} | {cell(o['meaning'])} | {cell(o.get('seen', ''))} |" for o in doc["other_messages"]]
        L += [""]

    if doc.get("open_questions"):
        L += ["## Open questions", "", "Not yet measured. Corrections from other units are welcome.", ""]
        L += [f"- {q}" for q in doc["open_questions"]] + [""]

    L += ["## How this was measured", "", p["method"], "",
          f"- Measured: {p['measured']}, {p['units_measured']} unit(s)",
          f"- Host: {p.get('host', 'not recorded')}",
          f"- Firmware: {p.get('firmware', 'not recorded')}"]
    if p.get("captures"): L += [f"- Raw logs ([`captures/`](captures/)): {p['captures']}"]
    L += ["", "### Conventions", ""]
    L += [f"- **{nice(k)}**: {v}" for k, v in doc["conventions"].items()]
    L += ["", "License: CC0 1.0 (public domain). Use it for anything."]
    return "\n".join(L) + "\n"


def device_rows(docs):
    rows = []
    for rel, doc in docs:
        d, p = doc["device"], doc["provenance"]
        n = sum(1 for c in doc["controls"] if c["midi"] is not None and not c.get("only_with_shift"))
        rows.append(f"| [{d['manufacturer']} {d['model']}]({rel}/README.md) | {n} inputs | {p['measured']} | "
                    f"[`map.json`]({rel}/map.json) |")
    return rows


def render_index(readme, docs):
    block = "\n".join([INDEX_BEGIN, "| Device | Coverage | Measured | Data |", "|---|---|---|---|",
                       *device_rows(docs), INDEX_END])
    if INDEX_BEGIN not in readme:
        raise SystemExit("README.md is missing the device-index markers")
    return re.sub(re.escape(INDEX_BEGIN) + ".*?" + re.escape(INDEX_END), lambda _: block, readme, flags=re.S)


def render_llms(docs):
    L = ["# midi-maps", "",
         "> Measured MIDI maps for hardware controllers: what each control actually sends (channel, note/CC, "
         "SHIFT message, LED feedback, encoding), recorded on real units with the raw logs, and checked against them in "
         "both directions. One JSON file per device, plus a generated Markdown page. CC0.", "",
         "## Devices", ""]
    for rel, doc in docs:
        d = doc["device"]
        L.append(f"- [{d['manufacturer']} {d['model']} MIDI map]({rel}/README.md): human-readable page; "
                 f"data in {rel}/map.json")
    L += ["", "## Format", "", "- [Schema](schema/device-map.schema.json): JSON Schema for every map.json",
          "- Channels are 1-16. `verified`: measured (in the raw logs), observed (seen, not logged), inferred (not seen).",
          "- A missing `shift` means not tested; `\"same\"` means tested and unchanged."]
    return "\n".join(L) + "\n"


def main():
    check = "--check" in sys.argv
    docs, all_errs, stale = [], [], []
    for f in sorted(DEVICES.glob("*/map.json")):
        doc = json.loads(f.read_text(encoding="utf-8"))
        errs, warns = validate(doc, f.parent.name)
        all_errs += errs
        for w in warns: print("warn:", w)
        docs.append((f"devices/{f.parent.name}", doc))
    if all_errs:
        print("\n".join("error: " + e for e in all_errs)); sys.exit(1)

    outputs = {ROOT / rel / "README.md": render_device(doc, rel) for rel, doc in docs}
    top = ROOT / "README.md"
    outputs[top] = render_index(top.read_text(encoding="utf-8"), docs)
    outputs[ROOT / "llms.txt"] = render_llms(docs)
    for path, text in outputs.items():
        old = path.read_text(encoding="utf-8") if path.exists() else None
        if old != text:
            stale.append(path.relative_to(ROOT).as_posix())
            if not check: path.write_text(text, encoding="utf-8", newline="\n")
    if check and stale:
        print("stale (run tools/render.py):", ", ".join(stale)); sys.exit(1)
    print(f"ok: {len(docs)} device(s) valid; " + (f"wrote {', '.join(stale)}" if stale and not check else "docs up to date"))


if __name__ == "__main__":
    main()
