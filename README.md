# midi-maps

**Measured MIDI maps for hardware controllers.** What each control actually sends: MIDI channel,
note or CC number, its SHIFT message, LED feedback and value encoding. Recorded on real units,
with the raw logs of everything the device sent kept as evidence.

We couldn't find a complete, verified map for our controller when we needed one. (Mixxx, for
example, ships no DDJ-SR mapping: as of 2026-12-02 its `res/controllers` folder has the DDJ-200,
400, FLX4, SB, SB2, SB3 and SX, but no SR.) The behavior that matters when you write your own mapping
is also often missing from what exists: whether a DECK button changes the MIDI channel (on the
DDJ-SR it doesn't), whether the pads send velocity (they don't), or how fine "14-bit" really is
(about 10 bits).

## Devices

<!-- device-index:begin -->
| Device | Coverage | Measured | Data |
|---|---|---|---|
| [Pioneer DJ DDJ-SR](devices/pioneer-ddj-sr/README.md) | 106 inputs | 2026-12-02 | [`map.json`](devices/pioneer-ddj-sr/map.json) |
<!-- device-index:end -->

## Two views of the same data

- **For people:** each device has a `README.md` page with tables per panel section.
- **For programs and LLMs:** each device has a `map.json` that follows
  [`schema/device-map.schema.json`](schema/device-map.schema.json). [`llms.txt`](llms.txt) indexes the repo.

The JSON is the source of truth. The pages are generated from it by `tools/render.py`.

## How we know it's right

Every value says how it is known: `measured` (in the raw logs), `observed` (seen on the unit,
not logged, e.g. LED tests) or `inferred` (not seen). SHIFT behavior nobody tried is shown as
"not tested"; a SHIFT value taken from the matching control on the other side is marked
*(inferred)*. CI runs two checks on every push:

- `tools/render.py --check`: the pages match the maps.
- `tools/verify_captures.py --control`: every measured message (kind, channel and number,
  including each 14-bit pair's LSB) appears in the raw logs in its SHIFT state, and every
  message in the logs appears in the map. It is also run against three deliberately broken
  maps, to prove it can fail. It checks message numbers, not values: value claims such as the
  LSB step or the jog range were measured separately.

The logs record messages, not hands: which physical control sent a message rests on how the
capture was done (one control at a time).

## How the maps are measured

1. Run [`tools/capture.py`](tools/capture.py) against the device's MIDI port. It logs every message with a timestamp.
   (The DDJ-SR logs came from an earlier version of it, with 0.1 s timestamps and no port name in the log.)
2. Operate one control at a time through its full range, then again with SHIFT held.
3. Send messages back to find which ones light each LED (by eye; these aren't logged).
4. Write the result into `map.json` and keep the raw logs in the device's `captures/` folder.

Channels are written 1-16 (MIDI convention). Raw bytes and mido use 0-15.

## Adding or correcting a device

Measured on a different unit or firmware and got a different result? Open an issue or PR with
your capture log. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[CC0 1.0](LICENSE): public domain, including the tools. Use it for anything, no attribution needed.
