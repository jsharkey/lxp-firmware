# Testing the ESPHome settings against the factory firmware, and an audit of the ratings

Three things, all on emulated images. Nothing here was tried on a real unit.

## 1. Every lxp-esphome setting, written to the factory firmware

`tools/esphome_writes.py` compiles the C++ snippets of [lxp-esphome](https://github.com/jsharkey/lxp-esphome)'s own entities, sends what they
send to each model's factory image as Modbus writes, and reads the result back. For each number, select, switch and time it tries the ends of
the range, the steps next to them and some values between, then one value outside. The setting has to show the value it was given, and no other bit
or register may change unless we know why. 12000XP App 0x07, 6000XP 0x12, 18kPV 0x1B and 0x2A, XR 60 0x07 and GridBOSS 0x16: about 5,100 writes.

No setting writes a wrong register, scale or bit. What it did find:

- **12000XP, App 0x07: any write to HR 179 turns PV arc-fault protection (bit 12) off**, whatever the write is for, and Modbus can't turn it on. Only
  the inverter's screen can. HR 179 also holds AC couple, smart load, the RSD switch and more, so changing any of those over Modbus drops the
  protection. We knew the firmware does this ([arc fault](wiring/ARM-UART5-dongle/topics/arc-fault.md)), but nothing warned users. Not on Apps 0x03 to
  0x06, nor on the 6000XP's App 0x12.
- **18kPV and XR 60: HR 234 can't be set to 0.** While quick charge is on it takes 1 to 65535, and HR 233 bit 0 ends it. The data said 0.
- **18kPV from App 0x20, and XR 60: HR 179 bits 9 and 10 are one choice** (known before, and lxp-esphome says so). Setting either to voltage sets both, so AC charge and discharge always go by the same one.

The other side effects it saw are known and harmless, or part of what the setting does, such as a grid rule that loads its own limits. The tool lists
them, with the reason, under `SIDE_EFFECTS`. Some values are taken only after another setting has moved, for example a start SOC above the end SOC;
the tool looks for that setting and names it (`--all`).

**XR 60 quick charge** counts down as on the 18kPV: HR 234 went 3, 2, 1, 0 at 3000 passes of the AC-charge routine (`08069714`) each, and at 0
HR 233 bit 0 cleared itself.

**What this can't show:** what the DSP and the relays do with a stored value, and firmware versions other than those above.

## 2. IR 95 on the 6000XP

The battery's say on charging and discharging, which was medium on the 6000XP because the runs differed from the 12000XP's. The same battery messages were
sent to both images 1200 times, with a DSP battery reading in place:

| Bit | Result | Rating |
|---|---|---|
| 1, may discharge | equal in all 1200, on in 844 | high, as on the 12000XP (rule A, kind 2) |
| 4, asks for a charge | equal in all 1200, on in 571 | high, the same way |
| 0, may charge | equal in 1200 with a DSP reading, but different in 419 of 1200 without one | stays medium: one mismatch rules a value out |

The decision itself is the same code (`080359dc` on the 12000XP, `0801b390` on App 0x12, `0801b88c` on 0x15). What differs is the flag for the system
charge limits, HR 227 and 228 (`080358dc`, `0801b2e0`, `0801b790`): App 0x12 keeps charging forbidden until the DSP has sent a battery voltage, and applies
the limits at once. The 12000XP, and the 6000XP from App 0x15, allow charging until then and wait 100 passes. Rule A was written for whole registers. Rating
its bits one by one is our reading of it, as was done for IR 77 bit 2.

Not run: for battery brand codes 30 and 31 the 6000XP takes the lead-acid path, the 12000XP the lithium one.

## 3. Ratings that were looser than our rules

[Provenance](wiring/ARM-UART5-dongle/provenance.md) says that a firmware trace alone is low. Of 154 rows checked:

| Change | Rows |
|---|---|
| medium to low | 82 |
| high to low | 5: 18kPV HR 229 and 262, IR 1000-1002 |
| high to medium | 1: 18kPV HR 225 |
| medium to high | 2: 18kPV HR 248-250 and 251. EG4's page for the 18kPV names the WattNode CT settings |
| kept | 58 |
| waiting for a decision | 6, below |

The rating says how well a meaning is **documented**. The traces behind these rows stand: nothing here says that a traced meaning is wrong.

**Waiting for a decision**, so still high:

| Model | Register | Field | Why it's in doubt |
|---|---|---|---|
| 18kPV | HR 253 | RecoveryThresholdSOC | no manual, page or app entry for this model; only a bare parameter name in a script. The XPs' manuals do have it |
| 18kPV | HR 254 | RecoveryThresholdVolt | the same |
| 18kPV | HR 268 | MaxBackFlowCeiling | no document names it. The manual's *Max Export to Grid* is HR 103 |
| 6000XP | IR 210 | QuickChargeRemaining | no document for this model. Stands only if rule A covers what the App works out itself |
| 6000XP | HR 234 | QuickChargeMinutes | the same, and rule A speaks of input registers |

The sixth, XR 60 IR 96 (battery packs), could go from medium to high: EG4's page for the XR 60 has a *Total Battery* field. It stays medium because
the unit on that page reads 0.

## Rerun

    python3 tools/esphome_writes.py [target ...]     # needs ESPHOME, REGVER_DIR and GRIDBOSS_IMAGES; about a minute

The IR 95 runs and the XR 60 countdown used one-off scripts on `hr_write_order` and `xr60_trace`; the addresses above are the way back in.
