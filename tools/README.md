# Reverse-engineering tools

Python scripts used to characterize the original `com` binary. All take the
firmware path as an argument and only read it (nothing is executed). Install
deps with `pip install capstone pyelftools`.

> **Run all analysis on the flat image, not the raw `.bin`.** The vendor `.bin`
> is a gap-stripped concatenation of non-contiguous flash regions, so its byte
> offsets are not true flash addresses (see `docs/01`). Convert the `.hex` first:
> `python3 hex2bin.py firmware.hex ceaa-07xx_vE_260214.bin` → use `ceaa-07xx_vE_260214.bin` everywhere.

| Script | Purpose |
|---|---|
| `hex2bin.py` | **Intel HEX → correctly-addressed flat image** (do this first) |
| `analyze.py` | size, entropy map (encryption/compression check), vector table, external IRQ count |
| `disasm.py`  | used-vs-default IRQ handlers, peripheral-address histogram |
| `trace.py`   | disassemble reset handler, PC-relative literal-pool extraction |
| `memmap.py`  | recover reset literals (SystemInit/startup), dump startup, hunt RAM symbols |
| `recurse.py` | recursive-descent function mapper → `symbols.csv`, `callgraph.txt` |
| `strtab.py`  | ordered string catalog + menu enum (`hmi_menu.h`) |
| `xref.py`    | string↔function xrefs, symbol names, Ghidra rename script |
| `emu.py`     | **Unicorn harness**: run firmware functions in a sandbox, capture UART TX, trace calls (`pip install unicorn`) |
| `gpio_map.py` | **GPIO/IO map**: auto-detect the StdPeriph GPIO helpers, resolve every pin's direction/mode + driver (`docs/16`) |
| `periph_map.py` | on-chip peripherals in use (UART/SPI/CAN/TIM/…) by base-address + bit-band scan (`docs/16`) |
| `disres.py` | resolving Thumb disassembler: annotates pc-relative literals + `(base+offset)` RAM targets + call targets (`docs/18`) |
| `arm_sim.py` | **GPIO-instrumented emulator** running our firmware AND the factory image through one API (set_input/get_output/run_reset, snapshot/restore, enable_systick) for behaviour tests (`docs/19`, `tests/test_arm_sim.py`, `make test-sim`) |
| `emu_acfirst.py` | AC-First window→DSP experiment: sweep the RTC, diff RAM to show the windows are evaluated ARM-side, not pushed (`docs/08`) |
| `emu_regrange.py` | drive a Modbus register-group read, dump reg→frame-offset (`docs/08` regs 64-89) |
| `emu_gpio_acfirst.py` | capture GPIO level-drive writes in vs out of the AC-First window → tests the "ARM toggles a relay directly" theory (`docs/14`) |
| `tft.py` | **graphic LCD model**: decodes the bit-banged 4-wire TFT stream (GPIOB PB12–15) unpacking 8 px/byte into the 240×160 monochrome panel image — models the panel both the factory image and our `lcd_tft.c` drive (`docs/28`) |
| `factory_hmi.py` | boot the **factory** image through its RTOS until the display task paints, read the screen, press the real keys to navigate its menus (`docs/28`) |
| `factory_hmi_app.py` | **the factory graphic HMI on screen**, driven by the real image executing in the emulator (`make factory-hmi`, `docs/28`) |
| `dongle_fw.py` | **dongle firmware analyzer** (ESP32-C3 / RISC-V): ESP-IDF image header, segments, app descriptor, RV32 disasm, baud + string xrefs (`docs/26`) |
| `lxp_pcap.py` | **dongle↔cloud capture dissector** (pure stdlib): pcap → Luxpower frames → EG4 device frames; shows which register windows the dongle polls, CRC-checked; `--per-pack` slices the IR 5000 per-battery bank (`docs/34` §2d) |
| `reg_ram_trace.py` | **dongle register → RAM source**: calls the factory IR/HR getters per register in the emulator, lists the RAM each reads and the transform (probe) — the Modbus end of a register trace; on the 18kPV image (`LXP_FACTORY_IMAGE=reference/FAAB-1Bxx_20240528_App.bin`) it attributes reads inside the bank serializer instead (`docs/wiring/ARM-UART5-dongle/provenance.md`) |
| `ocp_trip.py` | **What the 18kPV family's OCP trip count counts** ([docs/68](../docs/68-ocp-trip-counter.md)): `dsp` reads the trip pins, trip type, increments and fault limits from any FAAB or FCAA DSP image; `arm` runs a FAAB App's own code to show which register serves the count |
| `ir67_18k.py` | **18kPV IR 67 / IR 151 by firmware version**: runs any FAAB App's own IR serializer with seeded RAM and shows where the over-current count is served and what IR 67 reads per battery setup |
| `gridboss_ir_layout.py` | **GridBOSS input registers across firmware versions**: reads every diagnostics register of the IAAB-11, -13 and -16 images through the factory frame dispatcher, and matches the variables between images by the code that uses them (`docs/31` Q43, Q44) |
| `tag49_map.py` | **DSP `0x49` frame → RAM, two images side by side**: runs the ARM tag parser of the 12000XP (`sub_08025ab8`) and the 6000XP (`sub_0801fec4`) on a marker frame per tag and decodes every store back to its frame offset and width; with `reg_ram_trace.py --csv` dumps it names the IR served from each field (`docs/56`) |
| `dsp_tagdiff.py` | **DSP `0x49` tag builders, two images side by side** (docs/56 §5): lines up the tag-record builder of two Ghidra decompile dumps (`tools/ghidra/DecAll.java`) field by field and marks where the expression shape differs. `tools/ghidra/SetupF2803x.java` maps the 6000XP DSP's RAM; `dsp_hex2bin.py --byte-addressed --base 0x3e8000` converts its hex |
| `perpack_probe.py` | **Per-pack bank (IR 5000-5126) paging, all four models**: synthetic `0x4xx` CAN frames through each factory image's own parser, then reads through its own Modbus handlers; checks the pack number in register 26, the rotation past 4 packs, which reads turn the page, and how many packs are ever visible |
| `perpack_fields.py` | **What the per-pack words mean, from the sender's side** (docs/60): runs an EG4 battery's own `0x4xx` frame builder, passes the frames to each factory inverter image's parser and reads IR 5000-5029 back; also maps the battery's protection and alarm bits, and checks that each inverter builds the `0x405` poll |
| `parity6k.py` | **12000XP ↔ 6000XP ARM-parity checks** (6000XP lift rules, provenance.md): feeds the same DSP `0x49` frames (`classify`/`power`/`energy`) or BMS CAN frames (`can`) into both factory images and compares what each IR getter serves; each image gets its own DSP's tag-0 version byte; `--settings export|accouple|smartload` turns on the feed-in, AC-couple or Smart Load settings first, `port` runs the Smart Load engage controllers on random steps and checks them against the documented rules, `--dsp-sign` gives the 6000XP frame its DSP's sign for the Smart Load port power, and `can --limits` also runs the IR 81/82 current-limit ramp, for lithium brand `--brand B`; `legs PCAP` checks line vs per-leg sums in a real capture (`docs/56` §4) |
| `hmi_data_trace.py` | **factory Data-menu field map**: every Data-tab row (label, format code → unit/decimals, source RAM, transform), from the RAM tables + filler functions — the HMI end of an input-register trace |
| `hmi_trace.py` | **seed-and-render** on the factory HMI: seed RAM, drive the real menus by key path, save the screen (`shot`), or walk tabs/pages (`crawl`) — proves a register ⇄ on-screen field link |
| `dgus.py` | **18kPV DWIN LCD config decoder**: `vars` lists every display variable of a DGUS II `14_*.bin` (page, VP, x/y, digits, unit); `images` extracts the `32_*.icl` page backgrounds or `48_*.icl` icons (sparse slot table) (fixing DWIN's non-standard JPEG SOS); `touch` lists the `13_*.bin` touch entries (entry/toggle/key, VP, byte selector, digits) — the LCD end of an 18kPV register trace (`docs/49`) |
| `dwin_vp_trace.py` | **18kPV ARM → LCD VP map**: runs the factory DWIN shadow filler in the emulator and lists which RAM each VP is filled from + the transform (`--settings`, or VPs in `51xx`, uses the settings filler `sub_08035600`) — the middle hop of an 18kPV register trace (`docs/49`) |
| `trace18k.py` | **18kPV register trace, all three hops in one run**: for an IR/HR range, the serving RAM, every VP that carries the same RAM (seeded-byte proof), each VP's LCD display/touch fields, optionally emulated write limits (`--writes`; add `--defaults` to load the factory defaults first, since many limits are checked against neighbouring settings) and a label contact sheet (`--crops DIR`, scratch only) — the fan-out tool (`docs/49` §3) |
| `parallel_probe.py` | **12000XP parallel-system probe**: boots the factory image, configures standalone / master / slave over USART3 Modbus, feeds the USART2 tag-7 parallel record, and prints IR 113, the battery registers a slave copies from the master, and the widened HR 101/102/176/177 limits; `sync` / `overwrite` exercise the settings-sync adopt path (`docs/52` §5-§6) |
| `dsp_hex2bin.py` | **TI C2000 DSP hex → flat LE word binary** for the CEAA-xx09 record layout (runs of ≤ 24 records, 16 words each, high byte first; `--byte-addressed` for the 6000XP CCAA layout), for Ghidra's C28x module (`docs/52` appendix). The output stays private |
| `emu18k_power.py` | **18kPV power/energy/state probes**: which power registers `sub_08011850` serves for each IR 0 code (`publish`), which energy counters `sub_0800e0e4` runs for each code (`gates`), the Egen / Eload / Etouser steps and their gates (`steps`), and IR 114 (the LCD home load, VP `504D`) vs IR 170 for each load branch (`load`). Read-only, emulated (IR 0, 28-59, 121-126, 153-235 18kPV sections) |
| `accouple18k.py` | **18kPV AC-couple charge flag**: runs the ARM's start/end evaluator over HR 179 bit 11 and SOC, and prints the flag and the config-frame byte that carries it to the DSP (gates IR 0 = `0x60`) |
| `ghidra/EmuState18k.java` | **18kPV DSP state machine (IR 0)**: runs every per-state handler with random condition flags in Ghidra's C28x emulator and prints which conditions held on each state change |
| `write6k.py` | **6000XP holding-register write check**: func-06 writes through the factory write handler `sub_08036524` from a fully booted RAM; maps each HR's accepted values (ranges, byte-wise checks, packed flags), `--after=REG=VAL` writes a partner first, `--field=LO:N` scans one bit field, `--value=V` shows one write's stores. `--jobs=N` `--18kpv` runs the same profile on the 18kPV image (write handler `sub_0801c704`, booted as `trace18k.py` does, factory defaults loaded unless `--no-defaults`) |
| `dsppush6k.py` | **6000XP HR → DSP config push, black-box**: writes a value through `write6k.py`'s booted snapshot, then fills every ARM → DSP config block 0-15 with the factory filler `sub_08020a50` and compares two values byte for byte (`REG:MASK` flips bits from boot, `REG=A,B` compares two words, `--lengths` shows each block's extent). The DSP half of the [never-used rule](../docs/wiring/ARM-UART5-dongle/provenance.md#never-used-fields-owner-decision-2026-12) |
| `dsppush18k.py` | **18kPV HR → DSP config push, black-box**: the same method on the 18kPV's own frame (header `0x43`, filler `sub_08023064`, fixed buffer `0x2000922c`, blocks 0-7), from `write6k.py`'s `Writer18k` snapshot. Same arguments as `dsppush6k.py` |
| `settings18k.py` | **18kPV, what the settings do**: `arm` runs the App's own scheduler code (lead-acid temperature limits HR 106-109, half-hour marks HR 126-131, forced-discharge stop HR 202, peak shaving HR 206-219 and 232); `dsp` feeds the App's settings frames to the DSP's parser and runs its Q(V) curve, HR 92-97 and frequency derating. `dsp` needs `dsp_emu.py`'s Ghidra project ([docs/70](../docs/70-18kpv-settings-traced.md)) |
| `dsp_table600.py` | **IR 600-899 on the 12000XP and 6000XP**: which DSP variable lands in which word, the frames through the App to a Modbus read, the exit-reason bits, and HR 600 ([docs/73](../docs/73-dsp-debug-table.md)). Needs a Ghidra project (`DSP_PROJECT`) |
| `regs18k2a.py` | **18kPV App 0x2A**: write ranges and defaults of the registers that newer Apps added, and runs of windows 2 and 3, the weekly schedule, quick charge, the self-test, the offline timeout and the first-start date ([docs/75](../docs/75-18kpv-newer-registers.md)). Needs `REGVER_DIR` |
| `behave18k.py` | **18kPV, what the DSP and App do with settings that no screen shows**: function switches, export PV only, volt-watt and reactive power curves, trip time unit, generator test run ([docs/76](../docs/76-raising-confidence.md)). Needs `REGVER_DIR`, `DSP_1C` and `DSP_2B` |
| `words18k.py` | **18kPV status words, more of them**: run trace, reactive power, the grid self-test, IR 13 and IR 148 codes, and the self-test values of App 0x2A ([docs/76](../docs/76-raising-confidence.md)). The same variables |
| `gridboss_behave.py` | **GridBOSS App 0x13, 0x14 and 0x16**: relays and their opening reasons, over-current trips, grid protection, busbar check, generator start and warm-up, inherited settings ([docs/76](../docs/76-raising-confidence.md)). Needs `GRIDBOSS_IMAGES` or image paths |
| `status18k.py` | **18kPV status words**: `arm` runs the App code behind IR 6, 13, 77, 105 and 185, `dsp` the DSP's state handlers with random flags to find what goes with each IR 6 code, `grid` the reason codes of IR 148 on DSP 0x2B ([docs/74](../docs/74-18kpv-status-words.md)). `dsp` and `grid` need a Ghidra project (`DSP_PROJECT`) |
| `statusxp.py` | **12000XP and 6000XP status words**: runs the App and, with `--dsp`, the DSP code that sets the bits of IR 14, 90, 91, 125, 126, 174, 210, 564-567 and 598/583, and compares with [docs/71](../docs/71-xp-status-words.md). The DSP part needs a Ghidra project (`DSP_PROJECT`), as `dsp_emu.py` |
| `batt_status_words.py` | **Battery status words**: `map` shows which battery byte lands in which IR on each inverter, `bits` one byte bit by bit, `rs485` the RS485 replies, and `pack` runs the battery images' own frame builders ([docs/72](../docs/72-battery-status-words.md)) |
| `settings18k_more.py` | **18kPV, more settings**: `arm` runs AC couple's start and stop (HR 220-223), the power percentages sent to the DSP (HR 64-66, 74, 82), the fan test (HR 170 bit 3) and the warning filter (HR 226 bit 3); `dsp` runs the power limits, the soft-start ramp (HR 63) and the voltage average (HR 41) on the DSP. Setup as `settings18k.py` |
| `genlimit18k.py` | **18kPV HR 177 over-limit check**: bisects the generator power at which `sub_08012fec` trips for a given HR 177, which gives the register's unit (100 W per count) without the LCD; `--time` counts the calls until the warning sets and clears |
| `genlimit_xp.py` | **12000XP / 6000XP HR 177 consumers**: runs the factory ARM with a generator at a chosen power, lists every instruction that reads HR 177 or the generator power, and watches IR 60-63; shows the XPs have no such check |
| `ghidra/EmuGenLimit.java` | **12000XP / 6000XP DSP, HR 177**: runs the DSP's own block-3 parser, AC-charge cap and Generator Boost controller in Ghidra's C28x emulator and prints the resulting powers (setup: docs/56) |
| `afci6k.py` | **6000XP AFCI**: runs the factory image against a fake AFCI board and prints IR 140-152, the warning word and the LCD code at each step |
| `ghidra/EmuAcFirst.java` | **12000XP / 6000XP DSP, AC First**: runs the state choosers, battery power command and inverter output allowance, with hybrid mode and the HR 75/201 stop on and off; can also replay `acfirst_hybrid.py` frames and search random settings (setup: docs/56) |
| `acfirst_hybrid.py` | **12000XP / 6000XP, hybrid mode against the grid selector**: tries to turn HR 110 bit 10 on by Modbus on each selector, and prints the frame the ARM then sends the DSP in an AC First window |
| `acfirst_stop.py` | **12000XP / 6000XP, HR 75 and HR 201**: runs the AC First evaluator over clock, SOC and voltage, and prints the flags sent to the DSP |
| `seglcd.py` | **HT1621-class segment-LCD model**: rebuilds the panel RAM from the GPIO pin writes (CS/WR/DATA) the 6000XP firmware bit-bangs; used by `seg6k.py` |
| `seg6k.py` | **6000XP segment-LCD emulation**: boots the `ccaa-xx12xx` App (VTOR `0x08005000`), decodes the panel into the manual's LCD areas, and traces registers to it. `show` cycles the pages, `trace ir A B` seeds each register's RAM and reports the area/page and scale that follow, and `settings` walks the numbered settings with the keys, and `codes` reads the fault and warning code field bit by bit. `capacity` boots lead-acid and reads setting 03 for every HR 0 bits 10-14 index (50 × (n + 1) Ah; 31 = custom, which shows HR 147). `info` dumps the home screen's information pages (firmware, model, serial, parallel, date, time, state). `settings --auto [--lead-acid]` seeds every served HR byte each settings view reads and reports the views that change; it boots with the access nibble at 2, which opens settings 26-29, 31 and 32, and `--lead-acid` adds 07 and 08. `icons units` calls the area/unit drawer (`sub_0800582e`) for every area and unit code and prints the icon bits it lights; `icons` flips each bit of every register-served byte the home screen reads and reports the icons that turn on or off, page by page. `--jobs=N` runs in parallel |
| `gridboss_regs.py` | GridBOSS (`IAAB`): `map` gives each holding or input register's RAM address, `users` every place that reads a holding register's RAM, `ptrs` every pointer taken into the settings block. Behind the used-or-inherited split in [docs/62](../docs/62-gridboss-iaab.md). Works on IAAB-16 and IAAB-13 |
| `dongle_fields.py` | collects the `## Fields` and per-model tables of every topic file in `docs/wiring/ARM-UART5-dongle/` into the generated [`fields.md`](../docs/wiring/ARM-UART5-dongle/fields.md) (one row per field: name, unit, scale, decimals, traced, confidence, source, plus each model's HR write tranche from [`write-order.md`](../docs/wiring/ARM-UART5-dongle/write-order.md)); GridBOSS sections and `GB-*.md` files go to a separate [`fields-gridboss.md`](../docs/wiring/ARM-UART5-dongle/fields-gridboss.md), which also lists the served registers not documented yet; `--check` fails if either table is stale, a file breaks the layout, or two files claim the same GridBOSS register |
| `regver.py` | **any register across firmware versions**: matches the variables of two versions of an App by the code that uses them, then runs both register codes on the same random RAM, or writes every value to every setting of both. All models. Needs Ghidra dumps of both images ([docs/69](../docs/69-registers-by-firmware.md)) |
| `dongle_data.py` | builds the dongle register tables from [`data/`](../docs/wiring/ARM-UART5-dongle/data/README.md): the tables inside the topic files, and [`generated/`](../docs/wiring/ARM-UART5-dongle/generated/by-register.md) with a JSON file for lxp-esphome. `--check` compares the data with every table, `--esphome DIR` with an lxp-esphome checkout. `make dongle-docs` runs it with `dongle_fields.py`. Needs PyYAML |
| `dongle_confidence.py` | prints a compact emoji table of every IR/HR field's confidence, one column per inverter (12000XP, 18kPV, 6000XP, XR 60), read from the generated [`fields.md`](../docs/wiring/ARM-UART5-dongle/fields.md), plus totals: ✅ very high · 🟢 high · 🟡 medium · 🔴 low · ⚠️ conflict · ⚪ not yet assessed · blank = n/a (never served by the factory image), a lone · = another meaning on that model; `-o FILE` writes it out |
| `hr_write_order.py` | cross-register HR write rules on all four factory images (`--model 12k`, `18k`, `6k`, `xr`) (emulated func-06 handler): `scan` lists, per register, the other registers its write handler reads and the ones a write rewrites; `seq` profiles a register's accepted values after a write sequence; `bits` / `bitfx` find bit gates and bit side-effects. Findings in [`write-order.md`](../docs/wiring/ARM-UART5-dongle/write-order.md) |
| `dsp_emu.py`, `ghidra/EmuServer.java` | **call functions of a C28x DSP image from Python**, in Ghidra's p-code emulator over a local socket: read and write RAM, call a function, hook one, snapshot and restore. CPU and RAM only. Needs a Ghidra project (docs/56) and `ghidra/c28x-module-fixes.patch` |
| `xr60_dsp.py` | **XR 60, ARM and DSP run together**: `telemetry` maps DSP variables to input registers, `settings [HR...]` maps holding registers to DSP variables |
| `xr60_behave.py` | **XR 60, what the DSP does with the settings**: trip times, connect window, reactive-power and Volt-Watt / Freq-Watt curves, soft start, feature switches, fault thresholds. Also filter times, enables and peak shaving, and the DSP status words behind IR 21, 113, 121, 122 and 147. Ten groups, run in parallel. Results in [docs/61](../docs/61-xr60-dsp-emulator.md) [docs/63](../docs/63-xr60-settings-traced.md) and [docs/64](../docs/64-xr60-input-registers-traced.md) |
| `hr_write_timing.py` | when the effects of a dongle HR write can be read: boots each factory image with its RTOS running, injects a write, re-reads every HR over thousands of SysTicks against a no-write control, and times the config-flash save. Findings in [`write-order.md`](../docs/wiring/ARM-UART5-dongle/write-order.md#timing--when-the-new-values-can-be-read) |

Dynamic analysis example (validate + call a function):

```bash
python3 emu.py ../reference/ceaa-07xx_vE_260214.bin --selftest          # in-firmware CRC == 0x4B37
python3 emu.py ../reference/ceaa-07xx_vE_260214.bin --call 0x08001482   # run a handler, capture TX
```

Example:

```bash
python3 hex2bin.py firmware.hex ceaa-07xx_vE_260214.bin
python3 recurse.py ceaa-07xx_vE_260214.bin --out ../reference
```

## Recommended next tooling (not yet added)

- **Ghidra** project with the STM32F103 memory map + SVD-derived peripheral
  labels, as the shared RE workspace. A headless Ghidra script can auto-apply
  the recovered string xrefs to name functions.
- **Recursive-descent disassembler** pass (follow calls/branches from Reset)
  to separate code from the font/data tables, instead of the linear sweep the
  current scripts use.
- A **symbol map** (`symbols.csv`: address, name, notes) built up as functions
  are identified, consumed by both Ghidra and the docs.
