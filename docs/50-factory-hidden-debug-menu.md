# 50 — The factory HMI's hidden tabs (Debug, Energy, History, Flart Record), and why no key sequence opens them

**Scope:** the **12000XP** com MCU, image `ceaa-07xx` (vE, `reference/ceaa-07xx_vE_260214.bin`,
base `0x08000000`). Everything here is a **direct read** of that image (static disassembly
+ Unicorn emulation with `tools/hmi_trace.py` / `tools/hmi_field_crawl.py`) unless it's
marked *(inferred)*. Nothing here was tried on a real unit. The 18kPV has a different
HMI altogether ([docs/49](49-18kpv-dwin-hmi.md)) and isn't covered.

Rendered screens come from the proprietary image, so none are committed. Re-render
them locally with the commands in [How to see them](#how-to-see-them-in-emulation).

## TL;DR

- The factory LCD has **20 tabs**. **Four are flagged hidden:** Settings › **Energy**,
  Settings › **History**, Settings › **Debug**, and Notice › **Flart Record**.
- The flag is one byte per tab. It's copied from flash into RAM at every boot, and
  nothing else in the image writes it. Tab navigation skips any tab whose flag is set.
- **No key combination opens a hidden tab.** The key scanner handles the four keys one
  at a time and never looks at two together. It has a long-Enter event (≥ 1 s hold),
  but no HMI code ever reads it. There's no password screen, no boot-time key check,
  and the dongle's Modbus has no memory-write path.
- So the only ways in are: patch one byte in flash (`0x0800569b`, 1 → 0), write one byte
  in RAM (`0x2000c267`, via SWD), or put the screen in our own firmware.
- **What Debug holds:** five LED-ring controls, a task-timing overlay (`Soft Timer`), and
  `Measurement` (HR 1 bit 0). The LED and Soft Timer RAM isn't served by any Modbus
  register.

## The tab table

| | |
|---|---|
| RAM table | `0x2000c1dc`, 20 entries × 16 bytes |
| Flash source | `0x08005610` (0x140 bytes) |
| Copied by | `sub_08005830`, called from the HMI task `sub_0800f1dc` at every boot |
| Entry layout | +0 label pointer (chosen per language from `0x20000830`), +4 page-draw fn, +8 tab id, +9/+0xa label width, **+0xb hidden flag** |

The copy loop takes the +0xb byte straight from the flash entry, with no condition
(`0x0800592c` → `strb r5,[r7,#0xb]` at `0x08005936`). The one argument to `sub_08005830`
only scales the label width.

| # | Tab | Menu | Hidden | Flag in RAM | Flag in flash |
|---|---|---|---|---|---|
| 0 | Common | Settings | | | |
| 1 | Application | Settings | | | |
| 2 | Charge | Settings | | | |
| 3 | DisCharge | Settings | | | |
| 4 | Other | Settings | | | |
| 5 | Energy | Settings | **yes** | `0x2000c237` | `0x0800566b` |
| 6 | History | Settings | **yes** | `0x2000c247` | `0x0800567b` |
| 7 | Basic | Settings | | | |
| 8 | Debug | Settings | **yes** | `0x2000c267` | `0x0800569b` |
| 9–15 | Solar, Battery, Grid, UPS, LOAD, Parallel, Other | Data | | | |
| 16–18 | Fault Status, Alarm Status, Record | Notice | | | |
| 19 | Flart Record | Notice | **yes** | `0x2000c317` | `0x0800574b` |

The flash entry for Debug at `0x08005690` holds the words `0`, `0x0800d829` (page fn
`sub_0800d828`), `0x01000008` (id 8, hidden 1).

## How navigation skips them

Menu state lives at `0x20000000`: +0x9 is the screen state, +0xf/+0x10 the tab range,
+0x11 the current tab, and +0x40 the key-event word.

- **Ranges:** `sub_080107ec` sets the range from the main-menu choice: Settings 0..8,
  Data 9..15, Notice 16..19. Each menu opens on its first tab. Debug (8) is the last
  tab in the Settings range, so the flag is the only thing keeping it out.
- **Left and right:** the tab stepper `sub_08010bac` and the normaliser `sub_080106be`
  step past any entry whose +0xb byte is 1. On a stock unit, the Settings tabs go
  Common → Application → Charge → DisCharge → Other → Basic → (wrap).
- **Other writers of +0x11:** only the idle timeout `sub_080113a0`, which sets it to 0.
  No code computes a tab number from a key, a register or a counter.

## Why there's no magic key combination

The whole key path, from the GPIO pins to the HMI task:

1. **Scanner `sub_08016af0`** reads four pins: PC8 Esc, PA8 Down/next, PC9 Up, and
   PA11 Enter. Each key has its own counter, capped at 250 ticks. A press counts after
   3 ticks and is posted when the key is released.
   - Down and Up auto-repeat after 40 ticks.
   - Enter held ≥ 100 ticks posts a separate long-Enter bit, but only if `0x2000db4e`
     is under 7.
   - Nothing is posted while the backlight counter `0x200022a6` is 0, so the first
     press only wakes the screen.
2. **Pending bits** collect at `0x2000db75`. Bit 4 is long-Enter and bit 5 is the idle
   timeout.
3. **Dispatcher `sub_08016a20`** sends one event at a time to event group 0xa (through
   `sub_08014aa4`). In the HMI word the events are Enter 0x02, Esc 0x04, Up 0x08,
   Down 0x10, idle 0x20 and long-Enter 0x80.
4. **HMI task** waits in `sub_08014a24` and stores the event at `0x20000040`. The code
   that reads it only tests single bits: a bit test, `(and 0x1e) == 2`, or `tst 0x18`.

What that rules out:

- **Chords.** The scanner never combines two keys' counters, and the dispatcher sends
  one event at a time, so the HMI never sees two keys at once.
- **Long presses.** Long-Enter (0x80) is posted, but **no HMI code tests 0x80**. Holding
  Enter does nothing beyond the normal press it also produces. Down and Up only
  auto-repeat.
- **Sequences.** Nothing keeps a key history. No code compares recent presses to a
  pattern, and no counter advances +0x11 or clears a hidden flag.
- **A password.** The image has no password, engineer or factory-mode strings. The only
  `Debug` string is this tab's label.
- **Keys held at power-on.** `sub_08005830` reads no GPIO, and the scanner only starts
  with its task, after the table has been copied.
- **Over Modbus.** The dongle's Modbus has no memory-write function, and no register
  maps onto the tab table.

An HR 170 bit 4 write (relay override, `0x2000da6c`) does set `0x20002293` to 0x10. That
starts a short message screen of its own, not the Debug tab.

## What's on the Debug tab

Page fn `sub_0800d828` draws seven Settings fields (field table `0x200008d0`, entries ×
0x1c) and a `Num:122` field count.

| Field id | Label | RAM | What it does | Modbus |
|---|---|---|---|---|
| 118 | `LED Light Factor` | `0x2000051c` (float) | Brightness scale for the LED ring, shown as a percentage (30.0 % at boot, set by `sub_0800ad4c`). The colour writers `sub_080124bc`, `sub_08012534` and `sub_08012598` multiply by it | none |
| 114 | `LED CtrEn` | `0x2000db37` | Manual override. While it's non-zero, the state-to-LED-mode mapper in `sub_08016ec6` (at `0x08016fc2`) stops updating the mode | none |
| 115 | `LED Ctr` | `0x2000050c` | The LED mode byte, chosen from 8 options: Close, Mode1, Mode2, Mode3, Warn, Fault, Update, Normal (ring modes 0–7, [docs/40](40-led-ring.md)) | none |
| 116 | `LED Timer` | `0x20000662` | Read by the frame animator `sub_08012598` | none |
| 117 | `LED Mode` | `0x20000660` | Read by the frame animator `sub_08012598` | none |
| 119 | `Soft Timer` | `0x20002292` | When 1, the HMI task (at `0x0800f2dc`) draws nine `n:XXXX.XXms` lines over the screen from `sub_08014bb8(n)`. This is a task-timing profiler | none |
| 121 | `Measurement` | HR 1 bit 0 (`0x2000c869`) | ` Meter` (0) / `  CT  ` (1). Drawer `sub_0800ae60`, editor `sub_0800ae30`. The same bit turns on UART4 polling of the AFCI board ([identity](wiring/ARM-UART5-dongle/topics/identity.md), [arc-fault](wiring/ARM-UART5-dongle/topics/arc-fault.md)) | HR 1 b0 |

`LED CtrEn` + `LED Ctr` together let a technician hold the ring in any mode, for
example to check each colour on the line. Using it that way is *(inferred)*; the code
only shows the override.

## The other three hidden tabs

- **Energy (5, page fn `0x0800d6ac`):** six rows, each reading an existing input
  register's RAM. The rows are `PV1 Yield Today` (IR 28), `PV2 Yield Today` (IR 29),
  `PV1 Total Yield` (IR 40/41), `PV2 Total Yield` (IR 42/43), `Grid Today Import`
  (IR 37) and `Grid Total Import` (IR 58/59).
  - The scale is 0.1 kWh with automatic prefixes. Seeded, IR 28 = 1234 shows `123.4kW`
    and IR 40/41 = 123456 shows `12.3MW`.
  - The unit label says W, not Wh (`0W` when zero), which is a factory label bug.
  - The tab is hidden, so it adds no rating evidence for those IRs.
- **History (6):** the same Error Record list as Notice › Record.
- **Flart Record (19, page fn `0x0800ea74`):** calls `sub_0800f89c` and `0x0801190c`.
  It draws blank in emulation with no fault history seeded. Its purpose is unknown.
  "Flart" is probably a misspelling of "Fault" *(inferred)*.

## Fields no page draws

Besides the hidden tabs, the Settings field table has entries that no page draws,
hidden tabs included. I rendered each one by hooking the draw routine `sub_08010760`
on the unhidden Debug page and swapping one of its field ids (r2) for the target id, so
the factory's own drawer runs in that slot. This is analysis only: the swapped-in row
doesn't take focus, so its editor has to be read in the code.

| Entry | Label | What it is |
|---|---|---|
| 8 | `Customized Capacity` | **Not unreachable after all.** Common p1 draws it for a lead-acid battery with `Lead-acid Capacity: Custom` (HR 0 bits 10-14 = 31). It edits HR 147 directly ([battery-setup](wiring/ARM-UART5-dongle/topics/battery-setup.md)) |
| 18 | `Battery Wake up` | Renders `YES?`. An action button whose Enter case only shows the "set ok" pop-up and writes nothing: an inert stub |
| 23/24 | `Fan3 Max Speed` / `Fan3 Slope` | HR 246's low byte, stored but unused by the fan task ([temperatures-fans](wiring/ARM-UART5-dongle/topics/temperatures-fans.md)) |
| 120 | `Dry Control` | A checkbox for byte `0x2000db39`, which nothing else reads ([docs/16](16-arm-io-map.md#the-dry-control-dry-contact-relay--status)) |

## How to see them in emulation

Clear the flag in RAM after boot. These write PNGs to a directory you choose; keep it
out of the repo.

```bash
python3 tools/hmi_field_crawl.py --unhide 8 --out /tmp/hidden-debug
```

```bash
python3 tools/hmi_trace.py shot --keys PA11,PC9,PA11,PA8,PA8,PA8,PA8,PA8 --seed 0x2000c237=0:1 --reseed --out /tmp/energy.png
```

`hmi_field_crawl.py` walks Settings only, so use `--unhide 5` or `--unhide 6` there for
Energy and History. For Flart Record, seed its flag with `hmi_trace.py`, e.g.
`crawl --menu notice --seed 0x2000c317=0:1 --out DIR`.

## Ways to reach Debug on hardware

None of these have been tried.

1. **A patched factory image:** set flash byte `0x0800569b` to 0x00. The tab then sits
   after Basic in the Settings tabs. This means flashing a modified copy of the
   proprietary image, which changes its checksum and its update-path checks
   ([docs/43](43-firmware-update-bootloader.md)). It isn't recommended.
2. **A RAM write over SWD:** write 0x00 to `0x2000c267` on a running stock unit. It
   lasts until the next reboot.
3. **Our own firmware:** add the screen there if we want any of it (LED override,
   brightness, task timing). Nothing in the public firmware implements it today.
