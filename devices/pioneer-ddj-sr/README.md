# Pioneer DJ DDJ-SR MIDI map (measured on hardware)

The MIDI messages the **Pioneer DJ DDJ-SR** sends, measured on a real unit on 2026-12-02: the CC and note number of each control (106 physical inputs, plus SHIFT-only messages), its SHIFT message, LED feedback, high-resolution pairs and jog encoding. Every value seen in the raw logs is listed, including a state dump; what is still unknown is under Open questions. Machine-readable version: [`map.json`](map.json) (schema: [`device-map.schema.json`](../../schema/device-map.schema.json)).

Also searched as: Pioneer DDJ-SR, DDJ SR, DDJSR.

**Device:** DJ controller: 2-channel mixer, 4-deck control, built-in sound card.

**USB:** MIDI class: class-compliant (observed: worked on macOS with no driver installed; not something the logs record); Port name: PIONEER DDJ-SR (the name the listener opened; the logs don't record it).

> Generated from `map.json` by `tools/render.py`. Edit the JSON, not this file.

## Channel layout

| MIDI channel | Used for |
|---|---|
| 1 | left deck (deck 1) and left-strip EQ/trim/fader |
| 2 | right deck (deck 2) and right-strip EQ/trim/fader |
| 3 | DECK 3 button; also deck 3 strip values in the state dump |
| 4 | DECK 4 button; also deck 4 strip values in the state dump |
| 5 | FX unit 1 (left) |
| 6 | FX unit 2 (right) |
| 7 | mixer center: crossfader, filters, browser, LOAD, sampler volume, FX assign |
| 8 | left performance pads |
| 9 | right performance pads |

## How it behaves

The facts a plain message list leaves out.

- **Deck layers.** Pressing DECK 3 or DECK 4 does NOT move a strip to another MIDI channel. The left strip always sends on ch 1 and the right on ch 2; DECK 1-4 only send their own notes (ch 1-4, note 114). Software that wants 4-deck control must remember which deck each side is on (Serato does this in software).
- **Pad modes.** The pad-mode buttons (HOT CUE, ROLL, SLICER, SAMPLER) send their own notes. In testing, HOT CUE then pad 1 and ROLL then pad 1 sent the same message (ch 8 note 0): the meaning of each mode belongs to the software, giving 8 pads x 4 modes per side.
- **Pads.** Left pads send on ch 8, right pads on ch 9, from one of two note groups: 0-7 (SHIFT 8-15) or 48-55 (SHIFT 56-63). The 48-55 group was seen only on left pads 1-4 (notes 48-51, SHIFT 56-59); the rest of that group, on both sides, is inferred. The group appears to follow the controller's internal pad state. Decode either: pad = note % 8 + 1, shifted = note % 16 >= 8. Pads 1-4 are the top row, 5-8 the bottom row.
- **Pad velocity.** Pad velocity is ALWAYS 127: all 163 pad presses in the logs are velocity 127, and none carries aftertouch, pressure or position. The test included rolls, quick taps, corners, sliding onto the next pad, SHIFT held and the VELOCITY button in several states (as noted during the session; the logs don't mark which press was which). Usable signals: press, release (hold time) and several pads at once.
- **Pad LEDs.** Pad N lights via the pad channel (ch 8 left, ch 9 right), note 48 + (N - 1), velocity 127 on / 0 off, in every pad mode. Group 0-7 lights nothing, so there is one LED set independent of mode and the software owns the pad lights.
- **Shift.** SHIFT changes most buttons' MIDI in hardware, with no single offset (pads +8, SAMPLER 34 -> 111, PLAY 11 -> 71), so every shifted message is listed per control. Either SHIFT shifts both sides. BROWSE changes CC under SHIFT (64 -> 100) and the channel faders keep CC 19 but add CH FADER START notes. Most knobs were reported to keep their message under SHIFT, but the logs only show that for the channel faders and right LOW, so the rest are listed as not tested. SHIFT itself sends press and release, so software can give any control a SHIFT layer.
- **Button LEDs.** Most lit buttons light when you send their own message back: velocity 127 = on, 0 = off. The pad-mode buttons, JOG MODE, DECK, AUTO/TAP and PAD PLUS did not light from their own message. LED results were observed on the unit; the messages sent to it were not logged.
- **High resolution.** Knobs and faders send an MSB on CC N and an LSB on CC N + 32. The LSB only takes the values 0, 16, 32 ... 112 (127 at full scale), so the effective resolution is about 10 bits: 8x finer than 7-bit, far coarser than true 14-bit.
- **Jogs.** Each jog has three sources: the edge (CC 33), the top plate (CC 34, sent while it is touched), both relative around 64, and a touch sensor on the top plate (note 54). Under SHIFT the edge sends CC 38, the top plate CC 31 and the touch sensor note 103. One message can carry several steps (value - 64).
- **No MIDI.** MASTER LEVEL and HEADPHONES MIX send no MIDI: they are analog controls for the built-in sound card. KEY LOCK sent nothing on the measured unit either, but that is unconfirmed (see the KEY LOCK controls).
- **Worn units.** On a used unit some pots jitter or drift a few steps at rest (seen on the right channel fader and the FX 2 knobs). Give absolute controls a small dead zone and avoid binding an LSB alone.
- **State dump.** Three times in one capture (about 49 s apart) the controller sent 90 messages at once: the current value of every knob and fader for all four decks (ch 1-4), the FX knobs, all four filters (ch 7 CC 23-26), the crossfader and sampler volume, plus state notes 58/59/60/65 on ch 1-4. What triggered it was not recorded (DJ software usually requests a dump when it connects). It shows the controller keeps separate strip values for decks 3 and 4, even though moving a control after pressing DECK 3 or 4 still sends on ch 1/2. The dump-only messages are listed under other_messages.

## Controls

Values are measured (seen in the raw logs, in that SHIFT state) unless marked *(inferred)*. "not tested" means nobody tried it. LED results were seen on the unit; messages sent to it were not logged. Channels are 1-16; raw MIDI bytes use channel - 1.

### Center

| Control | MIDI | With SHIFT | LED | Notes |
|---|---|---|---|---|
| SAMPLER VOLUME `sampler_volume` | ch 7 CC 3 (14-bit pair, LSB CC 35) | not tested | not tested | 14-bit, on the mixer channel. |
| MASTER LEVEL `master_level` | no MIDI seen |  |  | Analog: drives the built-in sound card's master output. Sends no MIDI. |
| HEADPHONES MIX `headphones_mix` | no MIDI seen |  |  | Analog. Sends no MIDI. |
| CROSSFADER `crossfader` | ch 7 CC 31 (14-bit pair, LSB CC 63) | not tested | not tested | Has a center detent. At rest the crossfader read about 63 (MSB) in all three state dumps; the logs do not isolate the detent's exact value, so leave a dead zone around the middle. |

### Center top

| Control | MIDI | With SHIFT | LED | Notes |
|---|---|---|---|---|
| LOAD (left) `load_left` | ch 7 note 70 | ch 7 note 88 | own message, 127 on / 0 off (seen on the unit) | Its LED is lit red at idle by default. |
| BROWSE (turn) `browse_turn` | ch 7 CC 64 (relative, two's complement) | ch 7 CC 100 (relative, two's complement) | not tested | Relative, two's complement: 1 = one click clockwise, 127 = one click counter-clockwise. SHIFT changes the CC to 100. |
| BROWSE (press) `browse_press` | ch 7 note 65 | not tested | not tested |  |
| LOAD (right) `load_right` | ch 7 note 71 | ch 7 note 89 | own message, 127 on / 0 off (seen on the unit) | Its LED is lit red at idle by default. |
| BACK `back` | ch 7 note 101 | ch 7 note 102 | not tested |  |
| LOAD PREPARE `load_prepare` | ch 7 note 103 | ch 7 note 104 | not tested |  |

### Left strip

| Control | MIDI | With SHIFT | LED | Notes |
|---|---|---|---|---|
| CHANNEL FADER 1 `ch1_fader` | ch 1 CC 19 (14-bit pair, LSB CC 51) | same message | not tested | Under SHIFT it still sends CC 19 and ALSO sends CH FADER START notes: note 102 when it leaves the bottom, note 82 when it returns (see l_fader_start / l_fader_stop). |
| FX1 ASSIGN `fx_assign_1` | ch 7 note 76 | ch 7 note 112 | own message, 127 on / 0 off (seen on the unit) |  |
| FX2 ASSIGN `fx_assign_2` | ch 7 note 80 | ch 7 note 84 | own message, 127 on / 0 off (seen on the unit) |  |
| TRIM `l_trim` | ch 1 CC 4 (14-bit pair, LSB CC 36) | not tested | not tested |  |
| HI `l_hi` | ch 1 CC 7 (14-bit pair, LSB CC 39) | not tested | not tested |  |
| MID `l_mid` | ch 1 CC 11 (14-bit pair, LSB CC 43) | not tested | not tested |  |
| LOW `l_low` | ch 1 CC 15 (14-bit pair, LSB CC 47) | not tested | not tested |  |
| FILTER (LPF <-> HPF) `l_filter` | ch 7 CC 23 (14-bit pair, LSB CC 55) | not tested | not tested | On the mixer channel (7), not the deck channel. The center click sends ch 7 note 116 (see l_filter_click). |
| headphone CUE (SHIFT: TAP) `l_hp_cue` | ch 1 note 84 | ch 1 note 104 | own message, 127 on / 0 off (seen on the unit) |  |
| SHIFT + fader leaves bottom (CH FADER START) `l_fader_start` | ch 1 note 102 | not tested | not tested | Only sent while SHIFT is held. Only sent while SHIFT is held, when channel fader 1 leaves the bottom. |
| SHIFT + fader returns to bottom `l_fader_stop` | ch 1 note 82 | not tested | not tested | Only sent while SHIFT is held. Only sent while SHIFT is held, when channel fader 1 returns to the bottom. |
| FILTER center click `l_filter_click` | ch 7 note 116 | not tested | not tested |  |

### Right strip

| Control | MIDI | With SHIFT | LED | Notes |
|---|---|---|---|---|
| CHANNEL FADER 2 `ch2_fader` | ch 2 CC 19 (14-bit pair, LSB CC 51) | same message | not tested | Under SHIFT it still sends CC 19 and ALSO sends CH FADER START notes: note 102 when it leaves the bottom, note 82 when it returns (see r_fader_start / r_fader_stop). |
| LOW `r_low` | ch 2 CC 15 (14-bit pair, LSB CC 47) | same message | not tested |  |
| TRIM `r_trim` | ch 2 CC 4 (14-bit pair, LSB CC 36) | not tested | not tested |  |
| HI `r_hi` | ch 2 CC 7 (14-bit pair, LSB CC 39) | not tested | not tested |  |
| MID `r_mid` | ch 2 CC 11 (14-bit pair, LSB CC 43) | not tested | not tested |  |
| FILTER (LPF <-> HPF) `r_filter` | ch 7 CC 24 (14-bit pair, LSB CC 56) | not tested | not tested | On the mixer channel (7), not the deck channel. The center click sends ch 7 note 117 (see r_filter_click). |
| headphone CUE `r_hp_cue` | ch 2 note 84 | not tested | own message, 127 on / 0 off (seen on the unit) |  |
| FX1 ASSIGN (right) `fx_assign_1_r` | ch 7 note 77 | ch 7 note 113 | own message, 127 on / 0 off (seen on the unit) |  |
| FX2 ASSIGN (right) `fx_assign_2_r` | ch 7 note 81 | ch 7 note 85 | own message, 127 on / 0 off (seen on the unit) |  |
| SHIFT + fader leaves bottom (CH FADER START) `r_fader_start` | ch 2 note 102 | not tested | not tested | Only sent while SHIFT is held. Only sent while SHIFT is held, when channel fader 2 leaves the bottom. |
| SHIFT + fader returns to bottom `r_fader_stop` | ch 2 note 82 | not tested | not tested | Only sent while SHIFT is held. Only sent while SHIFT is held, when channel fader 2 returns to the bottom. |
| FILTER center click `r_filter_click` | ch 7 note 117 | not tested | not tested |  |

### Left deck

| Control | MIDI | With SHIFT | LED | Notes |
|---|---|---|---|---|
| PLAY/PAUSE (SHIFT: STUTTER) `l_play` | ch 1 note 11 | ch 1 note 71 | own message, 127 on / 0 off (seen on the unit) |  |
| CUE `l_cue` | ch 1 note 12 | ch 1 note 72 | own message, 127 on / 0 off (seen on the unit) |  |
| SHIFT `l_shift` | ch 1 note 63 | not tested | not tested | Sends press and release, so it works as a held modifier. SHIFT is applied in hardware and is global: either SHIFT button shifts controls on both sides. |
| SYNC (SHIFT: SYNC OFF) `l_sync` | ch 1 note 88 | ch 1 note 92 | own message, 127 on / 0 off (seen on the unit) |  |
| JOG MODE (vinyl) `l_jog_mode` | ch 1 note 23 | not tested | not lit by its own message | Also changes the wheel's feel in hardware. Reported during mapping (right side): with SHIFT held it still sent note 23. That press is not in the logs, so its SHIFT state is listed as not tested. Did not light when its own message was sent back. May be hardware-driven or use another message. |
| DECK 1 `l_deck1` | ch 1 note 114 | ch 1 note 115 (inferred) | not lit by its own message | SHIFT message inferred from the matching right-side control (not yet pressed on this side). Does NOT move the left strip to another channel. The strip keeps sending on ch 1; the host must remember which deck each side is on. Did not light when its own message was sent back. May be hardware-driven or use another message. |
| DECK 3 `l_deck3` | ch 3 note 114 | ch 3 note 115 (inferred) | not lit by its own message | SHIFT message inferred from the matching right-side control (not yet pressed on this side). Sent on ch 3, but the left strip's controls stay on ch 1 after pressing it. Did not light when its own message was sent back. May be hardware-driven or use another message. |
| SLIP `l_slip` | ch 1 note 64 | not tested | own message, 127 on / 0 off (seen on the unit) |  |
| TEMPO fader `l_tempo` | ch 1 CC 0 (14-bit pair, LSB CC 32) | not tested | not tested | 14-bit. Direction: see open questions. |
| KEY LOCK `l_key_lock` | no MIDI seen |  |  | No MIDI was seen from KEY LOCK on the measured unit, with or without SHIFT. Mixxx's mapping for the sibling DDJ-SX (mixxxdj/mixxx, res/controllers/Pioneer DDJ-SX.midi.xml, main branch, checked 2026-12-02) uses note 26 (SHIFT: note 96) for KEY LOCK, so this may be a faulty switch on this unit rather than a design fact. See open questions. |
| AUTO / TAP `l_auto_tap` | ch 1 note 117 | ch 1 note 118 (inferred) | not lit by its own message | SHIFT message inferred from the matching right-side control (not yet pressed on this side). Did not light when its own message was sent back. May be hardware-driven or use another message. |
| PAD PLUS (ON) `l_pad_plus` | ch 1 note 119 | ch 1 note 120 (inferred) | not lit by its own message | SHIFT message inferred from the matching right-side control (not yet pressed on this side). Did not light when its own message was sent back. May be hardware-driven or use another message. |
| JOG edge `l_jog_edge` | ch 1 CC 33 (relative, 64 = still) | ch 1 CC 38 (relative, 64 = still) | not tested | Relative, centered on 64: above 64 = clockwise, below = counter-clockwise; value - 64 is the number of steps in that message. Under SHIFT the edge sends CC 38 (the top plate sends CC 31). Mixxx's mapping for the sibling DDJ-SX (mixxxdj/mixxx, res/controllers/Pioneer DDJ-SX.midi.xml, main branch, checked 2026-12-02) uses the same four CCs (33/34, and 38/31 with SHIFT), and also maps a CC 35 platter message not seen on this unit. A hard spin produced up to about 330 messages and about 3,000 steps per second. |
| JOG top plate `l_jog_top` | ch 1 CC 34 (relative, 64 = still) | ch 1 CC 31 (relative, 64 = still) | not tested | Sent while the top plate is touched (all but 12 of about 29,000 messages arrived with the touch note on; the rest are likely ordering at 0.1 s resolution). Under SHIFT it sends CC 31 (the edge sends CC 38). |
| JOG touch sensor `l_jog_touch` | ch 1 note 54 | ch 1 note 103 | not tested | Capacitive touch on the top plate: press when touched, release when let go. |

### Right deck

| Control | MIDI | With SHIFT | LED | Notes |
|---|---|---|---|---|
| PLAY/PAUSE (SHIFT: STUTTER) `r_play` | ch 2 note 11 | ch 2 note 71 | own message, 127 on / 0 off (seen on the unit) |  |
| CUE `r_cue` | ch 2 note 12 | ch 2 note 72 | own message, 127 on / 0 off (seen on the unit) |  |
| JOG edge `r_jog_edge` | ch 2 CC 33 (relative, 64 = still) | ch 2 CC 38 (relative, 64 = still) | not tested | Relative, centered on 64: above 64 = clockwise, below = counter-clockwise; value - 64 is the number of steps in that message. Under SHIFT the edge sends CC 38 (the top plate sends CC 31). Mixxx's mapping for the sibling DDJ-SX (mixxxdj/mixxx, res/controllers/Pioneer DDJ-SX.midi.xml, main branch, checked 2026-12-02) uses the same four CCs (33/34, and 38/31 with SHIFT), and also maps a CC 35 platter message not seen on this unit. |
| JOG top plate `r_jog_top` | ch 2 CC 34 (relative, 64 = still) | ch 2 CC 31 (relative, 64 = still) | not tested | Sent while the top plate is touched. Under SHIFT it sends CC 31 (the edge sends CC 38). |
| JOG touch sensor `r_jog_touch` | ch 2 note 54 | ch 2 note 103 | not tested | Capacitive touch on the top plate: press when touched, release when let go. |
| SHIFT `r_shift` | ch 2 note 63 | not tested | not tested | Same as left SHIFT. Right SHIFT + left pad 1 sent the shifted pad note (ch 8 note 8). |
| TEMPO fader `r_tempo` | ch 2 CC 0 (14-bit pair, LSB CC 32) | not tested | not tested |  |
| KEY LOCK `r_key_lock` | no MIDI seen |  |  | No MIDI was seen from KEY LOCK on the measured unit, with or without SHIFT. Mixxx's mapping for the sibling DDJ-SX (mixxxdj/mixxx, res/controllers/Pioneer DDJ-SX.midi.xml, main branch, checked 2026-12-02) uses note 26 (SHIFT: note 96) for KEY LOCK, so this may be a faulty switch on this unit rather than a design fact. See open questions. |
| SLIP `r_slip` | ch 2 note 64 | not tested | own message, 127 on / 0 off (seen on the unit) |  |
| JOG MODE (vinyl) `r_jog_mode` | ch 2 note 23 | not tested | not lit by its own message | Also changes the wheel's feel in hardware. Reported during mapping (right side): with SHIFT held it still sent note 23. That press is not in the logs, so its SHIFT state is listed as not tested. Did not light when its own message was sent back. May be hardware-driven or use another message. |
| DECK 2 `r_deck2` | ch 2 note 114 | ch 2 note 115 | not lit by its own message | Does NOT move the right strip to another channel. The strip keeps sending on ch 2. Did not light when its own message was sent back. May be hardware-driven or use another message. |
| DECK 4 `r_deck4` | ch 4 note 114 | ch 4 note 115 | not lit by its own message | Sent on ch 4, but the right strip's controls stay on ch 2 after pressing it. Did not light when its own message was sent back. May be hardware-driven or use another message. |
| SYNC (SHIFT: SYNC OFF) `r_sync` | ch 2 note 88 | ch 2 note 92 | own message, 127 on / 0 off (seen on the unit) |  |
| AUTO / TAP `r_auto_tap` | ch 2 note 117 | ch 2 note 118 | not lit by its own message | Did not light when its own message was sent back. May be hardware-driven or use another message. |
| PAD PLUS (ON) `r_pad_plus` | ch 2 note 119 | ch 2 note 120 | not lit by its own message | Did not light when its own message was sent back. May be hardware-driven or use another message. |

### Left loop

| Control | MIDI | With SHIFT | LED | Notes |
|---|---|---|---|---|
| AUTO LOOP (SHIFT: LOOP ACTIVE) `l_auto_loop` | ch 1 note 20 | ch 1 note 80 | own message, 127 on / 0 off (seen on the unit) |  |
| 1/2X (SHIFT: LOOP IN) `l_loop_half` | ch 1 note 18 | ch 1 note 97 | own message, 127 on / 0 off (seen on the unit) |  |
| 2X (SHIFT: LOOP OUT) `l_loop_double` | ch 1 note 19 | ch 1 note 98 | own message, 127 on / 0 off (seen on the unit) |  |
| PARAMETER < (SHIFT: PARAMETER 2 <) `l_param_left` | ch 1 note 36 | ch 1 note 1 | own message, 127 on / 0 off (seen on the unit) |  |
| PARAMETER > (SHIFT: PARAMETER 2 >) `l_param_right` | ch 1 note 44 | ch 1 note 9 | own message, 127 on / 0 off (seen on the unit) |  |

### Right loop

| Control | MIDI | With SHIFT | LED | Notes |
|---|---|---|---|---|
| AUTO LOOP (SHIFT: LOOP ACTIVE) `r_auto_loop` | ch 2 note 20 | ch 2 note 80 | own message, 127 on / 0 off (seen on the unit) |  |
| 1/2X (SHIFT: LOOP IN) `r_loop_half` | ch 2 note 18 | ch 2 note 97 | own message, 127 on / 0 off (seen on the unit) |  |
| 2X (SHIFT: LOOP OUT) `r_loop_double` | ch 2 note 19 | ch 2 note 98 | own message, 127 on / 0 off (seen on the unit) |  |
| PARAMETER < (SHIFT: PARAMETER 2 <) `r_param_left` | ch 2 note 36 | ch 2 note 1 | own message, 127 on / 0 off (seen on the unit) |  |
| PARAMETER > (SHIFT: PARAMETER 2 >) `r_param_right` | ch 2 note 44 | ch 2 note 9 | own message, 127 on / 0 off (seen on the unit) |  |

### Left pads

| Control | MIDI | With SHIFT | LED | Notes |
|---|---|---|---|---|
| HOT CUE (SHIFT: CUE ROLL) `l_mode_hotcue` | ch 1 note 27 | ch 1 note 105 | not lit by its own message | Did not light when its own message was sent back. May be hardware-driven or use another message. |
| ROLL (SHIFT: TRANS) `l_mode_roll` | ch 1 note 30 | ch 1 note 107 | not lit by its own message | Did not light when its own message was sent back. May be hardware-driven or use another message. |
| SLICER (SHIFT: COMBO FX) `l_mode_slicer` | ch 1 note 32 | ch 1 note 109 | not lit by its own message | Did not light when its own message was sent back. May be hardware-driven or use another message. |
| SAMPLER (SHIFT: SAMPLER ROLL / VELOCITY) `l_mode_sampler` | ch 1 note 34 | ch 1 note 111 | not lit by its own message | SHIFT label on the panel: SAMPLER ROLL / VELOCITY. Pressing it does not make the pads velocity-sensitive (pads always send 127). Did not light when its own message was sent back. May be hardware-driven or use another message. |
| PAD 1 `l_pad1` | ch 8 note 0 | ch 8 note 8 | via ch 8 note 48, 127 on / 0 off (seen on the unit) | Press notes come from one of two groups: 0-7 (SHIFT 8-15) or 48-55 (SHIFT 56-63); see alternates. Decode either: pad = note % 8 + 1, shifted = note % 16 >= 8. Also sends: ch 8 note 48; ch 8 note 56 with SHIFT. |
| PAD 2 `l_pad2` | ch 8 note 1 | ch 8 note 9 | via ch 8 note 49, 127 on / 0 off (inferred) | Press notes come from one of two groups: 0-7 (SHIFT 8-15) or 48-55 (SHIFT 56-63); see alternates. Decode either: pad = note % 8 + 1, shifted = note % 16 >= 8. Also sends: ch 8 note 49; ch 8 note 57 with SHIFT. This LED is physically dead on the measured unit; note 49 follows the pattern verified on all 15 other pads. |
| PAD 3 `l_pad3` | ch 8 note 2 | ch 8 note 10 | via ch 8 note 50, 127 on / 0 off (seen on the unit) | Press notes come from one of two groups: 0-7 (SHIFT 8-15) or 48-55 (SHIFT 56-63); see alternates. Decode either: pad = note % 8 + 1, shifted = note % 16 >= 8. Also sends: ch 8 note 50; ch 8 note 58 with SHIFT. |
| PAD 4 `l_pad4` | ch 8 note 3 | ch 8 note 11 | via ch 8 note 51, 127 on / 0 off (seen on the unit) | Press notes come from one of two groups: 0-7 (SHIFT 8-15) or 48-55 (SHIFT 56-63); see alternates. Decode either: pad = note % 8 + 1, shifted = note % 16 >= 8. Also sends: ch 8 note 51; ch 8 note 59 with SHIFT. |
| PAD 5 `l_pad5` | ch 8 note 4 | ch 8 note 12 | via ch 8 note 52, 127 on / 0 off (seen on the unit) | Press notes come from one of two groups: 0-7 (SHIFT 8-15) or 48-55 (SHIFT 56-63); see alternates. Decode either: pad = note % 8 + 1, shifted = note % 16 >= 8. Also sends: ch 8 note 52 (inferred); ch 8 note 60 (inferred) with SHIFT. |
| PAD 6 `l_pad6` | ch 8 note 5 | ch 8 note 13 | via ch 8 note 53, 127 on / 0 off (seen on the unit) | Press notes come from one of two groups: 0-7 (SHIFT 8-15) or 48-55 (SHIFT 56-63); see alternates. Decode either: pad = note % 8 + 1, shifted = note % 16 >= 8. Also sends: ch 8 note 53 (inferred); ch 8 note 61 (inferred) with SHIFT. |
| PAD 7 `l_pad7` | ch 8 note 6 | ch 8 note 14 | via ch 8 note 54, 127 on / 0 off (seen on the unit) | Press notes come from one of two groups: 0-7 (SHIFT 8-15) or 48-55 (SHIFT 56-63); see alternates. Decode either: pad = note % 8 + 1, shifted = note % 16 >= 8. Also sends: ch 8 note 54 (inferred); ch 8 note 62 (inferred) with SHIFT. |
| PAD 8 `l_pad8` | ch 8 note 7 | ch 8 note 15 | via ch 8 note 55, 127 on / 0 off (seen on the unit) | Press notes come from one of two groups: 0-7 (SHIFT 8-15) or 48-55 (SHIFT 56-63); see alternates. Decode either: pad = note % 8 + 1, shifted = note % 16 >= 8. Also sends: ch 8 note 55 (inferred); ch 8 note 63 (inferred) with SHIFT. |

### Right pads

| Control | MIDI | With SHIFT | LED | Notes |
|---|---|---|---|---|
| HOT CUE (SHIFT: CUE ROLL) `r_mode_hotcue` | ch 2 note 27 | ch 2 note 105 | not lit by its own message | Did not light when its own message was sent back. May be hardware-driven or use another message. |
| ROLL (SHIFT: TRANS) `r_mode_roll` | ch 2 note 30 | ch 2 note 107 | not lit by its own message | Did not light when its own message was sent back. May be hardware-driven or use another message. |
| SLICER (SHIFT: COMBO FX) `r_mode_slicer` | ch 2 note 32 | ch 2 note 109 | not lit by its own message | Did not light when its own message was sent back. May be hardware-driven or use another message. |
| SAMPLER (SHIFT: SAMPLER ROLL / VELOCITY) `r_mode_sampler` | ch 2 note 34 | ch 2 note 111 | not lit by its own message | SHIFT label on the panel: SAMPLER ROLL / VELOCITY. Pressing it does not make the pads velocity-sensitive (pads always send 127). Did not light when its own message was sent back. May be hardware-driven or use another message. |
| PAD 1 `r_pad1` | ch 9 note 0 | ch 9 note 8 | via ch 9 note 48, 127 on / 0 off (seen on the unit) | Press notes come from one of two groups: 0-7 (SHIFT 8-15) or 48-55 (SHIFT 56-63); see alternates. Decode either: pad = note % 8 + 1, shifted = note % 16 >= 8. Also sends: ch 9 note 48 (inferred); ch 9 note 56 (inferred) with SHIFT. |
| PAD 2 `r_pad2` | ch 9 note 1 | ch 9 note 9 | via ch 9 note 49, 127 on / 0 off (seen on the unit) | Press notes come from one of two groups: 0-7 (SHIFT 8-15) or 48-55 (SHIFT 56-63); see alternates. Decode either: pad = note % 8 + 1, shifted = note % 16 >= 8. Also sends: ch 9 note 49 (inferred); ch 9 note 57 (inferred) with SHIFT. |
| PAD 3 `r_pad3` | ch 9 note 2 | ch 9 note 10 | via ch 9 note 50, 127 on / 0 off (seen on the unit) | Press notes come from one of two groups: 0-7 (SHIFT 8-15) or 48-55 (SHIFT 56-63); see alternates. Decode either: pad = note % 8 + 1, shifted = note % 16 >= 8. Also sends: ch 9 note 50 (inferred); ch 9 note 58 (inferred) with SHIFT. |
| PAD 4 `r_pad4` | ch 9 note 3 | ch 9 note 11 | via ch 9 note 51, 127 on / 0 off (seen on the unit) | Press notes come from one of two groups: 0-7 (SHIFT 8-15) or 48-55 (SHIFT 56-63); see alternates. Decode either: pad = note % 8 + 1, shifted = note % 16 >= 8. Also sends: ch 9 note 51 (inferred); ch 9 note 59 (inferred) with SHIFT. |
| PAD 5 `r_pad5` | ch 9 note 4 | ch 9 note 12 | via ch 9 note 52, 127 on / 0 off (seen on the unit) | Press notes come from one of two groups: 0-7 (SHIFT 8-15) or 48-55 (SHIFT 56-63); see alternates. Decode either: pad = note % 8 + 1, shifted = note % 16 >= 8. Also sends: ch 9 note 52 (inferred); ch 9 note 60 (inferred) with SHIFT. |
| PAD 6 `r_pad6` | ch 9 note 5 | ch 9 note 13 | via ch 9 note 53, 127 on / 0 off (seen on the unit) | Press notes come from one of two groups: 0-7 (SHIFT 8-15) or 48-55 (SHIFT 56-63); see alternates. Decode either: pad = note % 8 + 1, shifted = note % 16 >= 8. Also sends: ch 9 note 53 (inferred); ch 9 note 61 (inferred) with SHIFT. |
| PAD 7 `r_pad7` | ch 9 note 6 | ch 9 note 14 | via ch 9 note 54, 127 on / 0 off (seen on the unit) | Press notes come from one of two groups: 0-7 (SHIFT 8-15) or 48-55 (SHIFT 56-63); see alternates. Decode either: pad = note % 8 + 1, shifted = note % 16 >= 8. Also sends: ch 9 note 54 (inferred); ch 9 note 62 (inferred) with SHIFT. |
| PAD 8 `r_pad8` | ch 9 note 7 | ch 9 note 15 | via ch 9 note 55, 127 on / 0 off (seen on the unit) | Press notes come from one of two groups: 0-7 (SHIFT 8-15) or 48-55 (SHIFT 56-63); see alternates. Decode either: pad = note % 8 + 1, shifted = note % 16 >= 8. Also sends: ch 9 note 55 (inferred); ch 9 note 63 (inferred) with SHIFT. |

### FX 1 (left)

| Control | MIDI | With SHIFT | LED | Notes |
|---|---|---|---|---|
| FX knob 1 `fx1_knob1` | ch 5 CC 2 (14-bit pair, LSB CC 34) | not tested | not tested |  |
| FX knob 2 `fx1_knob2` | ch 5 CC 4 (14-bit pair, LSB CC 36) | not tested | not tested |  |
| FX knob 3 `fx1_knob3` | ch 5 CC 6 (14-bit pair, LSB CC 38) | not tested | not tested |  |
| BEATS `fx1_beats` | ch 5 CC 0 (14-bit pair, LSB CC 32) | not tested | not tested |  |
| FX ON 1 (SHIFT: FX SELECT 1) `fx1_btn1` | ch 5 note 71 | ch 5 note 99 | own message, 127 on / 0 off (seen on the unit) |  |
| FX ON 2 (SHIFT: FX SELECT 2) `fx1_btn2` | ch 5 note 72 | ch 5 note 100 | own message, 127 on / 0 off (seen on the unit) |  |
| FX ON 3 (SHIFT: FX SELECT 3) `fx1_btn3` | ch 5 note 73 | ch 5 note 101 | own message, 127 on / 0 off (seen on the unit) |  |
| TAP / FX MODE (SHIFT: FX MODE) `fx1_btn4` | ch 5 note 74 | ch 5 note 102 | own message, 127 on / 0 off (seen on the unit) |  |

### FX 2 (right)

| Control | MIDI | With SHIFT | LED | Notes |
|---|---|---|---|---|
| FX knob 1 `fx2_knob1` | ch 6 CC 2 (14-bit pair, LSB CC 34) | not tested | not tested |  |
| FX knob 2 `fx2_knob2` | ch 6 CC 4 (14-bit pair, LSB CC 36) | not tested | not tested |  |
| FX knob 3 `fx2_knob3` | ch 6 CC 6 (14-bit pair, LSB CC 38) | not tested | not tested |  |
| BEATS `fx2_beats` | ch 6 CC 0 (14-bit pair, LSB CC 32) | not tested | not tested |  |
| FX ON 1 (SHIFT: FX SELECT 1) `fx2_btn1` | ch 6 note 71 | ch 6 note 99 | own message, 127 on / 0 off (seen on the unit) |  |
| FX ON 2 (SHIFT: FX SELECT 2) `fx2_btn2` | ch 6 note 72 | ch 6 note 100 | own message, 127 on / 0 off (seen on the unit) |  |
| FX ON 3 (SHIFT: FX SELECT 3) `fx2_btn3` | ch 6 note 73 | ch 6 note 101 | own message, 127 on / 0 off (seen on the unit) |  |
| TAP / FX MODE (SHIFT: FX MODE) `fx2_btn4` | ch 6 note 74 | ch 6 note 102 | own message, 127 on / 0 off (seen on the unit) |  |

## Other messages

Seen in the logs but belonging to no single control.

| Message | Meaning | Seen |
|---|---|---|
| ch 3 CC 0 (14-bit pair, LSB CC 32) | deck 3 TEMPO value (inferred from the ch 1/2 layout) | state dump only |
| ch 3 CC 4 (14-bit pair, LSB CC 36) | deck 3 TRIM value (inferred from the ch 1/2 layout) | state dump only |
| ch 3 CC 7 (14-bit pair, LSB CC 39) | deck 3 HI value (inferred from the ch 1/2 layout) | state dump only |
| ch 3 CC 11 (14-bit pair, LSB CC 43) | deck 3 MID value (inferred from the ch 1/2 layout) | state dump only |
| ch 3 CC 15 (14-bit pair, LSB CC 47) | deck 3 LOW value (inferred from the ch 1/2 layout) | state dump only |
| ch 3 CC 19 (14-bit pair, LSB CC 51) | deck 3 channel fader value (inferred from the ch 1/2 layout) | state dump only |
| ch 4 CC 0 (14-bit pair, LSB CC 32) | deck 4 TEMPO value (inferred from the ch 1/2 layout) | state dump only |
| ch 4 CC 4 (14-bit pair, LSB CC 36) | deck 4 TRIM value (inferred from the ch 1/2 layout) | state dump only |
| ch 4 CC 7 (14-bit pair, LSB CC 39) | deck 4 HI value (inferred from the ch 1/2 layout) | state dump only |
| ch 4 CC 11 (14-bit pair, LSB CC 43) | deck 4 MID value (inferred from the ch 1/2 layout) | state dump only |
| ch 4 CC 15 (14-bit pair, LSB CC 47) | deck 4 LOW value (inferred from the ch 1/2 layout) | state dump only |
| ch 4 CC 19 (14-bit pair, LSB CC 51) | deck 4 channel fader value (inferred from the ch 1/2 layout) | state dump only |
| ch 7 CC 25 (14-bit pair, LSB CC 57) | deck 3 FILTER value (inferred: CC 23/24 are decks 1/2) | state dump only |
| ch 7 CC 26 (14-bit pair, LSB CC 58) | deck 4 FILTER value (inferred: CC 23/24 are decks 1/2) | state dump only |
| ch 7 CC 1 (14-bit pair, LSB CC 33) | unknown (127 in every dump) | state dump only |
| ch 1 note 58 | unknown state flag (on for all four decks in the dump) | state dump only |
| ch 1 note 59 | unknown state flag (off in the dump) | state dump only |
| ch 1 note 60 | unknown state flag: on for decks 1-2 and off for 3-4 in the dump (possibly 'deck selected') | state dump only |
| ch 1 note 65 | unknown state flag (off in the dump) | state dump only |
| ch 2 note 58 | unknown state flag (on for all four decks in the dump) | state dump only |
| ch 2 note 59 | unknown state flag (off in the dump) | state dump only |
| ch 2 note 60 | unknown state flag: on for decks 1-2 and off for 3-4 in the dump (possibly 'deck selected') | state dump only |
| ch 2 note 65 | unknown state flag (off in the dump) | state dump only |
| ch 3 note 58 | unknown state flag (on for all four decks in the dump) | state dump only |
| ch 3 note 59 | unknown state flag (off in the dump) | state dump only |
| ch 3 note 60 | unknown state flag: on for decks 1-2 and off for 3-4 in the dump (possibly 'deck selected') | state dump only |
| ch 3 note 65 | unknown state flag (off in the dump) | state dump only |
| ch 4 note 58 | unknown state flag (on for all four decks in the dump) | state dump only |
| ch 4 note 59 | unknown state flag (off in the dump) | state dump only |
| ch 4 note 60 | unknown state flag: on for decks 1-2 and off for 3-4 in the dump (possibly 'deck selected') | state dump only |
| ch 4 note 65 | unknown state flag (off in the dump) | state dump only |

## Open questions

Not yet measured. Corrections from other units are welcome.

- KEY LOCK: does it send note 26 (as on the sibling DDJ-SX) on a working unit? Nothing was seen on the measured one.
- Headphone LEVEL: probably analog (no MIDI); not captured.
- Which messages light the pad-mode buttons, JOG MODE, AUTO/TAP, PAD PLUS and DECK LEDs (own message and note 13 tried for JOG MODE).
- What selects the pad note group (0-7 vs 48-55).
- Left-side SHIFT messages for DECK 1/3, AUTO/TAP and PAD PLUS are inferred from the right side.
- TEMPO fader direction (which end is the low value) was not recorded.
- Firmware version of the measured unit.
- What triggers the state dump (a request message from the host, a timer, or a hardware event).
- The meaning of state notes 58/59/60/65 on ch 1-4 and of ch 7 CC 1/33, seen only in the dump.
- Whether the right pads also use the 48-55 note group (seen only on the left).
- SHIFT not yet tested on: sampler_volume, crossfader, l_jog_mode, l_slip, l_tempo, fx1_knob1, fx1_knob2, fx1_knob3, fx1_beats, fx2_knob1, fx2_knob2, fx2_knob3, fx2_beats, l_trim, l_hi, l_mid, l_low, l_filter, browse_press, r_trim, r_hi, r_mid, r_filter, r_hp_cue, r_tempo, r_slip, r_jog_mode, l_filter_click, r_filter_click.

## How this was measured

Every control was operated by hand while a mido listener logged incoming MIDI. SHIFT was tested on most controls; the ones never moved with SHIFT held are listed under open questions. LED feedback was tested by sending messages back to the controller. Controls whose SHIFT message was not pressed on one side are marked verified: inferred.

- Measured: 2026-12-02, 1 unit(s)
- Host: macOS, a mido (Python) listener: an earlier version of tools/capture.py with 0.1 s timestamps and no port name in its log
- Firmware: not recorded
- Raw logs ([`captures/`](captures/)): captures/: the raw listener logs of everything the unit SENT, one line per message: '<seconds> <mido message>'. mido prints channels 0-15; map.json uses MIDI channels 1-16 (capture channel + 1). LED tests (messages sent TO the unit) are not in the logs.

### Conventions

- **Channels**: 1-16 (MIDI convention). Raw byte/mido channel = channel - 1.
- **Button**: note_on velocity 127 on press, note_on velocity 0 on release. No note_off messages were ever sent.
- **Absolute 14bit**: High-resolution pair: MSB on CC number, LSB on CC number + 32 (field lsb); value = MSB*128 + LSB. On this unit the LSB moves in steps of 16 (0, 16 ... 112, and 127 at full scale), so the real resolution is about 10 bits, not 14.
- **Relative offset64**: value - 64 = signed number of steps in this message: 65+ = clockwise (forward), 63- = counter-clockwise. One message can carry many steps (values 49-73 seen on the jogs).
- **Relative twos complement**: 1 = +1 (clockwise), 127 = -1 (counter-clockwise).
- **Verified**: measured = seen in the raw captures, in the stated SHIFT state; observed = seen on the unit by eye (LED tests: messages sent to the device were not logged); inferred = from symmetry or a related control, not seen.
- **Shift**: shift absent = not tested; shift: "same" = tested, sends the same message; only_with_shift = the message is only sent while SHIFT is held.

License: CC0 1.0 (public domain). Use it for anything.
