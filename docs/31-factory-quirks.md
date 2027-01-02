# Factory firmware quirks & bugs

A running catalogue of **unexpected behaviours** found in the factory (stock)
firmware images while reverse-engineering and building the harness — things that
deviate from the published protocol (the EG4 Modbus doc, the standard "CAN bus
battery" family) or from plain common sense.

Why track them separately:

- When our open-source firmware must match the factory as an oracle (the common
  harness tests, `docs/19`), a quirk is a decision point: **replicate** it (to
  stay bug-compatible with existing tooling) or **fix** it (and accept the test
  divergence). Each entry records which we chose and why.
- Some are genuine bugs worth reporting upstream; others are harmless oddities
  or preset-specific behaviour. Either way, writing them down keeps us from
  "rediscovering" the same surprise later.

Most are found empirically: inject a known input through the harness
(`tests/arm_sim_can.py`, `tests/arm_sim_modbus.py`), run the factory image, and
read back what it produced — see each entry's *How found*.

**Status legend:** `confirmed` (reproduced), `suspected` (one observation),
`fixed-upstream` (vendor addressed it in a later build).

---

## Q1 — `0x355` high-res SOC lands in the max-cell-voltage register

> **Corrected 2026-12: not a quirk with an EG4 battery.** `BATT_IN280-Z03T13`, run live, sends its highest cell in mV in these bytes, so IR 101 is
> right ([docs/86](86-live-battery-firmware.md)). Only a battery that sends a finer SOC there gives the odd value below.

- **Area:** battery CAN → Modbus (`docs/20`)
- **Observed:** CAN frame `0x355` byte `[4:5]` (high-resolution SOC, ×0.01 %) is
  copied into Modbus input register **101 `MaxCellVolt_BMS`** (0.001 V). With
  SOC = 77 % the register reads `7700` — i.e. a **7.7 V cell**, which is
  physically impossible for LFP.
- **Expected:** `MaxCellVolt_BMS` should carry the pack's maximum cell voltage
  (a per-cell measurement, ~3.2–3.6 V → `3200`–`3600`). The high-res SOC belongs
  with the other SOC fields, not in a cell-voltage register.
- **Root cause (confirmed):** the real max-cell-voltage source — the extended
  cell frame **`0x373`** (min/max cell voltage & temperature) — is **never wired
  to IR 101** on this image. Injecting `0x373` with realistic values changes no
  register, and the whole extended `0x370–0x381` / `0x311–0x321` range is received
  but published to no register at all (the inverter aggregates to one logical
  pack — see [`docs/34`](34-multi-battery-can.md)). With that slot left unfed, the
  `0x355` high-res SOC word bleeds into it instead of the cell voltage. So it is
  the "source frame never wired up, slot reused by a field/offset mix-up" case,
  not a simple typo in an otherwise-correct handler.
- **Our firmware:** does **not** reproduce it — we leave IR 101 alone rather than
  publish a bogus cell voltage. So the common telemetry test does not assert
  IR 101.
- **How found:** `CanBattery.send_soc_soh(77, 96)` then read IR 101 off the
  factory image → `7700` (= SOC×100). Baseline (no frame) reads `0`.
- **Status:** confirmed. **Test (T11c):** the factory reproduces it in
  [`test_arm_sim_factory_only.py`](../tests/test_arm_sim_factory_only.py)
  `test_bms_frame_misfiling_quirks_q1_q2` (IR 101 = 7700); ours does not
  ([`test_arm_sim_self_only.py`](../tests/test_arm_sim_self_only.py)
  `test_bms_frame_misfiling_quirks_not_reproduced`, IR 101 = 0).

## Q2 — the `0x359` `"PN"` marker lands in the battery-capacity register

> **Corrected 2026-12: not a quirk with an EG4 battery.** `BATT_IN280-Z03T13` sends its capacity in Ah in these bytes, so IR 97 is right
> ([docs/86](86-live-battery-firmware.md)). Only a battery that sends `"PN"` there gives the odd value below.

- **Area:** battery CAN → Modbus (`docs/20`)
- **Observed:** CAN frame `0x359` carries a fixed two-byte ASCII marker `"PN"`
  at byte `[5:6]` (standard "CAN bus battery" layout). The factory stores those
  bytes into Modbus input register **97 `BatCapacity`** (Ah): it reads `0x4E50`
  = **20048 Ah**.
- **Expected:** `BatCapacity` should be the pack capacity in Ah (tens to low
  hundreds). The `"PN"` bytes are a frame marker, not data, and should not be
  stored as capacity.
- **Our firmware:** does not reproduce it (we do not publish IR 97 from CAN).
- **How found:** inject `0x359` with bytes `… 'P' 'N' …`; read IR 97 off the
  factory → `0x4E50`. (The adjacent byte `[4]` = module count → IR 96
  `BatParallelNum` is handled correctly, so this is specifically the marker.)
- **Status:** confirmed. **Test (T11c):** same pair as Q1 —
  `test_bms_frame_misfiling_quirks_q1_q2` asserts the factory's IR 97 = 0x4E50
  (20048) while IR 96 module count is correct; `..._not_reproduced` asserts ours
  leaves IR 97 = 0 and still publishes IR 96.

## Q3 — `0x35A` alarms are received but never surface on Modbus

- **Area:** battery CAN → Modbus (`docs/20`)
- **Observed:** CAN frame `0x35A` (the second protection/alarm set) is received
  and staged in RAM, but its contents reach **no** Modbus input register. A full
  sweep of all 160 input registers shows zero change when only `0x35A` is
  injected — whereas `0x359` populates the fault/warn registers (IR 99/100) as
  expected.
- **Expected:** if `0x35A` is part of the active alarm contract, its bits should
  surface somewhere readable (e.g. the fault/warning bitfields). Either it is
  unused in the `P07-LUX` preset (then receiving/staging it is dead work) or a
  publish step is missing.
- **Our firmware:** consumes `0x359` only; `0x35A` is intentionally not decoded
  (would be unpublished dead code). Noted so a future contract change is a
  deliberate choice, not an oversight.
- **How found:** inject only `0x35A` with distinctive words; read all input
  registers (groups 0-39/40-79/80-119/120-159) off the factory → no change.
  Confirmed the bytes *are* in RAM (staging), so it is received, not dropped.
- **Status:** confirmed (for this image / `P07-LUX` preset). **Test (T11c):** the
  factory side [`test_arm_sim_factory_only.py`](../tests/test_arm_sim_factory_only.py)
  `test_bms_alarm_b_reaches_no_register_q3` (inject only 0x35A → no IR 81-106 moves);
  ours [`test_arm_sim_self_only.py`](../tests/test_arm_sim_self_only.py)
  `test_bms_alarm_b_not_decoded`.

## Q4 — `0x356` battery current may reach IR 98 with a 10× unit mismatch

- **Area:** battery CAN → Modbus (`docs/20`, `docs/wiring/ARM-UART5-dongle/topics/bms.md`)
- **Observed:** the dongle Modbus spec calls IR 98 `BatCurrent_BMS` **0.01 A**
  (and IR 81/82 max charge/discharge current likewise 0.01 A), but the
  battery-firmware frame map ([`include/inv/bms_can_map.h`](../include/inv/bms_can_map.h),
  a byte-exact read of the pack's `0x356` builder) records the current field as
  **0.1 A**. Both firmwares forward the raw `0x356` value to IR 98 **1:1** (ours
  in `src/main.c`; the factory, per the `test_can_battery_telemetry_reaches_modbus`
  assertion that `IR 98 == raw`). If the map's 0.1 A unit is right, every current
  the dongle reads is then **10× low** against the register's declared 0.01 A.
- **Expected:** one consistent unit end to end — the pack's wire unit and the
  register's declared unit agree, or the inverter rescales between them.
- **Resolved (2026-12): 0.1 A.** All three inverters pass the pack's 0.1 A value on unscaled, the 18kPV LCD shows that same value
  as 0.1 A, and the PDF's 0.01 A is wrong for IR 81/82 in the same table too
  ([IR 98 is 0.1 A](wiring/ARM-UART5-dongle/topics/bms.md#ir-98-is-01-a)). So the PDF's label is the mistake, not the
  value. A real-unit reading under load is still missing.
- **Our firmware:** matches the factory (1:1 forward); no rescale needed.
- **How found:** cross-checking the Modbus PDF (IR 98 = 0.01 A) against
  `bms_can_map.h` (0x356 current = 0.1 A) while sweeping the BMS block.
- **Status:** a documentation error in the Modbus PDF. **Test (T11c):** no new test — this is a unit-label
  question, not a value bug. The **1:1 pass-through** both images perform (IR 98 =
  raw 0x356 current) is already locked for both by
  [`test_arm_sim.py`](../tests/test_arm_sim.py)
  `test_can_battery_telemetry_reaches_modbus`; no scale is asserted.

## Q5 — `OptimalChg_DisChg` (HR 126-131) is defined but never evaluated

> ⚠️ **Corrected 2026-12: the table is not dormant.** On ceaa-07xx, mark 1 allows AC charging in its half hour while HR 120 bits 1-3 aren't 0;
> marks 2 and 3 do nothing ([docs/76](76-raising-confidence.md), App `08034590`). The gate is those bits, not bit 0 as assumed below. The runs below
> probably had them at 0, where the function returns before it reads the table. The 18kPV acts on marks 1, 2 and 3
> ([ac-charge](wiring/ARM-UART5-dongle/topics/ac-charge.md)). The rest of this entry is the original text.

- **Area:** dongle Modbus / scheduler (`docs/25`, `docs/wiring/ARM-UART5-dongle/topics/ac-charge.md`)
- **Observed:** the 48-slot × 2-bit half-hour charge/discharge table is fully
  writable and reads back (stored at RAM `0x2000D814`, next to the RTC), and the
  spec gates it behind `stSysEnable.HalfHourACChrStartEn` (HR 120 bit 0). But the
  ceaa-07xx image **never acts on it**: nothing compares the current half-hour
  slot against the clock, nothing drives charge/discharge from a slot mark.
- **Expected:** with the gate enabled, the current slot's mark (1 charge /
  2 discharge) should influence behaviour — as the spec's "charge and discharge
  mark" wording implies.
- **Root cause (confirmed dormant):** the only code touching the `0x2000D814`
  block is the config clear/init (`sub_080147ac`), the Modbus **getter**
  (`sub_0801d48c`, `0x03` read path) and **setter** (`sub_0801f596`, `0x06`/`0x10`
  write path). No evaluator reads it. A `UC_HOOK_MEM_READ` over the block sees
  zero reads during a long run except when a dongle `0x03` of HR 126-131 runs the
  getter. Writing the table moves no DSP config-push byte, and the DSP does not
  evaluate time windows anyway ([`docs/wiring/ARM-USART3-DSP/clock.md`](wiring/ARM-USART3-DSP/clock.md)).
  So the feature is present in the register map but inert in this firmware — the
  same "defined but dormant" pattern as the per-pack range (IR 5000-5126).
- **Our firmware:** keeps a tested pure evaluator (`optchg_slot_mode()`,
  `tests/test_optchg.c`) but deliberately does **not** wire it into the loop, to
  stay behaviour-compatible with the dormant factory. The only shared black-box
  contract is the store/read-back round-trip
  (`test_modbus_optchg_table_roundtrip`).
- **How found:** writing HR 126-131 over the dongle (writable, reads back),
  then a full-RAM and DSP-config differential across an in-slot vs out-of-slot
  clock sweep (gate on) — nothing moved — plus static tracing of every
  `0x2000D814` reference and a runtime read-hook.
- **Status:** ❌ wrong as first written; see the correction at the top.

---

## Q6 — holding-register range checks enforce only one bound on some registers

- **Area:** dongle Modbus write validation (`docs/39` T04,
  `docs/wiring/ARM-UART5-dongle/topics/battery-setup.md`, `topics/discharge-limits.md`)
- **Observed:** a holding-register write is range-checked, and an out-of-range
  value is **rejected** (Modbus exception `3` ILLEGAL_VALUE, value not stored —
  confirmed for HR 15/20/66, which reject above their max). But a few registers
  enforce only the **lower** bound:
  - **HR 101 `ChargeCurr`** (spec `0-140`): a write of `141` is **accepted and
    stored** (echo), and the cold default reads `250` — both above the spec max.
  - **HR 105 `EOD`** (spec `10-90`): `9` is rejected (exc 3), but `91` is
    **accepted and stored**. Lower bound enforced, upper bound not.
- **Expected:** the published ranges are two-sided; a value above the max should
  be rejected (or clamped) like one below the min.
- **Evidence:** fresh-boot-per-value dongle write probe (the harness RX state
  degrades after a rejected write, so each value is probed on a fresh boot),
  classifying the reply (echo vs exception + code) and the read-back
  (`tests/settings_contract.py`, image `ceaa-07xx_vE_260214.bin`). Static isolation of the
  per-register validator was not achieved (the symbol map's regeneration merged
  it), so this is a dynamic finding.
- **Our firmware:** **replicated for parity** — `settings_validate()`
  (`src/settings/settings_validate.c`) uses `NO_MAX` for HR 101/105 so the common
  test (`tests/test_settings_validate.py`) is green on both images. A stricter OSS
  validation enforcing the documented upper bound is a reasonable **fix
  candidate** — still-to-decide; flip the table entry and the vector if we take it.
- **Status:** confirmed (for this image).

## Q7 — HR 22 `StartPVVolt` is not writable on this image (exception 2)

- **Area:** dongle Modbus write validation (`docs/wiring/ARM-UART5-dongle/topics/pv.md`)
- **Observed:** a func-`0x06` write to **HR 22** (documented `StartPVVolt`,
  `900-5000`) returns **exception `2` (ILLEGAL_ADDRESS)** regardless of the value
  (tried in-range `2500` and out-of-range `899`), and a read of HR 22 returns
  `65`, not a `900-5000` voltage. So on `ceaa-07xx_vE_260214.bin` HR 22 behaves as an
  **unimplemented / remapped** address, not the documented PV-start-voltage.
- **Expected:** a documented, writable holding register.
- **Evidence:** fresh-boot dongle write/read probe (`tests/settings_contract.py`).
  Could be variant/image-specific (probed on the committed ceaa-07xx image; the
  register may live elsewhere or be gated on another revision).
- **Our firmware:** ours implements HR 22 in its register map, so ours would
  **accept** an in-range write where the factory rejects it — a deliberate
  divergence, **not** asserted in the common write-semantics test. Needs more RE
  (is HR 22 remapped, or write-gated behind a mode?) before we match or fix.
- **Status:** suspected (one image, func-06 only; func-16 and other images untried).

## Q8 — HR 21 (`FuncEn`) does not read back verbatim; the factory OR-s a capability bit

- **Area:** dongle Modbus settings (`docs/23`, `docs/wiring/ARM-UART5-dongle/`)
- **Observed:** write `FuncEn = 0x0136` (310) over the dongle and read it back and
  the factory returns `0x0336` (822) — the stored value **OR-ed with `0x200`**
  (bit 9). The stored record byte is exactly what was written (`+0x13` in slot 0);
  only the *read* is a merge.
- **Interpretation:** `FuncEn` is a bitmask and the factory reports it with a
  firmware-forced capability/enable bit set regardless of what was stored, so the
  Modbus read reflects the *effective* mask, not the stored one. Not a storage bug
  — a read-side merge.
- **Our firmware:** stores and reads `FuncEn` verbatim (no forced bit), so a
  straight write/read round-trips. The cross-image persistence oracle therefore
  checks `(got & written) == written` for HR 21 (our bits must all survive) rather
  than exact equality (`tests/test_persist_crossimage.py`, `READ_OR_MASK`).
- **How found:** the full-table cross-image round-trip (task T03): every other
  pinned register read back verbatim; HR 21 came back with the extra bit.
- **Status:** confirmed (ceaa-07xx). Which bit-9 function it advertises is not yet
  named.
- **Resolved (2026-12, [function-switches](wiring/ARM-UART5-dongle/topics/function-switches.md)):** it is
  not a read-side merge. The getter returns the stored word unchanged; bit 9 is
  `SetToStandby`, the panel's `Normal/Standby` (rendered: 0 `Standby`, 1 `Normal`).
  The boot sanitiser `sub_08013808`, run after the config loader, sets bit 9
  whenever it is 0. The persistence test reads after a cold boot, so it always sees
  bit 9 set. Practical effect: **Standby set over Modbus or on the panel does not
  survive a reboot.** The same sanitiser clears bits 10 and 11 when both are set.
  Our firmware does not replicate the sanitiser yet, a parity gap (the test's
  `READ_OR_MASK` tolerates it).

## Q9 — HR 112 (`SetSystemType`) rejects value 2 (slave) in a black-box write

- **Area:** dongle Modbus settings (`docs/23`)
- **Observed:** a dongle `0x06` write of `SetSystemType = 2` (1-ph parallel
  **slave**) draws **no echo** — the factory rejects it — while `= 1` (master) is
  accepted and stored (`+0x1b`, slot 0). The register is otherwise writable.
- **Interpretation:** selecting slave is gated on a parallel-system precondition
  (a master/phase/ID must be configured first), so a bare write is refused. This
  is the same "gated write" class docs/23 notes for ~47 other registers.
- **Our firmware:** has no such validation yet (accepts any value); range/precondition
  checks are task T04. The persistence oracle writes `= 1` (the accepted value).
- **How found:** nudging the T03 test value to 2 drew no echo; 1 round-tripped.
- **Status:** confirmed (ceaa-07xx, black-box). The exact precondition is unpinned.

---

## Q10 — the DSP's `0x49` telemetry is built but not received by the ARM on USART3

- **Area:** ARM↔DSP link (`docs/wiring/ARM-USART3-DSP/telemetry-0x49.md`, T09)
- **Observed:** the DSP builds a `0x49` ('I') type-1 telemetry frame and writes it
  to its SCI-B TXBUF (builder `FUN_0009DD14` → `FUN_0009D358`), the return wire of
  the ARM→DSP config push. But the ARM's **USART3 RX** (ISR `sub_0801c774` → drain
  `sub_0801c6e0` → byte handler `sub_0801c3e6`, buffer `0x20007490`) is a
  Modbus-slave + bootloader **demux**: it accepts only func `03/04/06/10` and
  `21/22/23` after an address match, and **resets the assembler on anything else**,
  so a `0x49`/type-1 frame never assembles. The ARM's own `0x49` telemetry is the
  **safety CPU's** frame on **USART2** (`cmp #0x49` in `sub_0801c808`, parser over
  buffer `0x20009048`), a different ISR entirely.
- **Expectation:** the symmetric "config out / telemetry back on the same wire"
  reading (earlier `telemetry-0x49.md`) implied the ARM parses the DSP's `0x49`
  on USART3. It does not.
- **Evidence:** App vector table + `tools/disres.py` on `ceaa-07xx_vE_260214.bin`
  (`sub_0801c3e6` dispatch; `sub_0801c808` SOF test); dynamic oracle
  `tests/test_dsp_rx.py` (the real byte handler drops a `0x49` SOF, assembles
  Modbus/bootloader). Static + dynamic.
- **Interpretation:** either the DSP's SCI-B `0x49` is not wired to USART3 RX in
  hardware, or it is delivered and silently dropped. Either way it is not an ARM
  telemetry source; the ARM relies on the USART2 safety-CPU telemetry.
- **Our firmware:** faithfully reimplements the USART3 RX as the demux
  (`inv_dsp_rx_classify`, `src/dsp/dsp_rx.c`); it does not attempt to parse a
  `0x49` on USART3. No behavioural change needed — this is a corrected
  understanding, not a bug to fix.
- **Verdict:** replicate (the demux is the real behaviour); the "DSP 0x49 on
  SCI-B goes nowhere on the ARM" leg is **still-to-decide** pending a hardware
  schematic / capture of the SCI-B return line.

---

## Not quirks (recorded so we don't re-flag them)

These surprised us at first but are defensible factory behaviour; our firmware
matches them deliberately:

- **`0x356` voltage → IR 4 is rounded**, not truncated (0.01 V → 0.1 V,
  round-half-up: `5325` → `533`). We round to match.
- **`0x351` charge-voltage limit → IR 83 is clamped** to a cell-count-derived
  maximum (~57.4 V on this pack) before publishing. Reasonable safety behaviour;
  we currently publish the pack's value as-is and test below the clamp.

---

## OSS behaviour decisions — identity & command registers (T12)

Not factory quirks; these are **our** firmware's chosen behaviour for the
identity/command registers (docs/39 T12), recorded so they are deliberate:

- **W008 (FW-version mismatch) — RESOLVED to a model-IDENTITY compare (T02b).** The
  earlier T12 note ("leave W008 clear until a remote DSP *version* is received")
  was based on the wrong model. Once the USART2 wire ran (T02), the real mechanism
  was pinned ([`identity`](wiring/ARM-UART5-dongle/topics/identity.md)): the
  classifier (`sub_0801a93a`) case-insensitively compares the **peer identity** the
  safety CPU relays (tag-0 frame `+0x15..+0x18` → bank `+3..6`) against the model
  code **"ceaa"**, setting the "version-OK" health bit `0x2000d890` **bit 10** only
  on a match. Proven both directions on the factory (match → bit 10 set, mismatch →
  clear; `test_usart2_identity_drives_version_health_bit`). **Ours implements this**
  (`src/safety/safety_cpu.c`, `inv_fw_ident_matches` vs `inv_variant()->model_code`):
  W008 (`INV_LOCAL_WARN_W008`) is raised while the relayed identity has not matched
  and **latched** clear once it does — mirroring the factory's latched health bit (a
  later mismatch does not re-raise it; the peer identity is constant per boot, so the
  latch is never observable mid-run). **Open (T06b-adjacent):** in the bare harness
  the health bit does not surface as a WarningCode bit at `STATE+0x9c`, so the factory's
  gating of that bit into the Modbus WarningCode is unconfirmed; ours surfaces W008 in
  the WarningCode per spec (`WARN_FW_VERSION_MISMATCH`), which may differ from the
  factory in states where it suppresses the warning.
- **HR 9/10 versions.** Ours reports its own build versions as read-back
  (`OSS_ARM_COMMS_VER` → HR 9 high, `OSS_FW_VERSION_CODE` → HR 10 high; HR 9 low =
  0 redundant CPU). **HR 10 low (DSP version) is now live**: refreshed each loop from
  the relayed safety-bank byte `bank+2`, proven to reach HR 10 over Modbus on the
  factory (`test_usart2_dsp_version_reaches_hr10_low`). Read-only — a write draws
  exception (T04).
- **Request-SN checking (HR 2-6).** Ours runs with **`check_sn = false`**: it does
  **not** reject a dongle frame whose 10-byte SN differs from ours; the SN is
  echoed, not matched. Rationale: maximise interop with monitoring tools that do
  not know the unit's SN. (What the *factory* replies to a wrong SN — silence vs
  an exception — is **not observable in this harness**: the factory answers the
  harness on USART3 (`ModbusDsp`), while the request-SN check, if any, sits on the
  **dongle UART5** slave task, which the sim does not schedule — a separate
  factory-dongle harness, **not** the T02 USART2 work, which is done. The factory's
  provisioned SN in the sim is also not its real one. Open; see identity.)
- **HR 11 ResetSetting is one-shot.** Ours applies each set bit as an action and
  reads the register back as 0 (never stored) — `src/state/command.c`,
  dispatching: bit 0 → clear energy/runtime counters, bit 7 → `SCB->AIRCR`
  SYSRESETREQ reboot (the factory's mechanism, confirmed in the 07 image:
  `0xE000ED0C`/`0x05FA0004` present; docs/23), bits 5/6 → BMS charge/discharge
  switch requests. Bits 1/2/3/4 (defaults / adj-ratio / fault & monitor records)
  are **accepted and ignored for now** — the defaults field-table and record
  stores are docs/23 open items — rather than faked.
- **HR 15 ComAddr timing.** Ours adopts the new slave address **after** the write's
  own reply has been sent (the write is ACKed on the old address, the next request
  uses the new one) and persists it (T03), re-adopting it at boot. No reboot
  needed. (Whether the *factory* switches on the same reply or after a reboot is
  the UART5-path question above — not observable here.)

## Q11 — the factory's HR write-validation surface differs from the spec (and ours under-validates)

- **Area:** holding-register writes (docs/04, docs/23). Found by the whole-HR
  boundary sweep (docs/39 **T24**, [`test_wrsem_sweep.py`](../tests/test_wrsem_sweep.py)
  / [`wrsem_contract.py`](../tests/wrsem_contract.py)): every ranged HR probed at
  `min-1 / min / max / max+1` on a fresh boot, factory verdict recorded in
  [`wrsem_expected.py`](../tests/wrsem_expected.py). 103 vectors → 39 accept,
  43 `reject:3` (ILLEGAL_VALUE, out of range), 19 `reject:2` (ILLEGAL_ADDRESS —
  **not writable**), 2 `reject:4` (SLAVE_FAILURE — read-only).
- **Not writable at all (`reject:2`, any value):** HR 22 (StartPVVolt — was Q7),
  **67** (ACChgSocLimit), **74/82/83** (charge-priority / forced-discharge power+SOC
  — the registers already shown inert for the DSP push, `INERT_64_89`), and **145**
  (OutputPrioConfig). A write is rejected regardless of value.
- **Tighter than the documented range:** HR **20** and **59** max is **6**, not the
  doc's 7 (7 is `reject:3`); HR **23** rejects its documented max 600; HR **24**
  rejects both 0 and 900; HR **105** rejects 10 (min is higher than the doc's 10);
  HR **112** rejects value **2** (slave — Q9) while 0/1/3 are taken; HR **113**,
  **144**, **146** reject every probed value in the bare-boot state.
- **One-sided bounds (confirms Q6):** HR **75 / 99 / 101 / 105** accept above their
  documented max but reject below min. HR **9 / 10** are read-only (`reject:4`).
- **Read-only ends:** HR 9/10 (versions) reject every write with exception 4.
- **Our firmware (after T24b):** `settings_validate` now enforces the factory's
  per-register bounds — the tighter maxes (HR 20/59 = 6), the shifted/one-sided
  bounds (HR 75/99/100/105/196), the not-writable set (HR 22/67/74/82/83/145 →
  exception 2) and HR 112's value-2 reject. The sweep's 58 deviations collapse to
  **11**, all on the three registers the factory rejects for *every* value in the
  bare-boot state — **HR 24** (ReconnectTime), **HR 113** (SetComposedPhase),
  **HR 144** (FloatChargeVolt). Those are left permissive on purpose (they are
  almost certainly precondition-gated — no value is accepted even in range — so
  blocking valid writes would be wrong); recorded in `wrsem_expected.OURS_DEVIATIONS`,
  which `test_wrsem_sweep.py` guards against growth.
- **Update (2026-12 provenance pass):** two of those three are now explained:
  - **HR 24 was never gated.** It is a one-byte store accepting **1-255**, the same
    as HR 23 (writer `sub_0801f596`). The sweep's probes 0 / 900 / 901 all fall
    outside that window. Fresh-boot factory probes confirm it: 1 / 60 / 255 accept,
    256 → exception 3. Our validator now enforces 1-255 for HR 23 and 24, so HR 24
    is off `OURS_DEVIATIONS` (8 vectors remain).
    ([grid-protection](wiring/ARM-UART5-dongle/topics/grid-protection.md))
  - **HR 113 is gated on HR 112:** accepted only when HR 112 = 3 (values 1-3) or
    HR 112 = 1 (value 1 only). The bare boot has HR 112 = 0, so every value is
    refused. Our stateless validator stays permissive.
    ([parallel](wiring/ARM-UART5-dongle/topics/parallel.md))
  - **HR 144 is gated on the battery type:** accepted only when HR 0 bits 8-9 = 1
    (lead-acid), then 480 .. min(HR 99, 580). The bare boot is lithium, so every
    value is refused. Our stateless validator stays permissive.
    ([battery-setup](wiring/ARM-UART5-dongle/topics/battery-setup.md))
- **Caveat — verdicts are the cold-boot state.** Each probe is a fresh boot with no
  operating mode set, so registers the factory gates on a precondition (a running
  state, a mode, standby-only writes) show as `reject` here; that is the inverter's
  state at probe time, not proof the register is permanently unwritable. The
  `reject:2` set is stable across boots; the `reject:3`-for-all cases (HR 113/144/146)
  are the ones most likely to be precondition-gated — flagged for T24b.
- **Status:** confirmed (ceaa-07xx, black-box, cold-boot). Oracle committed; ours
  parity gap recorded.

## Q12 — the dongle read path ignores the 40-register group rule

- **Area:** dongle Modbus read (`0x03/0x04`) (`docs/44`, `docs/04`, `docs/25`)
- **Observed:** the EG4 spec says a query spans **≤ 40 registers** and must not
  cross a 40-register group boundary (`0-39`, `40-79`, …); a violation should
  return exception `0x02`. The `ceaa-07xx` read path (`sub_0801ef68`) enforces
  **neither**. It serves 41 registers from `start 0`, serves `start 39, count 2`
  (which straddles the 39/40 boundary), and serves up to **127** registers in
  one response. The only limits are a hard **count ≥ 128 → exception** and a
  func-`0x03` guard that rejects `start+count` in `[0x0FFF, 0x1388)`.
- **Expected:** per the published rule, >40 or a boundary-crossing read → `0x02`.
- **Evidence (confirmed):** static read of the count check in `sub_0801ef68`
  (`cmp #0x80`, no 40-group test) plus dynamic injection against the factory
  image — `read_holding(0,41)`, `read_holding(39,2)`, `read_holding(0,127)` all
  return data; `read_holding(0,128)` returns an exception
  ([`docs/44`](44-dongle-modbus-crash-surface.md)).
- **Our firmware:** **diverges deliberately** — `query_span_ok()` enforces the
  ≤40 + no-boundary-cross rule and returns exception `0x02`
  ([`docs/04`](04-modbus.md)). A monitoring tool written to the factory's
  leniency (one >40 read) would get a `0x02` from us. Decision point: keep the
  stricter spec-correct behaviour (current) or relax to match the factory.
- **Status:** confirmed. Not a crash — a response-shape/compat deviation.

## Q13 — a truncated frame transiently deafens the register channel

- **Area:** dongle Modbus frame assembler (`docs/44`)
- **Observed:** the frame assembler (`sub_0801b6be`, struct `@0x2000a304`) holds
  a partial frame by position until its declared length arrives. If a frame is
  cut off after a **valid** function byte (so the length is already latched) and
  the bus then goes quiet, the **next** frame's bytes append onto the stale
  prefix instead of starting fresh → that frame fails CRC and is lost. A stream
  of partial frames can keep the channel unresponsive.
- **Expected:** a clean RTU slave resyncs on the inter-frame gap (t3.5), so a
  truncated frame costs at most itself.
- **Evidence (confirmed, self-healing):** the processor `sub_0802d9b2`
  increments a stall counter `[@0x2000a304+0x456]` each comms-task cycle it runs
  without a complete frame and, at **10** cycles, resets the assembler
  (`[+0x44e]/[+0x452]/[+0x458] = 0`) — a software stand-in for the gap flush.
  Dynamically: `truncated-half-frame → valid-read` fails to answer across a short
  idle but **recovers** once the idle gap is long enough for the flush to fire
  (~10 cycles) ([`docs/44`](44-dongle-modbus-crash-surface.md)). Garbage and
  bad-CRC floods recover immediately (an invalid function byte resyncs at once).
- **How long (emulated, through the UART interrupt):** the port forgets a cut request after about 0.1 s of silence on the
  12000XP and 6000XP, and after about 4 to 4.5 s on the 18kPV, XR 60 and GridBOSS.
- **Our firmware:** the transport layer should resync on the RTU inter-frame
  gap so a partial frame never consumes the next one; verify our `modbus_port.c`
  gap handling does this (it is framing-timeout based, not a 10-cycle counter).
  No crash either way — an availability quirk, worst case a self-healing channel
  stall under a sustained partial-frame flood.
- **Status:** confirmed (transient; self-heals on an idle gap).

## Q14 — HR 11 / HR 15 are dongle-reachable disruption commands (by design, but note them)

- **Area:** dongle Modbus write (`0x06`) (`docs/44`,
  `docs/wiring/ARM-UART5-dongle/topics/commands.md`, `docs/wiring/ARM-UART5-dongle/topics/device-settings.md`)
- **Observed:** these are not bugs but they are the *only* way a frame on this
  bus visibly disrupts the inverter, so they are recorded here deliberately.
  **HR 11** is a command bitfield a single `0x06` write triggers — bit 7
  `InvReboot` (restart), bit 1 `AlltoDefault` (wipe settings to default + persist
  to flash), bits 5/6 the BMS charge/discharge switches. **HR 15** moves the
  inverter's own Modbus slave address; after the write it answers only on the new
  address, orphaning a master that keeps polling the old one.
- **Evidence:** dynamic — every HR 11 bit (incl. 7 and 1) echoes and the ARM
  **stays alive** in the RTOS emulation (the reboot did not manifest as a crash
  in-emu); HR 15 ← 2 then reads on addr 1 stop and reads on addr 2 answer
  ([`docs/44`](44-dongle-modbus-crash-surface.md)).
- **Our firmware:** treat HR 11/HR 15 as privileged commands behind an explicit
  writable-register allow-list; don't expose a bare "any holding register is
  writable" surface. A reboot/defaults/address-change command should be gated
  (and ideally rate-limited), not a reflexive side-effect of a register write.
- **Status:** confirmed (intended behaviour; logged as a remote-disruption
  surface, not a firmware defect).

## Q15 — 18kPV: the AC-First group HR 152-157 is half accepted-and-dropped, half refused

- **Area:** dongle Modbus HR read/write on the **18kPV** (`FAAB-1Bxx_20240528_App`)
  ([`ac-first`](wiring/ARM-UART5-dongle/topics/ac-first.md#18kpv), [`docs/49`](49-18kpv-dwin-hmi.md))
- **Observed:** the PDF documents HR 152-157 as three AC-First start/end windows,
  but this image has no AC-First feature. All six read 0. Writes to **152** and
  **155** are acknowledged with a normal echo and silently dropped. Writes to
  **153, 154, 156, 157** get an exception reply. So a client writing one window
  (e.g. 152 + 153) sees one success and one failure for the same setting.
- **Evidence:** static switch map of the write handler `sub_0801c704` (cases
  152/155 → shared no-op exit `0x08020a3e`; 153/154/156/157 → default) and
  emulated func-06 writes (exception flag `0x20009a7d` set only for the refused
  ones; no setting RAM or config-dirty flag touched for any of them).
- **Our firmware:** on an 18kPV build, decide deliberately. Either refuse the whole
  group consistently (exception on all six, the honest "not supported" answer) or
  implement AC-First as on the 12000XP. Don't replicate the mixed pattern. Check a
  newer 18kPV App first: it may add the feature.
- **Status:** confirmed on App 1B (static + dynamic); to decide.

## Q16 — 18kPV LCD formats power VPs as kW·0.1 while the ARM sends watts (resolved by a photo of a physical unit, and for `Pgen` by the generator-mode home page)

- **Area:** 18kPV ARM → DWIN LCD (USART1) ([`pv`](wiring/ARM-UART5-dongle/topics/pv.md#18kpv), [`docs/49`](49-18kpv-dwin-hmi.md))
- **Observed:** the ARM fills PV/battery/load power VPs (`5002`, `5003`, `5021`,
  `5018`, `503A`, …) with the same `RAM ÷ 10` it serves on the Modbus IRs (1 W per
  the PDF). The LCD's display config renders those VPs as 4 integer + 1 decimal
  digits with unit `kW`. Taken literally, 3000 W would display as `300.0kW`.
  **Narrowed in the fan-out:** the other Data pages show their powers in **W** (5 digits, no
  decimal: `Pchg`/`Pdischg`, `Pinv`/`Prec`, `Pimport`/`Pexport`, `Sups`), from the same ÷10 RAM.
  Only Data › Solar's `Ppv1-3` and the home page's power figures use the 4.1 `kW` format.
  So the question is now specific to those fields.
  **Re-rating pass:** the 18kPV manual's p.30 home-screen figure (a capture of an
  earlier LCD build) shows PV, battery and grid power in whole **W** (`0W`, `5117W`, `2W`).
  That's evidence against the V18 4.1 `kW` formats. The LCD's `Pgen` (fed by IR 123 and
  IR 153, gated by AC couple) uses the same kW format, so those registers share this question.
- **Evidence:** `sub_08033d4c` (filler, emulated: IR 7 ≡ VP 5002 for all probes);
  the LCD `14` descriptors, identical across all 8 LCD builds supplied.
  Re-checked 2026-12 on the build with image V12 (`14_…V20_S12KEG4_Display_20250218`
  plus `32_…V12…Image_20250218`): the same 4.1 `kW` descriptors. The page art prints no
  power units at all; the unit comes only from the descriptor. Every LCD build supplied
  (earliest 20241114) is newer than the only App (20240528). The App has no version switch
  for the scaling: its one LCD read (VP `0x00AA`) is the LCD file-update handshake
  ([`docs/49`](49-18kpv-dwin-hmi.md)). The manual's W figure probably shows an older LCD
  build than any we have. The ARM
  compares the battery VP with 51 (a watt-scale animation threshold).
- **Resolved 2026-12 by a photo of a physical unit:** the home page of a real 18kPV running
  FAAB-1Bxx (panel reads `LCD Version: 12`) shows PV `3632W` / `3568W` / `3564W`, battery `19W`,
  grid `10527W`, UPS `0W` and house `0W`: whole watts, no decimal. The panel doesn't render these
  fields the way our `14_` files describe, so the ARM's `RAM ÷ 10` is right and the registers are
  1 W, which also happens to match the Modbus PDF. The values add up: PV 10,764 W ≈ export
  10,527 W + battery 19 W, within about 2 % loss. Details in
  [provenance.md](wiring/ARM-UART5-dongle/provenance.md#18kpv-panel-photo).
- **Our firmware:** nothing to fix for these fields: send the same `÷ 10` watts.
- **Status:** resolved for IR 7-11, 24, 26/27 (photo). **Resolved for IR 123 / IR 153 too (2026-12,
  emulated):** with the AC input set to a generator (IR 77 bit 0), the home page prints IR 123's value in
  the grid-block power field `503A`, the field the photo shows as whole `W`; IR 153 is the same number.
  So both registers are 1 W. The `Pgen` field itself (VP `5056`, shown only while AC couple is enabled) was
  then seen on a second real panel: `1407W`, whole W, in the home page's AC-couple block
  ([provenance.md](wiring/ARM-UART5-dongle/provenance.md#18kpv-ac-couple-screenshot)). On the first photo it is
  blank because AC couple is off; the `Notice` just above it is the status icon (VP `5010`), not `Pgen`. See [IR 121-126](wiring/ARM-UART5-dongle/topics/generator.md#18kpv).
- **Web evidence on the LCD side (2026-12, not a rating signal):** EG4's LCD v18 release note on the public EG4
  forum (*Important update: LCD version 18 firmware*, Nov 2024) lists "power unit display on the LCD homepage from W to
  0.1kW". A user photo of a real v18 home page in the same thread shows every home power as `kW` with one decimal
  (e.g. `22.6kW` on one PV line, `30.2kW` UPS), which is the V18 `14_` descriptors' 4.1 `kW` format. The values look
  about 10× too high (no 18kPV string makes 22.6 kW), and a later post in the thread reports a decimal-point issue on
  the LCD's kW values. A v14 panel photo on the same forum (*18kPV LCD watts incorrect*, Mar 2025) shows whole `W`, as
  on our two panel photos. So the 4.1 `kW` descriptors are real and belong to LCD v18; the panels in our photos run
  older LCD builds. None of this changes a register: the dongle side stays 1 W. Whether App 1B with LCD v18 shows the
  power 10× too high, as the 4.1 format applied to watts ÷ 10 would, is not confirmed (the forum unit's App version
  isn't known).

## Q17 — 18kPV HR 66/74/82 are 0.1 kW, not the PDF's % (resolved, model difference)

- **Area:** 18kPV dongle HR write/read ([`schedules`](wiring/ARM-UART5-dongle/topics/schedules.md#18kpv))
- **Observed:** on FAAB-1Bxx the AC-charge, charge-first and forced-discharge power
  registers hold **0.1 kW**: the LCD shows them as `kW` with one decimal, the 18kPV manual
  says "power (kW)", and a write is capped at rated power in 0.1 kW (cap + 1 gets an exception).
  The firmware then converts to percent of rated (`sub_080364f8`) for internal use. The
  PDF documents all three as % 0-100.
- **Same pattern, found in the fan-out:**
  - HR 103 (MaxBackFlow): the LCD's `Max Export to Grid(kW)` shows it as 0.1 kW, default 120 = 12.0 kW. The PDF says %.
  - HR 177 (GenRatePower): the LCD's `Gen rated power(kW)` shows it as 0.1 kW, default 120. The 12000XP serves watts, default 15000. The 18kPV manual (p.49) also calls the setting kW. The ARM's generator over-limit check confirms it without the LCD: 100 W per count ([HR 177](wiring/ARM-UART5-dongle/topics/generator.md#generator-over-limit-warning-18kpv)).

  Under the re-rated provenance scale (only the 18kPV manual and LCD count as rating
  signals; a Modbus PDF unit difference doesn't count once the LCD rendering proves
  it), both are now **very high**: the LCD's `kW` field with one decimal, the 18kPV
  manual's kW and the same-RAM trace agree. A real-unit check is still welcome.
- **Our firmware:** on an 18kPV build, serve and accept 0.1 kW in these registers, capped at
  the model's rated power. Keep % on the 12000XP (HR 66 there accepts 0-100).
- **Status:** confirmed on App 1B (static + dynamic). Model-specific semantics, not a bug.


## Q18 — 18kPV HR 112 refuses 0 but stores 4 as 0

- **Area:** 18kPV dongle HR write ([`parallel`](wiring/ARM-UART5-dongle/topics/parallel.md#18kpv))
- **Observed:** on FAAB-1Bxx (factory defaults loaded):
  - HR 112 lives in bits 4-5 of a settings byte. A write of 1, 2 or 3 stores as-is.
  - A write of **0 gets an exception**, while **4 is accepted and stores 0**: only the low two bits are kept.
  - The LCD's value 0 is the role `2 x 208 master`, which the PDF instead calls "non-parallel". So that role can only be set over the dongle by writing 4.
  - In the same byte, HR 113 (bits 0-1) writes are acknowledged and marked dirty, but the byte is left unchanged.
- **Our firmware:** on an 18kPV build, accept 0-3 and store them as-is. Don't copy the off-by-mask acceptance of 4.
- **Corrected 2026-12:** 4 isn't an accident of the mask. From App 0x16 a stored 0 is read back as 4, also when the LCD set it, so 4 is
  simply the dongle's number for `2 x 208 master`. Before 0x16, 4 is refused and the role reads 0. Every version from 0A to 2A was run.
- **Status:** emulated on App 1B; not checked on a unit. HR 113 writes were re-tested with the role seeded to 1, 2 and 3: they are acknowledged and ignored in every role.

## Q19 — 18kPV write gates: HR 1 bit 3 (grid standard/type) and peak-shaving enable

- **Area:** 18kPV dongle HR write ([`grid-power`](wiring/ARM-UART5-dongle/topics/grid-power.md#18kpv), HR 232 in [`grid-power`](wiring/ARM-UART5-dongle/topics/grid-power.md#18kpv))
- **Observed:** on FAAB-1Bxx:
  - HR 203 (grid regulation) and HR 205 (grid type) accept a value set chosen by **HR 1 bit 3**. With the bit set, they accept the US standards and the split-phase grid types; with it clear, the rest. HR 205 = 2 (`240V`) is never accepted.
  - HR 206/232 (peak-shaving power 1/2) are refused unless **HR 179 bit 7** (peak-shaving enable) is set.
  - Standby mode doesn't change either gate.
- **Our firmware:** on an 18kPV build, apply the same gates, or document the difference if we don't.
- **Status:** emulated on App 1B (`cmp`/branch traced in the HR write handler). HR 1 bit 3's meaning (split-phase hardware) is inferred from the value sets; a unit's HR 1 would confirm it.

## Q20 — AFCI: PV Arc can't be switched on over Modbus; default mask watches CH2/CH4 only; HR 180 unchecked and signed

- **Area:** 12000XP AFCI (PV arc) board on UART4 → IR 140-152 / W001-W002
  ([`arc-fault`](wiring/ARM-UART5-dongle/topics/arc-fault.md))
- **Versions (item 1 only):** a regression in EG4's 07. Over the emulated register server, 12000XP `ceaa-03`, `-04`, `-05` and
  Luxpower's `ceaa-06` keep bit 12; **`ceaa-07`** strips it, as do `ciaa-06`, `-0B` and `-0C`. The 6000XP `ccaa-xx12` and
  18kPV `FAAB-1B` keep it (emulated), and so does `ccaa-xx15` (static).
- **Observed** (ceaa-07xx, emulated, fake AFCI board on UART4):
  1. **HR 179 bit 12 (PV Arc) is stripped on every Modbus write.** The HR 179 write
     case `0x08021614` always does `bics #0x1000` before storing. Writing `0x1000`
     reads back 0, and *any* HR 179 write turns PV Arc off: an `AFCIAlarmClr`
     (bit 2), or a change to Generator Boost, Smart Load or another bit. The task then
     stops polling and zeroes IR 140-152. Only the HMI (`PV Arc:` editor
     `sub_08008954`) can enable it. The PDF documents HR 179 as a writable bitfield.
     - **One instruction causes it.** With `0x0802161c` replaced by NOPs, 16 test writes (each other bit in turn, and no change) all keep bit 12; stock clears it
       in all 16, and `ceaa-06` keeps it in all 16.
     - **It persists.** Bit 12 is still 0 after the config-flash save and a cold boot (`ceaa-06` keeps it).
     - **Arc warnings stop.** After a Generator Boost write, arcs of 900 on CH2/CH4 raise no IR 144 or W002, and polling
       stops. The patched image raises both.
     - **No other register sets it.** Writing 0, 1, `0x1000` and `0xffff` to each of HR 0-699 never turned bit 12 on. Only
       HR 179 and the HR 11 reset (`0xffff`) turned it off.
     - **An open HMI page is stale.** Settings › Application keeps showing the old tick until it is left and reopened.
     - **Parallel units (static, not run):** the settings sync `sub_08024d34` copies the bit from the received settings, so a
       cleared host may clear the others.
     - **Not tested:** real hardware, whether the Monitor Center writes HR 179 this way, and any arc handling in the DSP.
  2. **Default channel mask `0x0A`.** The arc compare is masked with
     `0x2000c88e` (the unpublished HR 602, default 10, write range 1-15), so only
     CH2 and CH4 can latch IR 144 / W002. An arc on CH1 or CH3 above the threshold
     is ignored. This may be deliberate (only two channels fitted on the 12000XP),
     but neither the PDF nor the manual says so.
  3. **HR 180 has no write check and a signed compare.** Any 0-65535 is stored. The
     compare is `(s16)arc > (s16)HR180`, so 0 latches any arc ≥ 1 and a value
     ≥ 32768 (negative) latches every channel at once, even at arc 0. The boot
     sanitizer resets values `< 1` back to 150 only on the next reboot.
  4. **Link loss does not clear the latch** (W002 stays). It zeroes the measurement
     block and raises W001.
- **Evidence:** `tests/test_arm_sim_factory_only.py`
  `test_afci_uart4_poll_threshold_latch_and_clear` (items 1, 2 at the default mask,
  and the clear). The item 1 sub-points and the version comparison came from scratch scripts, not committed. Items 3 and 4: HR write probe and static (`sub_0803d90c`,
  `0x08013e9a`, `sub_0803dd04` @`0x0803df40`).
- **Our firmware:**
  1. Fix: accept bit 12 from the dongle, and don't let an `AFCIAlarmClr` write
     disable AFCI.
  2. Replicate the mask, but serve and document it (HR 602), so a user can widen it.
  3. Fix: validate HR 180 (≥ 1, ≤ 32767) on write.
  4. Replicate; it is the safe direction.
- **Status:** confirmed (static + dynamic); verdicts proposed, to decide.

## Q21 — 18kPV: grid, load and generator energy counters skip every tick ≤ 100 W; `0x60` isn't integrated

- **Area:** 18kPV energy counters
  ([`energy`](wiring/ARM-UART5-dongle/topics/energy.md#how-the-18kpv-counters-accumulate-static-trace--emulated),
  [`load-power`](wiring/ARM-UART5-dongle/topics/load-power.md#load-energy-on-the-18kpv-ir-171-173),
  [`operating-state`](wiring/ARM-UART5-dongle/topics/operating-state.md#18kpv))
- **Observed** (FAAB-1Bxx, `sub_0800e0e4`, static + emulated):
  1. Etogrid (IR 36), Etouser (IR 37), Egen (IR 124) and Eload (IR 171) add their power only while it is
     **above 100 W** (`cmp #0x3e8` on the 0.1 W value). Each half-second tick at or below that adds
     nothing, so a 90 W standing load or a trickle import never counts. The state-gated counters (PV,
     Einv, Erec, Echg, Edischg, Eeps) have no such floor.
  2. In IR 0 state **`0x60`** the ARM publishes Prec (IR 17) and Peps (IR 24), but Erec and Eeps don't
     run, because both gates single out `0x60`. Echg does.
- **Expected:** an energy counter is the integral of its power register (the Modbus PDF gives no
  threshold). A sum such as Einv − Erec + Etouser − Etogrid + Eeps should track the integral of
  IR 170.
- **Effect downstream:** a load energy built from these counters, or IR 171 itself, reads **low**
  for small loads and in `0x60`, compared with integrating the live powers.
- **Our firmware:** to decide. The floor may be a deliberate noise filter for the CT readings. If we
  keep it, document it; integrating every tick is the obvious fix.
- **Status:** confirmed in emulation (one accumulator step per gate). Not seen on a unit.

## Q22 — 18kPV: the ARM itself writes IR 0 = 1 on DSP link loss (the 12000XP doesn't)

- **Area:** 18kPV IR 0 ([`operating-state`](wiring/ARM-UART5-dongle/topics/operating-state.md#18kpv))
- **Observed:** after 101 empty reads of the DSP telemetry frame, `sub_080245cc` sets FaultCode bit 0
  (E000, `M3 Rx failure`) **and** writes IR 0 = `0x01` (`0x08024b48`). That lights the LED that only
  `0x01` lights. On the 12000XP IR 0 is a pass-through and an ARM-local E000 leaves it unchanged
  (docs/39 T06b).
- **Our firmware:** an 18kPV build needs the override to match the LCD and the LEDs. The 12000XP build
  keeps the pass-through.
- **Status:** confirmed in emulation, end to end: with the DSP's port silent, the frame task itself ran 101 empty passes of 30 ms, then set IR 60 bit 0 and IR 0 = 1.
  App `0x2A` and the XR 60 (App `0x07`) do the same. The DSP's measurements keep their last values; the powers read 0.

## Q23 — 12000XP IR 22 splices a second status byte into ExitReason2's low nibble

- **Area:** dongle IR 22 ([`off-grid-output`](wiring/ARM-UART5-dongle/topics/off-grid-output.md))
- **Observed:** the getter serves `(0x2000bb6a & 0xfff0) | (0x2000bb6c & 0xf)`. `0x2000bb6a` is
  ExitReason2 (the HMI `ExitReason2:` row shows it whole). `0x2000bb6c` is a separate byte of the
  same USART2 frame (parser `sub_08025ab8`). So IR 22 and the HMI disagree in the low 4 bits.
- **Expected:** the Modbus PDF says IR 22 is EPS voltage T. The 18kPV (FAAB-1Bxx) serves its
  ExitReason2 as one plain u16 with no splice.
- **Evidence:** static, ceaa-07xx `0x0801e600`-`0x0801e612` and `0x08025f72`. Real unit: IR 22
  reads `0x1040` constant (real-unit monitoring log), so the nibble was 0 there.
- **Our firmware:** to decide. Replicate the word for parity, or serve ExitReason2 whole and put the
  extra byte elsewhere once its meaning is known.
- **Status:** confirmed (static); the nibble's meaning is open.

## Q24 — 12000XP grid-protection registers hold 50 Hz defaults on a working 60 Hz unit

- **Area:** dongle HR 25-62 ([`grid-protection`](wiring/ARM-UART5-dongle/topics/grid-protection.md#real-unit-capture-12000xp))
- **Observed:** a physical 12000XP on the grid at 60.0 Hz (IR 0 `0x10`, IR 15 = 6000) reads exactly
  the factory default set B: connect range 47.00-50.50 Hz, OF1 52.00 Hz, trip times 500/2000/….
  A 60 Hz grid is outside those windows, yet the unit runs on-grid.
- **Expected:** a grid-tie table that governs connection would hold the installed grid code's
  values (the 18kPV shows and edits these on its LCD).
- **Evidence:** `lxp-factory/dongle-packet-dumps/12000xp-init.pcap` (func `0x03` HR 0-79 + func
  `0x04` IR 0-380, decoded with `tools/lxp_pcap.py`); defaults `sub_08012f06`.
- **Our firmware:** to decide. Inference: on the off-grid 12000XP these are leftovers from the
  hybrid platform. Before treating them as inert, check whether the DSP reads them (DSP image trace).
- **Status:** confirmed (one real-unit capture); the cause is inferred.

## Q26 — 6000XP built-in setting defaults differ from the 6000XP manual's

- **Area:** dongle HR on the 6000XP (the `### 6000XP serving` sections of
  [`docs/wiring/ARM-UART5-dongle/`](wiring/ARM-UART5-dongle/provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home))
- **Observed:** with a blank config store, the emulated `ccaa-xx12xx` image serves these defaults:
  HR 99 (lead-acid CV) 57.4 V, HR 101 (charge current) 110 A, HR 102 (discharge current) 110 A,
  HR 177 (max generator power) 7370 W, HR 90/91 (output) 220 V / 50 Hz, HR 110 bit 0 (PV off-grid) set,
  HR 120 bit 7 (generator charge by SOC) set, HR 179 bit 12 (AFCI) clear, HR 226 bit 4 (N-G bond) clear.
  HR 21 reads `0x0381`, the same as the 12000XP's (Q25).
- **Expected:** the 6000XP manual v1.7.3 defaults: 56.4 V (p.41), 125 A (p.41), 140 A (p.42),
  7369 W (p.45), 240 V / 60 Hz (p.40), PV off-grid disabled (p.45), generator charge by voltage (p.47),
  AFCI enabled (p.48), N-G bond enabled (p.47). Many others match (HR 100, 105, 125, 144, 162, 164,
  168, 169, 178, 198, 213-216, 220-223).
- **Evidence:** `tools/reg_ram_trace.py hr 0 256` with `LXP_FACTORY_IMAGE=reference/ccaa-xx12xx_comm_250806.bin`
  (emulated boot, no config flash attached).
- **Caveat:** a shipped unit loads its settings from the config store, so these are the code's
  fallback values, not necessarily what a unit ships with. Bit meanings rest on the Modbus PDF.
- **Battery type matters (write check, `tools/write6k.py`):** the defaults above are the lithium boot's.
  A dongle write of HR 0 bits 8-9 = 1 (lead-acid) or 0 (no battery) also loads HR 99 = 56.4 V and
  HR 120 = 0 (generator charge and discharge control by voltage), both the manual's defaults, and
  HR 147/204 = 350 Ah. So two of the differences are the lithium preset's, not a different default.
  The write limits differ from the manual's ranges too: charge and discharge current (HR 101, 102, 168)
  stop at 110 A (manual 125 A / 140 A), EOD SOC (HR 105) goes to 100 % (manual 90 %), and several
  limits follow another register rather than a fixed range (cut-off ≤ EOD, AC-couple and smart-load
  start/stop pairs); the HR files' 6000XP cells list each.
- **Our firmware:** to decide. A new 6000XP variant would pick its defaults deliberately: the manual's,
  unless a real-unit read shows the factory ships the code values.
- **Status:** suspected (emulated only; no real-unit 6000XP read yet).

## Q25 — 12000XP HR 21 bits 0/7/8 default on, but nothing reads them

- **Area:** dongle HR 21 ([`function-switches`](wiring/ARM-UART5-dongle/topics/function-switches.md#which-bits-the-12000xp-uses-prompted-by-the-18kpv))
- **Observed:** the factory defaults set EPSEn, ACChargeEn and SWSeamlesslyEn (`0x0381`, also read
  back from a real unit), but no ARM code reads bits 0, 2, 3, 5, 7, 8 or 14 and they reach no DSP
  config block. That still holds for bit 7 with AC charge by time and a window programmed.
- **Expected:** the Modbus PDF gives them meanings, and the 18kPV LCD edits bits 0, 7 and 8.
- **Evidence:** per-bit fresh-boot DSP-push diff (`FactoryBackend`, all 9 blocks, payload
  `0x15`-`0x33`) + `tools/ramxref.py 0x2000c86f` readers, ceaa-07xx.
- **Our firmware:** [`src/dsp/dsp_slots.c`](../src/dsp/dsp_slots.c) gates the AC-charge
  slot-active mask on bit 7, which the factory ignores. Not yet run against our image; decide
  whether to drop the gate for parity.
- **Status:** confirmed on the factory (dynamic + static); ours unverified.

## Q27 — cross-register HR write rules: one-sided checks, silent rewrites, a region lock

- **Area:** dongle HR writes on all three images
  ([`write-order.md`](wiring/ARM-UART5-dongle/write-order.md), found with `tools/hr_write_order.py`)
- **Observed** (emulated write handlers):
  1. **One-sided checks (18kPV).** HR 207/218 must be ≥ HR 105 + 1, HR 208/219 ≥ HR 169 + 1,
     HR 221 ≥ HR 220 + 1, HR 223 ≥ HR 222 + 20 and HR 118 ≤ HR 99 − 21, but only the dependant's
     own write checks it. A later write of the reference that breaks the rule is accepted, so the
     stored pair can end up inconsistent. The 12000XP and 6000XP check each of their pairs from
     both sides.
  2. **Silent rewrites.** 18kPV: setting HR 110 bit 1 (Zero export) clears HR 21 bit 15 and
     zeroes HR 103 (export power); setting HR 110 bit 2 (Micro-grid) overwrites all eight grid
     frequency limits with 45.00 / 65.00 Hz; HR 179 bit 11 sets HR 110 bit 9; clearing HR 241
     bit 0 clears HR 110 bit 10. 12000XP: setting HR 226 bit 2 (Grid CT connection) zeroes HR 119.
     The write is acknowledged normally, with no hint that other registers changed.
  3. **Region lock (12000XP, 6000XP).** With HR 0 bits 0-4 (the grid-default selector) = 1,
     setting HR 110 bit 10 (Hybrid mode), HR 179 bit 0 (CT direction reversed) or HR 226 bit 2
     (Grid CT connection) is refused with exception 3. A real 12000XP reads HR 0 = `0x1ac1`
     (selector 1), so a unit would refuse them.
- **Expected:** the Modbus PDF gives each register its own fixed range and says nothing of
  cross-register rules or side-effects.
- **Evidence:** `tools/hr_write_order.py` (`scan`, then `seq` / `bits` / `bitfx` confirmations)
  on `ceaa-07xx_vE_260214.bin`, `FAAB-1Bxx_20240528_App.bin` and `ccaa-xx12xx_comm_250806.bin`;
  handlers `sub_0801f438`/`sub_0801f596`, `sub_0801c704`, `sub_08036524`.
- **Our firmware:** `settings_validate()` is stateless (e.g. HR 105's floor is a fixed 11 in
  place of `max(10, HR 125)`), so it implements none of these. To decide: replicate the two-sided
  rules for parity; for item 1, checking both sides is the obvious fix; items 2 and 3 need a
  decision each (item 3 may be a deliberate regional restriction).
- **Status:** confirmed in emulation on all three images; not seen on a unit.

## Q28 — 12000XP paralleled charge/discharge current capped at 3520 A, manual says 4480 A

- **Area:** dongle HR 101/102 ([`battery-setup`](wiring/ARM-UART5-dongle/topics/battery-setup.md)), parallel systems ([docs/52](52-parallel-operation.md) §4)
- **Observed:** with HR 112 ≠ 0 and battery sharing on, `sub_0801af20` sets the HR 101/102 write
  limit to 35200 (×0.1 A), i.e. **3520 A**. HR 102 = 3520 is stored and 3521 is refused (exception 3).
- **Expected:** the 12000XP manual v1.2.3 p.65 gives the charge-current range as "0 – 250 for a
  single inverter and 0 – 4480 for paralleled inverters".
- **Evidence:** `sub_0801af20` @`0x0801afa0` (`movw r0,#0x8980`); dynamic
  `tools/parallel_probe.py limits`, ceaa-07xx.
- **Verdict:** still to decide. Our firmware has no parallel support yet. If it gets it, follow the
  firmware cap unless a newer image raises it.

## Q29 — 12000XP adopts parallel-synced settings without range checks

- **Area:** parallel settings sync ([docs/52](52-parallel-operation.md) §5.3); every HR in the synced groups
- **Observed:** when the DSP's echo record carries an adopt bit, the ARM writes the group's values
  straight into its settings. Arbitrary test values were stored as sent: HR 101 = 4418 (limit 2500 or
  35200), HR 99 = 57653, HR 0 changed. The dongle writer would refuse the same values.
- **Expected:** a setting that arrives from another unit should pass the same limits as a local write.
  Otherwise one bad value on the parallel bus (or one unit with different limits) spreads unchecked to
  every unit.
- **Evidence:** adopt functions `sub_080252d4` … `sub_08025a2a` → `sub_08024d34`, ceaa-07xx; dynamic
  `tools/parallel_probe.py sync TAG BITS`.
- **Verdict:** still to decide, leaning fix. In a real system the values come from a peer's own
  validated settings, so this only bites with mismatched firmware or a corrupted frame. Our firmware has
  no parallel support yet. If it gets it, validate adopted values with the dongle writer's limits.

## Q30 — 6000XP EG4 `ccaa-xx15xx_260519`: the front panel can't select battery brand 22 (BASCO)

- **Area:** 6000XP setting 03 Lithium brand (HR 0 bits 10-14, [`identity`](wiring/ARM-UART5-dongle/topics/identity.md))
- **Observed:** the panel's brand stepper offers 0-21, then jumps to 30, 31. EG4's `ccaa-xx15xx_260519`
  has the same 22/21 bounds as `ccaa-xx12xx`, so brands 22-29 can't be reached from the keys.
  Luxpower's `ccaa-xx15xx_260520` (same release, one day later) differs in exactly those 3 bytes:
  bounds 23/22, so brand 22 is reachable.
- **Expected:** EG4's changelog for this release (`EG4_ceaa-1E1515`) adds the "BASCO battery
  protocol (Battery Brand Setting 22)". An installer following it can't pick 22 on the panel.
- **Evidence:** `0x08007e0c`/`0x08007e56`/`0x08007e60` in both 15xx images (byte compare, the only App
  delta); the same routine at `0x08007df6` in `ccaa-xx12xx`, driven dynamically with `tools/seg6k.py`
  (Up: 21 → 30; Down: 30 → 21). See [docs/54](54-luxpower-vs-eg4-firmware.md) §7.
- **Verdict:** fix in our firmware: let the panel reach every brand the battery code supports (the
  Lux 260520 behaviour). Brand 22 stays settable over Modbus on both builds (the write path is
  byte-identical).

## Q31 — 18kPV: HR 19 writes cap at 15, Lux `FAAB-1Exx_20241217_V4` widens it to 127

- **Area:** 18kPV dongle HR 19 (reserved in the EG4 Modbus PDF).
- **Observed:** on `FAAB-1Bxx_20240528` and EG4 `FAAB-1Exx_20241120_V3`, an HR 19 write above 15 is
  refused (exception 3). In 1Exx V3 the routine stores bits 4-5 of the value into a second byte, but no
  accepted value can set them. 1Bxx's routine has a different layout and wasn't traced that far. Luxpower's `FAAB-1Exx_20241217_V4` changes only this bound
  (`cmp #0x10` → `#0x80`). It accepts 0-127 and stores bits 4-5.
- **Expected:** a write range that matches the fields the routine stores. As shipped by EG4, bits 4-5
  are dead.
- **Evidence:** `0x08023efc` in both 1Exx images, the HR 19 case of `0x0802320c`. Emulated func-06
  writes on both; on 1Bxx, `tools/write6k.py 19 --18kpv`. See [docs/54](54-luxpower-vs-eg4-firmware.md) §8a.
- **Verdict:** open. What bits 4-5 mean is unknown. Until it's traced, our firmware keeps the field
  reserved and doesn't copy either range.

## Q32 — 6000XP manual v1.3+ lists two defaults that `All to Default` doesn't load

- **Area:** 6000XP settings 19 `PV Off Grid` (HR 110 bit 0) and 26 `N-PE Connect` (HR 226 bit 4).
- **Observed:** the 6000XP manual v1.7.3 gives setting 19 default disable (p.45) and setting 26 default
  enable (p.47). The firmware's factory restore loads the opposite on every grid-type selector:
  HR 110 bit 0 = 1 and HR 226 bit 4 = 0. That matches the Lux SNA-US 6000 manual (pp.32, 35) and, for
  setting 19, the EG4 manual v1.1.7.
- **Expected:** the published default is the one the restore loads.
- **Evidence:** `ccaa-xx12xx` `0x080151f8` (`All to Default`), emulated HR 11 = 2; see
  [provenance.md](wiring/ARM-UART5-dongle/provenance.md#6000xp-factory-restore-defaults). Not checked
  on `ccaa-xx15xx` or on a real unit.
- **Verdict:** our firmware follows the traced restore defaults (PV off-grid on, inner N-PE bond off)
  and documents the manual mismatch. An installer who relies on the manual's "enable" for N-PE must
  set it by hand.

## Q33 — Fault/warning history logs event starts only, and never logs bit 31

- **What:** the factory fault and warning histories (IR 400-519, IR 1000-1119) record a timestamped entry
  when a bit of IR 60/61 or IR 62/63 **rises**. Nothing is recorded when it clears, so a reader can't tell
  how long an event lasted from the history; poll IR 60-63 for that. IR 60-63 themselves aren't latched.
- **Also:** bit 31 of either word is shown in IR 61/63 but never logged (the writer loops over bits 0-30).
  Bits set at the moment the history arms, about 45 task-loop builder passes after boot, are logged then,
  once per boot.
- **Layout:** newest-first list of 20 six-word entries, shifted on each new event; no head pointer.
- **Evidence:** `tools/hist_inject.py` on the 6000XP and 12000XP images (all checks pass on both; re-run on 2026-12-21 against current `main`: 22 and 21 checks pass).
  Each new entry also schedules a save to non-volatile memory (6000XP, static reading). Details:
  [event-history](wiring/ARM-UART5-dongle/topics/event-history.md#how-events-start-end-and-get-logged-injected-events).
- **Our firmware:** doesn't serve these ranges yet. If it does, matching the factory means rising-edge only
  and skipping bit 31, or else documenting the difference.
- **Status:** confirmed in emulation (6000XP and 12000XP); no real-unit check.

## Q34 — 18kPV IR 186-245 return holding-register values

- **What:** on the 18kPV (`FAAB-1Bxx`), IR 186-245 aren't 0. They return HR 186-245 as of the last
  holding-register read. Both serializers fill the same 500-word buffer (`0x20005d58`): the IR one
  writes words 0-185 and the HR one words 0-245. The func-04 handler copies any window that ends at
  or below IR 500.
- **Also:** IR 246-499 read 0. Reads ending past IR 500 (outside 5000-5126) get exception 3. The
  6000XP / 12000XP history ranges (IR 400-519, 1000-1119) don't exist; the 18kPV's history is on its
  LCD only.
- **Evidence:** `tools/hist_inject.py 18kpv` (16 checks pass, re-run 2026-12-21), which calls the firmware's own handler and HR serializer.
  Earlier docs said IR 186-499 always read 0; that was a cold boot with no HR read. Details:
  [diagnostics](wiring/ARM-UART5-dongle/topics/diagnostics.md#18kpv).
- **Our firmware:** a client polling IR 0-239 in one block from an 18kPV gets settings in 186-239. Don't
  read anything into them.
- **Other versions:** the first number that returns a holding register is 186 up to App 0x1C, 211 on 0x1E, 233 on 0x1F-0x26, 240 on 0x27 and 256 on 0x2A.
  Later versions fill more input registers. See [by firmware](wiring/ARM-UART5-dongle/generated/by-firmware.md).
- **Status:** confirmed in emulation; no real-unit check.

## Q35 — Per-pack bank: reads turn the page, packs 29-32 never show, 18kPV pages past its table

- **What:** with more than four packs, IR 5000-5126 shows four at a time and *reading it* moves on to the next four. The position
  is shared by every client, so two readers take pages from each other.
- **12000XP and 6000XP:** 32 packs are stored but the page index wraps at 28, so packs 29-32 never show.
- **18kPV:** the page count is too high for some pack counts. With 8 packs, one page in three is blank. With 26 or more
  it runs past the 32-pack table and zeroes the 216 bytes after it, the CRC-32 table at `0x20005958`. That table is rebuilt
  before every CRC (`sub_0802fa98`), so no lasting harm is expected.
- **Evidence:** `tools/perpack_probe.py` on `ceaa-07xx_vE_260214`, `ccaa-xx12xx_comm_250806` and `FAAB-1Bxx_20240528`; the CRC table's
  use is static reading. Details: [Paging](wiring/ARM-UART5-dongle/topics/battery-packs.md#paging).
- **Our firmware:** if we serve this bank, keep the layout and the pack number. A fixed page per pack would need new registers.
- **Status:** confirmed in emulation; no real unit with more than two packs.

## Q36 — An AC First window that leaves out one minute is active all day

- **What:** a window normally includes its start and excludes its end. But 00:00-23:59, or any end one minute before the start (07:01-07:00),
  is active for the whole day, the last minute included. The likely reason is that 23:59 is the latest end a user can enter.
- **Evidence:** the evaluator's two special cases (`start + 0x59f == end`, `start == end + 1`) in `sub_080352d0` (`ceaa-07xx_vE_260214`),
  `sub_0801aba8` (`ccaa-xx12xx_comm_250806`) and `sub_0801b040` (`ccaa-xx15xx_260519`), each called in emulation at the excluded minute.
- **Our firmware:** `acfirst_window_active()` doesn't do this, so it turns AC First off for that minute. Still to decide; copying the factory
  looks right, since nobody wants a one-minute gap.
- **Status:** confirmed in emulation on both models; no real-unit check.

## Q37 — GridBOSS HR 2032 refuses every write

- **What:** on the GridBOSS, HR 2002-2100 are a second address for settings that also sit at HR 20 and HR 224-321, and a write
  works at either number. HR 2032 is the exception: it reads the same word as HR 253 but refuses every value.
- **Expected:** the 400-590 (40.0-59.0 V) that HR 253 accepts, as its sibling HR 2030 / HR 251 does.
- **Evidence:** func-06 writes through the factory write handlers in emulation (`0x0800EDC0` in `IAAB-16xx_20250925_APP_preENC`,
  `0x0800EFFC` in `IAAB-13xx_MIDBOX_M3_20250306_App`), every value 0-2999 and every 97th above, each from a fresh boot. The failing check
  itself isn't located. Background: [docs/62](62-gridboss-iaab.md).
- **Verdict:** write HR 253 instead. We don't reimplement this device, so there is nothing to replicate.
- **Status:** confirmed in emulation on both images; no real-unit check.

## Q38 — GridBOSS HR 229 accepts a port enable it then drops

- **What:** HR 229 holds each smart port's enable bits, bits 0-3 for smart load and 8-11 for AC couple. A write that
  sets the bit for a mode the port isn't in gets a normal reply, but the bit stays 0. Changing the mode in HR 20 also clears the
  enable, and changing it back doesn't restore it.
- **Expected:** an exception, as for other refused values.
- **Evidence:** func-06 writes through the factory write handlers in emulation (`0x0800EDC0` in `IAAB-16xx_20250925_APP_preENC`,
  `0x0800EFFC` in `IAAB-13xx_MIDBOX_M3_20250306_App`): with every port in mode 0 or 3, writing `0x0F0F` reads back 0; in mode 1 it reads
  `0x000F`, in mode 2 `0x0F00`. See [gridboss-smart-ports](wiring/ARM-UART5-dongle/topics/gridboss-smart-ports.md).
- **Verdict:** write the mode first, then the enable, and read HR 229 back. We don't reimplement this device, so there is nothing to
  replicate.
- **Status:** confirmed in emulation on both images; no real-unit check.

## Q39 — GridBOSS smart port 2 trips at 80 A, not 88 A

- **What:** the over-current check for smart port 2 compares its current with 80.0 A. That is the port's rated current, so a load at the
  full rating already counts as over-current.
- **Expected:** 88 A. The manual says so (`E009`), and every other port's limit is 110 % of its rating: 220 A for 200 A, 137.5 A for
  125 A, 66 A for 60 A.
- **Evidence:** the constant `0x320` (800, in 0.1 A) in `0x080387A8` of `IAAB-16xx_20250925_APP_preENC` and in `0x0803848C` of
  `IAAB-13xx_MIDBOX_M3_20250306_App`. The other seven match the manual. Table in
  [gridboss-voltages-powers](wiring/ARM-UART5-dongle/topics/gridboss-voltages-powers.md#which-current-is-which).
- **Verdict:** likely a constant that missed the 10 % margin (guess). How long the current must stay over the limit wasn't
  measured. We don't reimplement this device, so there is nothing to replicate.
- **Status:** read from the code of both images; not run in emulation, no real-unit check.

## Q40 — GridBOSS never makes its periodic energy save

- **What:** the energy routine has a counter meant to save changed counters to flash every 600 passes (5 minutes; 1200 with a flag we
  haven't decoded). It never gets past 0, so that save never happens. The counters are saved only when the clock's hour changes, after a clear (HR 11 bit 0) and before
  a commanded reboot (HR 11 bit 7), so a power cut can lose up to an hour of energy.
- **Expected:** a save within minutes of a change.
- **Evidence:** `0x08032214` in both `IAAB-16xx_20250925_APP_preENC` and `IAAB-13xx_MIDBOX_M3_20250306_App`. The limit is a local set to 0 on entry. The counter
  (`0x2000B606`; IAAB-13 `0x20007FCE`) is tested against it at `0x08032976`, before the limit is loaded at `0x08032992`, so "below the limit"
  is never true. In emulation 8000 passes (over an hour) added 79 counts, left the counter at 0 and asked for no save. An hour change asked for all three
  energy blocks.
- **Verdict:** a factory bug, likely two statements in the wrong order (inferred). Expect a lifetime total to step back after an outage.
  We don't reimplement this device, so there is nothing to replicate.
- **Status:** confirmed in emulation on both images; no real-unit check. The reboot case was seen only as far as the save request.

## Q41 — GridBOSS generator limits differ from the manual

- **What:** the check behind warning W015 accepts a generator between 45.00 and 65.00 Hz, and between 10 V **above** the level-3 low limit (HR 37) and 10 V **below**
  the level-3 high limit (HR 38). With 211.2 V and 264.0 V set, it accepts 221.2-254.0 V.
- **Expected:** the manual (PDF p.63) gives 45-60 Hz, and 10 V **outside** the same two limits.
- **Evidence:** `0x08036054` in `IAAB-16xx_20250925_APP_preENC` and `0x08035E68` in `IAAB-13xx_MIDBOX_M3_20250306_App`, run in emulation: 221.1 V is refused and
  221.2 V accepted, 254.0 V accepted and 254.1 V refused, 44.99 Hz refused and 65.00 Hz accepted.
- **Verdict:** the voltage offsets may have the wrong sign in the code or in the manual (guess). A generator near a limit can be refused
  although the manual allows it. We don't reimplement this device, so there is nothing to replicate.
- **Status:** confirmed in emulation on both images; no real-unit check. See
  [gridboss-status](wiring/ARM-UART5-dongle/topics/gridboss-status.md).

## Q42 — GridBOSS HR 2000 and 2001 refuse every write

- **What:** both registers are served and have a write path that would store the value, save it and reboot, but the check in front of it always says no.
- **Expected:** a range check, as for the other settings, or no write path.
- **Evidence:** the checks at `0x0801974E` and `0x08019752` of `IAAB-16xx_20250925_APP_preENC` return 0 for any input. Func-06 writes of 47 values were all refused in
  emulation, on `IAAB-13xx_MIDBOX_M3_20250306_App` too. Nothing reads the two words except the serializer.
- **Verdict:** likely unfinished settings (guess). Leave them alone. We don't reimplement this device, so there is nothing to replicate.
- **Status:** confirmed in emulation on both images; no real-unit check. See [gridboss-smart-ports](wiring/ARM-UART5-dongle/topics/gridboss-smart-ports.md).

## Q43 — GridBOSS IR 555 and up move by one between versions

- **What:** IR 555-599 of IAAB-16 hold what IAAB-13 puts at IR 556-600. A reader built for one version gets a plausible neighbour on the other: the battery SOC of IAAB-16
  (IR 580) is the smart-port relay word on IAAB-13. IAAB-13's IR 600 can't be read, because func `0x04` refuses start + count above 600.
- **Expected:** a register keeps its number, as IR 0-131 and IR 500-519 do.
- **Evidence:** the two input serializers (`0x08021CE0` in `IAAB-16xx_20250925_APP_preENC`, `0x080201BC` in `IAAB-13xx_MIDBOX_M3_20250306_App`) are the same instructions except
  for RAM addresses and the limit of a loop that writes zeros after IR 519: 35 registers on IAAB-16, 36 on IAAB-13. Func-04 frames through both dispatchers show the shift, and matching
  the variables by their other uses agrees for all 35 that have any (`tools/gridboss_ir_layout.py`).
- **Verdict:** a filler count changed; no register was removed (an earlier version of this entry guessed that). Likely a fix, since 36 made the block one longer than its read window
  (inferred). Choose the map from HR 9's high byte, and only for versions we have looked at.
- **Status:** confirmed in emulation on both images; no real-unit check. See [gridboss-status](wiring/ARM-UART5-dongle/topics/gridboss-status.md#which-layout-a-unit-has).

## Q44 — GridBOSS IAAB-11 answers reads from IR 500 up with leftover data

- **What:** `IAAB-11xx_MIDBOX_M3_20241113_App` has no registers from IR 500 up, but a func `0x04` read there gets a normal reply. The data bytes are never written, so they are
  whatever the reply buffer held before.
- **Expected:** exception 3, as for other refused reads, or zeros.
- **Evidence:** reads of IR 500-600 through the frame dispatcher (`0x0800E734`), both frame forms, with the reply buffer filled with a marker first: no exception, and the marker came
  back as data (`tools/gridboss_ir_layout.py`). The handlers (`0x0800EC34`, `0x0800ED1C`) skip the copy when the start is 500 or more and still send.
- **Verdict:** a bug. IAAB-13 and IAAB-16 serve IR 500-599 and refuse reads past 600. A client must check HR 9 before it reads this range.
- **Status:** confirmed in emulation; no real-unit check.

## Q45 — GridBOSS HR 4113 reads the wrong gain

- **What:** HR 4097-4137 are the calibration gains. HR 4113, the gain of IR 17 (backup load current, L2), reads back the gain of IR 16. Its write reaches the right place.
- **Expected:** a register reads what it writes, as the other 40 do.
- **Evidence:** the HR serializer `0x0801EBD0` in `IAAB-16xx_20250925_APP_preENC` reads `0x2000A566` for both HR 4112 and HR 4113; the gain itself is at `0x2000A568`. In emulation a write to HR 4113 changed
  `0x2000A568` and the readback stayed at 1024.
- **Versions:** the same on App 0x11, 0x13, 0x14 and 0x16. On 0x11 and 0x13 HR 4106 and 4107 also read back the wrong gains, those of HR 4110 and 4111.
- **Verdict:** a copy-and-paste slip (inferred). Harmless outside a calibration bench. We don't reimplement this device, so there is nothing to replicate.
- **Status:** confirmed in emulation; no real-unit check. See [gridboss-service](wiring/ARM-UART5-dongle/topics/gridboss-service.md).

## Q46 — GridBOSS over-current trips after about five minutes, not one

- **What:** the per-port over-current fault needs 18 750 passes of its task over the limit at 60 Hz (15 000 at 50 Hz).
- **Expected:** the manual (v2.0.8 §12.2) says "for more than 1 minute".
- **Evidence:** `0x080387A8` in `IAAB-16xx_20250925_APP_preENC`; the count was seen in emulation. The event that runs it is raised when the sample counter `0x2000B5E4` wraps (`0x0802A690`),
  which is 320 samples at 60 Hz and 384 at 50 Hz: once per grid cycle. 18 750 cycles are 5 minutes 12 seconds, and 15 000 are 5 minutes. The same routine clears the fault after 3750 passes (3000), about one minute. Load shedding (`0x08039130`) runs in the same step with the same counts, and the vendor's changelog calls that 5 minutes.
- **Verdict:** the trip and clear counts may be swapped, or the manual is wrong (guess). Don't rely on the fault to protect a circuit within a minute; the breakers do that. We don't reimplement this device, so there is nothing to replicate.
- **Status:** both counts are confirmed in emulation; no real-unit check.

## Q47 — 18kPV family IR 67 reads a constant 5 from FAAB-26xx on, and the OCP count moved to IR 151

- **What:** on FAAB-26xx, 27xx and 2Axx, IR 67 with a lithium battery is the BMS temperature word plus 5. Most brands never fill that word, so it reads 5. Up to
  FAAB-25xx the same register is the over-current trip count, which is now at IR 151.
- **Expected:** a register keeps its meaning, and `Tbat` in whole °C, as the Modbus PDF has it.
- **Evidence:** all 28 archived App images, emulated with `tools/ocp_trip.py` and `tools/ir67_18k.py`. The older code computed `(t ± 5) / 10` and then overwrote it with the count. The
  newer code dropped the overwrite and the division but kept the ± 5.
- **Verdict:** serving the temperature looks like a deliberate fix towards the PDF, with the division lost by mistake (inferred). A client must check HR 9's high
  byte (`0x26` and up is new). On an 18kPV build of our firmware, serve whole °C, and nothing made up when there is no reading.
- **Status:** confirmed in emulation; a FlexBOSS21 on FAAB-2727 reads 5. See [docs/68](68-ocp-trip-counter.md).

## Q48 — HR 228 stores only its low byte on older 12000XP and 6000XP firmware

- **What:** on 12000XP App `0x03`-`0x06` and 6000XP App `0x10`, a write of 400-595 to HR 228 (system charge voltage limit, 0.1 V) is accepted, but only the low byte is stored. 595 reads back as 83.
- **Expected:** the register reads what was written.
- **Evidence:** writes and reads on each image in emulation. On the 12000XP the battery is then always above the limit, so lithium charging is blocked until the check at the next start puts 595 back; that part is read
  in the code only.
- **Verdict:** a bug, fixed in 12000XP App `0x07` and 6000XP App `0x12`. A client must not write HR 228 on the affected versions.
- **Status:** the write is confirmed in emulation; no real-unit check. See [docs/69](69-registers-by-firmware.md).

## Q49 — GridBOSS IAAB-14 defaults to a busbar limit of 8000 A

- **What:** App `0x14` changed the unit of HR 321 (and its alias HR 2099) from 0.1 A to 1 A and kept the default of 8000.
- **Expected:** a default that fits the hardware, such as the 240 A of App `0x16`.
- **Evidence:** the same currents through the busbar check of all four images: with 200 set, `0x14` trips above 160 A, and with the default it never does.
- **Verdict:** a bug, fixed in App `0x16`, which also resets the setting to 240 on an upgrade. On `0x14`, set HR 321 by hand.
- **Status:** confirmed in emulation; no real-unit check. See [docs/69](69-registers-by-firmware.md).

## Q50 — 18kPV App 0x1E and up acknowledge writes to locked settings without storing them

- **What:** without a service code, HR 17-19 and 170 refuse a write. But a write to HR 0 bits 5-7, HR 1 bits 3, 8, 14 and 15, HR 2-6 and HR 11 bits 0, 2 and 3 gets the normal reply, and nothing happens.
- **Expected:** an exception, as for the others.
- **Evidence:** the same write frames on App `0x1C` and all three `0x1E` builds in emulation.
- **Verdict:** likely deliberate as a lock, but the reply misleads a client. Read these registers back after a write.
- **Status:** confirmed in emulation; no real-unit check. The code depends on the serial number; how it is made wasn't worked out. See [docs/69](69-registers-by-firmware.md).

## Q51 — GridBOSS HR 2032 checks its limit the wrong way round

- **What:** HR 2032 is the second address of HR 253, the AC couple stop voltage of smart port 4. It takes only values *below* HR 252, the start voltage, and stores them. HR 253 itself wants at least 2.0 V *above* HR 252.
- **Expected:** the same rule at both addresses, as for ports 1-3 (HR 2026, 2028, 2030).
- **Evidence:** writes on all four images in emulation; the write handler is at `0x0800EDC0` on `IAAB-16xx_20250925_APP_preENC`. With HR 252 at 50.0 V, HR 2032 takes 40.0-49.9 V (on App `0x11` from 0) and HR 253 then reads the wrong value.
- **Verdict:** a bug. A client must write HR 253. EG4 Connect uses the second addresses, so it can't set a sensible stop voltage for port 4 (inferred, not tried).
- **Status:** confirmed in emulation; no real-unit check. See [docs/78](78-setting-dependencies.md).

## Q52 — 12000XP and 6000XP current limits overflow and take very large values

- **What:** HR 101, 102 and 168 take values from 32768 up: with a limit of 250 A also 32768-33018. In a parallel system HR 101 and 102 also take 6554-16627 and 32768-55948.
- **Expected:** exception 3 for anything above the limit.
- **Evidence:** all windows measured on every image in emulation; 6000XP App `0x0A` and `0x0B` don't have it. The bands fit a check that multiplies the value by 10 in 16 bits (inferred).
- **Verdict:** a bug. A client must check the limit itself. What the unit then does with such a current wasn't run.
- **Status:** confirmed in emulation; no real-unit check. See [docs/78](78-setting-dependencies.md).

## Q53 — A generator run behind a GridBOSS leaves the grid frequency limits at 45/65 Hz

- **What:** with GridBOSS enable on (HR 226 bit 10), the App writes 45.00/65.00 Hz to HR 27/28, 42/43, 46/47 and 50/51, and 100 to HR 67, when the DSP starts to report the generator as the
  source. Nothing puts the old values back when the generator stops. No Modbus write is involved, and there is no warning.
- **Versions:** 18kPV App `0x1E`-`0x2A` and XR 60 App `0x06` and `0x07`. Not 18kPV App `0x0A`-`0x1C`.
- **Expected:** the limits from before the generator run, once back on the grid. The wide window while the generator runs looks intended.
- **Evidence:** emulated on all of these images (parser at `0x08010bf8` on App `0x2A`, `0x080152a8` on `0x1E`, `0x080197b0` on XR 60 `0x07`). End to end with App `0x2A` and DSP `0x2B`, from the
  GridBOSS CAN frame to the trip routine `0x896c9`: before, 55 and 63 Hz trip on the third call; afterwards, back on the grid, 55-64 Hz don't trip in 1500 calls. HR 226 bit 10 was set in RAM for the test.
- **Persistence:** the change itself isn't saved, but the next saved setting in the same block saves it too (tried with HR 64). A power cycle before that probably undoes it (inferred).
- **Recovery:** write the eight limits again, set HR 91 to 50 and back to 60, or HR 11 = 2 (factory defaults). Writing HR 91 = 60 over 60, or clearing HR 226 bit 10, doesn't help.
- **Verdict:** a bug. A client should check the eight limits after a generator run. Our firmware should restore them.
- **Status:** confirmed in emulation; no real-unit check. The safety CPU may have limits of its own; its firmware isn't available.

## Q54 — Micro-grid on and off again leaves the grid frequency limits open and anti-islanding off

- **What:** setting HR 110 bit 2 overwrites the eight frequency limits with 45.00/65.00 Hz (known, [Q27](#q27--cross-register-hr-write-rules-one-sided-checks-silent-rewrites-a-region-lock)).
  Clearing the bit doesn't bring them back. HR 21 bits 2, 4 (anti-islanding) and 15 are cleared too, and stay cleared: at the write on 18kPV App `0x0A`-`0x17` and GridBOSS, where bit 13 (GFCI)
  goes as well, and at the next start with the bit on from 18kPV App `0x18` and on the XR 60.
- **Versions:** all 18kPV, XR 60 and GridBOSS images.
- **Expected:** the limits and switches from before.
- **Evidence:** emulated on every image; the full on, restart, off, restart sequence on 18kPV App `0x1B`, `0x1C`, `0x25`, `0x2A` and XR 60 App `0x07`: HR 21 goes from `0xf255` to `0x7241`. With XR 60 App `0x07`
  and DSP `0x09`, 46-64 Hz then doesn't trip.
- **Recovery:** HR 11 = 2, or rewrite the limits and HR 21. From 18kPV App `0x18` and on the XR 60, HR 91 to 50 and back also restores the limits, but not HR 21.
- **Verdict:** a bug.
- **Status:** confirmed in emulation; no real-unit check.

## Q55 — GridBOSS link lost during an outage leaves the inverter's grid trips off

- **What:** while a GridBOSS reports off-grid, the DSP skips its own grid voltage, frequency and grid-loss trips. If the CAN link is then lost, the flag for this (`0x11ec5` bit 6) stays set, so the trips stay off
  until a GridBOSS frame clears it. With HR 226 bit 10 off (the default) the XR 60 gives no warning.
- **Versions:** 18kPV DSP `0x1E`-`0x2B` and XR 60 DSP `0x08` and `0x09`. Not 18kPV DSP `0x1C` and older.
- **Expected:** a lost link clears the flag along with the others.
- **Evidence:** the clean-up at `0x989a9` (18kPV DSP `0x2B`) masks out other flags but not this one. Emulated on 18kPV `0x2B` and XR 60 `0x09`: 50 V, 300 V, 55 Hz and 65 Hz trip normally and never trip with the
  flag stuck. The other versions have the same code pattern (static).
- **Limits:** the GridBOSS's own grid checks still open its relay, and in emulation (App `0x16`) it closes the grid relay only onto a dead bus. The inverter still checks the grid before it connects. That it can run
  on-grid with the flag stuck is inferred. With HR 226 bit 10 on, the XR 60 stays off-grid and warns.
- **Verdict:** a bug.
- **Status:** the lost trips are confirmed in emulation; no real-unit check.

## Q56 — A failed GFCI self-test turns leakage protection off until restart

- **What:** if the leakage-sensor self-test before connecting fails, the DSP marks the test as done, sets an internal fault bit and skips the leakage check from then on. The inverter can still connect. The only trace
  is in IR 6 (bit 0 on the 18kPV, the low byte on the XR 60); IR 60-63 show nothing.
- **Versions:** 18kPV DSP `0x1C` and `0x2B`, XR 60 DSP `0x08` and `0x09`; probably 18kPV `0x26`. Other 18kPV versions weren't checked.
- **Expected:** a fault that keeps the inverter from connecting.
- **Evidence:** emulated on 18kPV `0x2B` (`FUN_0008ce36`) and XR 60 `0x09` (`0x8caab`). With the same large leakage, the `0x2B` trips on the first check after a passed test and never in 200 checks after a
  failed one. 18kPV `0x1C` (`FUN_0008c0d8`) is emulated too, ARM and DSP together: with a broken test coil the unit feeds in,
  IR 6 bit 0 is set, and a residual current that stops it otherwise doesn't (`test_a_broken_residual_current_sensor_is_only_a_bit`). XR 60 `0x08` is static. Nothing in DSP `0x2B` clears the bit until a restart.
- **It doesn't take a broken sensor (2027-01).** After a leakage trip (W021) the sensor is tested again at once. If the leak ends during that test (2.0 and 4.5 s after the trip were run), the healthy sensor fails it.
  `2A`/`2B` then feeds in again and ignores a second large leak. A small standing leak that ends during the first test does the same. `1B`/`1C` and `1E`/`1E` fail the test too, but stay stopped: that a failed test clears
  the trip came with DSP `25` ([changelog](changelog/18kpv.md)), which wasn't run. Emulated: `test_leakage_protection_survives_a_leak_that_ends` in [`test_regressions_factory_only.py`](../tests/test_regressions_factory_only.py).
- **Verdict:** a bug, unless separate hardware or the safety CPU covers it, which can't be seen from here.
- **Status:** confirmed in emulation; no real-unit check.

## Q57 — HR 203 takes unlisted grid codes, and the next power cycle then wipes every setting

- **What:** on a non-US unit (HR 1 bit 3 = 0), HR 203 accepts codes past the end of its table. The start-up check rejects the stored code and loads full factory defaults, which are those of a US unit (HR 1 bit 3 = 1,
  HR 203 = 0).
- **Versions:** 18kPV App `0x0A` and `0x0D` take 25-35, `0x0E`-`0x26` and XR 60 `0x06`/`0x07` take 26-36, 18kPV `0x27` and `0x2A` take 28-37. App `0x20` couldn't be run. US units refuse these codes. GridBOSS stores
  them, but its start-up wasn't run.
- **No way back over Modbus** from 18kPV App `0x1E` and on the XR 60: HR 1 bit 3 is locked there ([Q50](#q50--18kpv-app-0x1e-and-up-acknowledge-writes-to-locked-settings-without-storing-them)), the non-US codes
  are then refused, and HR 11 = 2 keeps the US setting. It needs the service code. On App `0x1B`, HR 1 bit 3 can be cleared again.
- **Expected:** exception 3 at the write.
- **Evidence:** emulated write and cold start on every image above; the attempts to undo it on 18kPV App `0x1B`, `0x25`, `0x2A` and XR 60 `0x07`.
- **Verdict:** a bug. A client must only write codes that are in the firmware's list.
- **Status:** confirmed in emulation; no real-unit check.

## Q58 — Writing HR 0 alone with function 0x10 puts the frame's CRC into HR 1

- **What:** the function `0x10` handler takes HR 0 with a count of 1, but always stores two registers. HR 1 gets the next two bytes of the frame, which are its CRC.
- **Versions:** all 18kPV, XR 60 and GridBOSS images.
- **Effect:** on 18kPV App `0x0A`-`0x1C` and GridBOSS, HR 1 bit 3 (US or not) flips about half the time. On App `0x17`-`0x1C` a US unit then gets a 50 Hz table (59.5-60.1 Hz becomes 47.5-51.5 Hz). On `0x17`, `0x1B`
  and `0x1C` that survives a restart, and writing HR 1 back alone doesn't undo it: write HR 203 and HR 91 again too. From App `0x1E` and on the XR 60 bit 3 is locked, and only bits such as the meter choice change.
- **Expected:** one register written, or an exception.
- **Evidence:** emulated on every image with valid frames for 40 serial numbers (handler `0x08020b8e` on App `0x1B`, `0x08047cb8` on `0x2A`, `0x08056880` on XR 60 `0x07`, `0x08016b06` on GridBOSS `0x16`). Writing HR 0
  and HR 1 together (count 2) is fine.
- **Verdict:** a bug. A client must use function `0x06`, or a count of 2.
- **Status:** confirmed in emulation; no real-unit check.

## Q59 — XR 60 App 0x07 keeps the last battery limits after a BMS silence, and ignores the BMS until reboot

- **What:** with battery brands 0, 2, 6, 8 and 18, about 60 s without a CAN frame makes the App switch to an RS485 BMS, but this version has no RS485 BMS task. The last charge and discharge permissions and limits
  stay in force, no loss is flagged, and CAN frames from the BMS are ignored until a restart, even ones that forbid charging.
- **Expected:** permissions cleared after the loss, and the new values taken when the BMS is back, as in App `0x06` and 18kPV App `0x2A`.
- **Evidence:** emulated (CAN task `08034cf8`): after the silence the DSP is still told 150 A with both permissions; a BMS that comes back with 0 A and both forbidden changes nothing. The 60 s is inferred from the
  wait time. Brands 1, 3, 14, 17, 19 and 21 are fine.
- **Limits:** the App's default is brand 3, which is not affected. Which brand real units use wasn't checked. The DSP's own pack voltage limits stay in place (static).
- **Verdict:** a regression in App `0x07`.
- **Status:** confirmed in emulation; no real-unit check.

## Q60 — E025 can't clear below 0 °C

- **What:** once raised, the temperature fault E025 stays on while the hottest sensor is below 0 °C. The clear test compares a signed temperature as unsigned.
- **Versions:** 18kPV DSP `0x1E`-`0x2B` and XR 60 DSP `0x08` and `0x09`. Not 18kPV DSP `0x1C` and older, the 12000XP or the 6000XP.
- **Expected:** the signed compare of DSP `0x1C`, which clears at -10 °C.
- **Evidence:** `FUN_000a14c9` on 18kPV DSP `0x2B`, emulated against `0x1C`: `0x2B` stays on at -10 and -1 °C and clears at 0 °C. A spread of 20 °C between sensors, with the coldest at -5 °C or below, can raise it on the
  18kPV while PV input is active. Other versions by their code pattern.
- **Effect:** the inverter probably stays off, backup power included, until it warms up or restarts (static and inferred).
- **Verdict:** a bug, and a regression at DSP `0x1E`.
- **Status:** confirmed in emulation; no real-unit check.

## Q61 — 6000XP App 0x0A-0x0D: any HR 0 write resets the battery limits

- **What:** every write of HR 0, even of the value it already has, loads battery defaults into HR 99, 101, 102, 105, 168 and 198; on `0x0A` and `0x0B` also HR 147, and on `0x0D` also HR 227 and 228. For example, on `0x0D`
  HR 101 goes from 60 to 125 A, HR 102 from 70 to 140 A and HR 105 from 40 to 15 %.
- **Expected:** a reset only when the battery type changes, if at all. 6000XP App `0x10` and up and all 12000XP versions leave them alone when the value doesn't change.
- **Evidence:** emulated on all 6000XP images.
- **Verdict:** a bug. A client should read these registers before a write to HR 0 and put them back afterwards.
- **Status:** confirmed in emulation; no real-unit check.

## Q62 — HR 17 = 1 silently stops arc faults from latching

- **What:** HR 17, which isn't in the Modbus PDF, takes 1 without a lock. The PV arc alarm then never latches, with no sign of it. The setting survives a restart. While it is on, any HR 0 write also loads defaults.
- **Versions:** 12000XP App `0x03`-`0x07` and 6000XP App `0x0D` and up. 6000XP `0x0A`-`0x0C` still latch.
- **Evidence:** emulated on all images: arcs of 900 on every channel latch nothing (`FUN_0803d90c` on 12000XP App `0x07`).
- **Recovery:** HR 17 = 0, or factory defaults (HR 11 bit 1).
- **Verdict:** probably a service switch. A client must not write HR 17.
- **Status:** confirmed in emulation; no real-unit check.

## Q63 — 12000XP and 6000XP lead-acid equalization never ends by its timer

- **What:** the hour counter that HR 151 is compared with never advances, so equalization goes on past the set time.
- **Versions:** 12000XP App `0x03`-`0x07` and 6000XP App `0x0A`-`0x15`.
- **Expected:** equalization ends after HR 151 hours.
- **Evidence:** `FUN_08034158` on 12000XP App `0x07` counts an hour after 18000 passes of a sub-counter (`0x2000dae6`) that is only ever set to 0. Emulated on 12000XP `0x07` and 6000XP `0x15`: with HR 151 = 1 the stage
  is still on after what would be 3 hours.
- **What does end it:** HR 151 = 0, charging stopping (such as at night), a high load, or a restart. The voltage is still held at HR 149. HR 151 = 0 is the default, so only those who turned it on are affected.
- **Verdict:** a bug.
- **Status:** confirmed in emulation; no real-unit check.

## Q64 — The anti-islanding disturbance can fade to nothing on a noisy grid

- **What:** from the fifth frequency event of a grid session, each event lowers the ceiling of the active anti-islanding disturbance by one. Only a DSP start sets it back to 200. At 0 there is no disturbance, while HR 21
  bit 4 still reads on.
- **Versions:** 18kPV DSP `0x09`-`0x2B`, XR 60 DSP `0x08` and `0x09`.
- **Expected:** the ceiling recovers once the grid is quiet, or on a new connection.
- **Evidence:** the decrement at `0x83095` and the only reset, in the start-up code, on 18kPV DSP `0x2B`. Emulated there with a very noisy grid: 0 after about 3400 cycles, with the inverter state held by hand. 600 clean
  cycles and HR 21 bit 4 off and on don't restore it. Other versions by their code pattern.
- **Limits:** voltage and frequency trips still work. Lowering the disturbance may be meant to avoid nuisance trips.
- **Verdict:** the missing recovery is probably a bug.
- **Status:** confirmed in emulation; no real-unit check.

## Q65 — 12000XP E020 (LOAD connection fault) can never fire

- **What:** the DSP check for a source wired to the LOAD terminals reports "done" and "passed" without looking.
- **Versions:** 12000XP DSP `0x03`-`0x09`. The 6000XP's check works.
- **Expected:** E020, as the manual lists it.
- **Evidence:** `FUN_0009d88f` on DSP `0x09`. Emulated: 120 or 240 V on the LOAD terminals in standby raises nothing, where 6000XP DSP `0x15` raises the fault. `0x03`-`0x07` by the same instructions (static).
- **Effect:** an off-grid start isn't blocked by this check. That the inverter then drives into the other source is inferred, and a check on the ARM side isn't ruled out.
- **Verdict:** still to decide; it may have been taken out on purpose.
- **Status:** confirmed in emulation; no real-unit check.

## Q66 — 18kPV and XR 60 factory reset turns PV arc-fault detection off

- **What:** HR 11 = 2 clears HR 179 bit 12 on every 18kPV and XR 60 App version but 18kPV `0x25`, which leaves it on for US units.
- **Expected:** protection on after a reset, or left as it was.
- **Evidence:** emulated on every archived image of both models, with a US unit: bit set, reset, read back.
- **Recovery:** set HR 179 bit 12 again; every version takes it over Modbus.
- **Verdict:** check HR 179 bit 12 after every factory reset.
- **Status:** confirmed in emulation; no real-unit check.

## Q67 — 6000XP updated from App 0x0A-0x0C keeps the old arc-detector channels

- **What:** HR 602 picks the PV channels that can raise an arc alarm. Its default is 5 (channels 1 and 3) on App `0x0A`-`0x0C` and 10 (channels 2 and 4) from `0x0D`. An update keeps the stored 5, so an updated unit
  watches the opposite pair from a new one.
- **Expected:** the update moves the setting to the new default, if the default was changed to match the hardware.
- **Evidence:** emulated: settings saved by `0x0C`, then a cold start of `0x0D`, `0x10`, `0x12`, `0x14` and `0x15`. HR 602 stays 5; an arc of 900 on channels 2 and 4 latches nothing, and on 1 and 3 it does. With HR 602 =
  10 it is the other way round.
- **Effect:** if the inputs are wired to channels 2 and 4, as the later default suggests, an updated unit misses every arc (inferred). Which channels are wired on a real unit isn't known.
- **Recovery:** HR 602 = 10 (the new default), or 15 for all four channels. A factory reset (HR 11 bit 1) also sets 10.
- **Verdict:** probably a bug. Read HR 602 on a 6000XP that was updated from one of these versions.
- **Status:** confirmed in emulation; no real-unit check. See also [Q20](#q20--afci-pv-arc-cant-be-switched-on-over-modbus-default-mask-watches-ch2ch4-only-hr-180-unchecked-and-signed).

## Q68 — 12000XP and 6000XP battery-voltage calibration (HR 4100) is unlocked and can't be read back

- **What:** a single write to HR 4100, which isn't in the Modbus PDF, sets the gain of the battery-voltage reading. The value written is the true voltage in 0.1 V, and any that puts the gain within about ±10 % is taken.
  No service code is needed, the register reads 0 afterwards, and the gain survives a restart and a factory reset (HR 11 bit 1).
- **Versions:** all 12000XP and 6000XP images.
- **Expected:** a lock, or at least a value that can be read back.
- **Evidence:** emulated with a reading of 53.0 V: 12000XP App `0x07` takes 47.8-58.3 V and refuses 47.0 and 58.4 V; writing 48.0 V changes the gain from 1024 to 927. In 12000XP DSP `0x09` the gain (`0xac71`, limited to
  922-1126) scales the battery voltage (`0xa95d`) that the 63 V and 38 V trips compare (static).
- **Effect:** with the lowest gain the 63 V trip would act at about 70 V, and charging would overshoot in the same proportion (inferred).
- **Recovery:** write HR 4100 again with the voltage from a meter.
- **Verdict:** a client must not write HR 4097 and up, and a register scanner must not write there either.
- **Status:** the write is confirmed in emulation, the DSP side is static; no real-unit check.

## Q69 — 18kPV App 0x1E, 0x1F and 0x20 can't read their own settings backup

- **What:** the App keeps a copy of the settings in its internal flash, for when the main copy in the SPI flash is bad. These versions save it at `0x0807c000` but look for it at `0x0803f800`, which is inside the App.
- **Expected:** one address for both, as in `0x1C` and older (`0x0803f800`) and `0x21` and newer (`0x0807c000`).
- **Evidence:** emulated cold start with a good copy at `0x0807c000`: all six images of these versions read only `0x0803f800` and load defaults, and all `0x21` images load the copy. The save address is static (`0x08040082` on
  `0x1E` and `0x1F`, `0x08025a62` on `0x20`).
- **Effect:** only when the main copy is bad. The unit then falls back to factory defaults, grid protection included.
- **Verdict:** a bug, fixed in App `0x21`.
- **Status:** confirmed in emulation; no real-unit check.

## Q70 — 18kPV and XR 60 never notice a lost BMS with battery brand 5

- **What:** with brand 5 in HR 0 bits 10-14, the App accepts the battery's CAN frames but has no timeout for them. When they stop, the charge and discharge permissions and the SOC keep their last values and no loss is flagged.
- **Versions:** 18kPV App `0x1B` and `0x2A`, XR 60 App `0x06` and `0x07`; other 18kPV versions weren't run.
- **Expected:** permissions cleared, as with brand 1 on all four images.
- **Evidence:** emulated on those four images: after more than 600 silent waits of the CAN task (about 60 s, inferred) both permissions stay on and the SOC stays at 50 %. When the frames return, the new values are taken.
- **Verdict:** a bug. The DSP's own battery voltage limits aren't affected.
- **Status:** confirmed in emulation; no real-unit check. Compare [Q59](#q59--xr-60-app-0x07-keeps-the-last-battery-limits-after-a-bms-silence-and-ignores-the-bms-until-reboot).

## Q71 — 6000XP App 0x12 loses HR 176 and HR 177 at every restart

- **What:** the grid input limit (HR 176) and the generator power limit (HR 177) go back to their maximum, 9.0 kW and 7370 W, at every start.
- **Expected:** the saved values, as on every other version that has them.
- **Evidence:** emulated save and cold start on all 6000XP and 12000XP images: HR 176 = 30 and HR 177 = 5000 come back as 90 and 7370 on `0x12` only.
- **Effect:** a limit set for a small generator or a weak grid connection is silently gone after a restart.
- **Which units:** only rating codes 1, 6 and 7 (HR 0 bits 5-7). With codes 2-5, the default 4 among them, both values survive (emulated, codes 1-7). HR 176 is also lost with any code when it is 0 or 9990.
- **Verdict:** a bug, fixed in App `0x14`. On `0x12`, write both again after each restart.
- **Status:** confirmed in emulation; no real-unit check.

## Q72 — 18kPV and XR 60: a read inside HR 500-723 starts at 500 or 612, whatever start was asked for

- **What:** in requests with a serial number, a read that starts anywhere in 501-611 is answered with the values from HR 500 on, and one that starts in 613-722 with those from HR 612 on. There is no error.
  In standard Modbus the start counts for 500-611, but 612-723 (556-723 on 18kPV App `0x1E`) returns what the last reply left in the buffer.
- **Versions:** 18kPV from App `0x1E`, XR 60 App `0x06` and `0x07`.
- **Expected:** the values of the registers that were asked for.
- **Evidence:** emulated on all of these images: each register marked, every start with 1 and 10 registers.
- **Verdict:** a bug. A client should read 500-611 and 612-723 as whole blocks.
- **Status:** confirmed in emulation, and again by a second check made without knowing this answer; no real-unit check.

## Q73 — 18kPV and XR 60: a read that starts at HR 248 gets no reply the first time

- **What:** with HR 1 bits 1-2 = 1 (WattNode meter), a read that starts exactly at HR 248 gets no reply and starts a query to the meter. A later one returns the meter's four values once, or exception 3 if the query failed.
  A read from HR 247 or lower returns 0 for the same registers and asks nothing.
- **Versions:** 18kPV App `0x1E` to `0x2A`, XR 60.
- **Expected:** a reply to every read, and the same value from every start.
- **Evidence:** emulated on all of these images. The meter's answer was put in RAM; no meter was emulated.
- **Verdict:** odd on purpose, it seems. A client that counts a missing reply as a lost link shouldn't start a read there.
- **Status:** confirmed in emulation; no real-unit check.

## Q74 — 18kPV and XR 60: a read across register 5000 returns the previous reply's data

- **What:** a read that starts below 5000 and runs past it is accepted, and carries whatever the reply buffer held before, also for registers that exist. Input and holding registers alike.
- **Versions:** 18kPV from App `0x0E`, XR 60 `0x06` and `0x07`. App `0x2A` refuses it when the request has a serial number.
- **Expected:** exception 3, or the right values.
- **Evidence:** emulated on all of these images, and on the XR 60 repeated with a second program: after a read of HR 0-39, a read of 10 registers from 4995 returned HR 0-9.
- **Verdict:** a bug. A client should start a new read at 5000.
- **Status:** confirmed in emulation; no real-unit check.

## Q75 — GridBOSS: long input reads come back with a wrong length, or wrong data past 499

- **What:** up to 150 input registers are accepted, but the byte count has only 8 bits, so 150 registers say 44 bytes. On App `0x13` to `0x16` a read that starts below 500 and runs past 499 returns old or shifted data from IR 500 on.
- **Expected:** exception 3 above 127 registers, and a register's own value from every start. 18kPV App `0x0A` and `0x0D` have no limit at all and wrap the same way.
- **Evidence:** emulated on all four images, with every start on `0x16`.
- **Verdict:** a bug. A client should ask for 127 at most and start a new read at IR 500.
- **Status:** confirmed in emulation; no real-unit check.

## Q76 — 12000XP and 6000XP: energy totals go on counting after the DSP falls silent

- **What:** the App adds up energy from the last power it got. When the DSP falls silent, the powers stay at their last value and the totals (IR 28-59) go on rising. IR 60 bit 0 is set after 5 s.
- **Expected:** no counting without data. The 18kPV and XR 60 set the powers to 0 after 3 s, and their totals stop.
- **Evidence:** emulated: the images' own tasks ran 40 s with every port silent, on App `0x07` (12000XP) and `0x12` (6000XP).
- **Verdict:** a bug, small in practice, since the unit reports a fault.
- **Status:** confirmed in emulation, and again by a second check made without knowing this answer; no real-unit check.

## Q77 — 18kPV, 12000XP, 6000XP: the battery's last SOC and voltage stay for good when the battery falls silent

- **What:** nothing clears IR 4, IR 5 or the battery words in IR 81-84 and 97-106. Only IR 62 bit 0 and IR 95 bits 0-1 (which go to 0) tell, 60 to 70 s after the last frame.
- **Expected:** a value that says that it isn't known.
- **Evidence:** emulated: 70 s of the images' own tasks on 18kPV App `0x1B` and `0x2A`, XR 60 `0x07`, 12000XP `0x07`, 6000XP `0x12` and `0x15`. With battery brand 5 on the 18kPV and XR 60 not even the flag comes
  ([Q70](#q70--18kpv-and-xr-60-never-notice-a-lost-bms-with-battery-brand-5)).
- **When the SOC does go to 0:** on the XR 60 (Q105), after a restart until the battery's first frame, and on a 12000XP or 6000XP in parallel with
  *Battery shared* (HR 110 bit 3) on when no other unit sends a battery. An 18kPV slave also goes to 0 some time after its master is gone.
- **Checked again 2026-12:** the battery lost on every archived App: 12000XP `0x03`-`0x07`, 6000XP `0x0A`-`0x15`, 18kPV `0x0A`-`0x2A`, each a unit alone. All keep SOC and voltage.
  No DSP ran in it, and no real unit was tried.
- **Verdict:** a client should treat the SOC as unknown while IR 62 bit 0 is set.
- **XR 60:** different, see Q105. An earlier run found the same there, but it used battery brand 0, which never notices a loss on that model.
- **Status:** confirmed in emulation, and again by a second check made without knowing this answer; no real-unit check.

## Q78 — 18kPV: the frequency slopes HR 136 and HR 193 are per 0.6 Hz, not per Hz

- **What:** HR 136 = 40 takes away 66.7 % of the rated power per Hz, not 40 %. HR 193 works the same way.
- **Expected:** the unit in the Modbus PDF, % of rated power per Hz. The XR 60 does the same ([docs/61](61-xr60-dsp-emulator.md)).
- **Evidence:** emulated on DSP `0x1C` and `0x2B`, with the routine run alone.
- **Verdict:** the PDF's unit is wrong by a factor of 0.6. This is a grid setting; leave it to the installer.
- **Status:** confirmed in emulation; no real-unit check.

## Q79 — 12000XP and 6000XP: with an App and DSP that don't match, the DSP loses the battery type

- **What:** the App's settings block carries a format number. A DSP that doesn't know the number takes the battery type (HR 0 bits 8-9) as 0, and its own low battery cut-off and warning stop working. HR 0 still reads back as written.
- **Versions:** App `0x07` with DSP `0x08`, and App `0x05` or `0x06` with DSP `0x09` (12000XP); App `0x12` or later with DSP `0x11`, and App `0x10` with DSP `0x12` (6000XP).
- **Expected:** the DSP keeps the last type, or a fault bit shows the mismatch.
- **Evidence:** emulated: every format number 0-9 into four DSP parsers, with the matching pairs as controls.
- **Verdict:** real in the code. Whether any unit runs such a pair, as after half an update, isn't known. Update App and DSP together.
- **Status:** confirmed in emulation; no real-unit check.

## Q80 — GridBOSS: standard Modbus can't read HR 2101, and returns other data without an error

- **What:** the standard Modbus read handler fills in only HR 0-499 and 4500-4999. For HR 2000-2499 and 4097-4199 it sends what the last reply left in its buffer, with a good CRC. Writes work.
- **Expected:** the register's value, as with the dongle's framing (with a serial number), or exception 3.
- **Evidence:** emulated on App `0x11`, `0x13`, `0x14` and `0x16`: HR 2101 read as HR 64 after a read of HR 64, and as HR 7 after a read of HR 7, whether it held 0 or 0x155. The dongle's framing read it right. The handler's code shows the same two ranges.
- **Verdict:** a bug. A client that reads HR 2101 this way, changes one bit and writes it back also overwrites the other ports' bits and the busbar protection bit. lxp-esphome did so up to 1.11.
- **Status:** confirmed in emulation; no real-unit check.

## Q81 — 12000XP and 6000XP: the dongle port changes between two framings by itself

- **What:** the port starts in the dongle's framing. After three standard requests in a row without a reply, it answers only standard Modbus. Five requests in a row with a bad CRC, or in the dongle's framing, change it back. Requests less than about 0.1 s apart don't count.
- **Expected:** both framings at any time, as on the other models.
- **Evidence:** emulated on App `0x07` (12000XP) and `0x12` (6000XP), `tools/wirelab/modbus_probe.py`.
- **Verdict:** intended, but a standard client loses its first three requests after every restart.
- **Status:** confirmed in emulation; no real-unit check. Older App versions weren't run.

## Q82 — 12000XP and 6000XP: a refused write in standard Modbus gets a malformed exception

- **What:** the reply has the 2-byte register before the exception code: 7 bytes instead of 5. Refused reads have the right form.
- **Expected:** address, function + 0x80, code, CRC.
- **Evidence:** emulated: HR 64 = 251 gets `01 86 00 40 03` and the CRC.
- **Verdict:** a bug. A normal client sees a bad CRC and a timeout instead of a refusal.
- **Status:** confirmed in emulation; no real-unit check.

## Q83 — All inverters: a refused multiple write (0x10) can be stored in part

- **What:** the 12000XP and 6000XP store the registers before the refused one. The others keep the clock bytes before the bad one. In standard Modbus, 18kPV App `0x2A` and the XR 60 store every other value. With a wrong byte count the 18kPV, XR 60 and GridBOSS report exception 3 but set the clock all the same. On the 12000XP and 6000XP, a register count above the data takes the CRC bytes as values.
- **Expected:** all or nothing.
- **Evidence:** emulated on six images.
- **Verdict:** a bug. After an exception, read the registers back.
- **Status:** confirmed in emulation; no real-unit check.

## Q84 — GridBOSS acknowledges writes to numbers that have no register

- **What:** HR 400, 499, 3000 and 65535 get a normal reply.
- **Expected:** exception 3, as on the 18kPV and XR 60.
- **Evidence:** emulated on App `0x16`. In the same run a value out of range in HR 64 was refused.
- **Verdict:** a bug. A reply proves nothing here; read the register back.
- **Status:** confirmed in emulation; no real-unit check.

## Q85 — 12000XP and 6000XP: the Green function works at a few watts, not at 60 W

- **What:** with HR 110 b14 on and no grid, the output goes off after 10 s under 2.5 W (12000XP) or 1.0 W (6000XP). It then comes on for 0.2 s every 3 s to look for a load.
- **Expected:** 60 W for 10 minutes, by the 6000XP manual.
- **Evidence:** emulated on DSP `0x09` and `0x12`. Never with the bit off or on grid. The watts assume 0.1 W per count.
- **Verdict:** the manual doesn't match the firmware. A few LED lamps keep the output on.
- **Status:** confirmed in emulation; no real-unit check.

## Q86 — Neutral-ground bond, HR 226 b4: dynamic, not static

- **What:** the relay output closes only while the inverter makes its own supply, and opens when the grid relay closes, or on the 12000XP and 6000XP the generator relay. Only the parallel master does it. On the 18kPV it needs DSP `0x17` and a board with the strap for it.
- **Expected:** a static bond, by the 12000XP manual.
- **Evidence:** emulated on 12000XP DSP `0x09`, 6000XP `0x12` and 18kPV `0x1C`. That the pin drives the bond relay is inferred from the setting and its logic.
- **Verdict:** the manual doesn't match. Have an electrician decide on the setting; don't rely on this note for safety.
- **Status:** confirmed in emulation; no real-unit check.

## Q87 — SOH and capacity mislead with lead-acid

- **What:** with lead-acid the 12000XP and 6000XP read SOH as 0 %. On the 18kPV SOH and IR 97 are 0 or the last lithium battery's values until a restart, and the set capacity (HR 204) isn't served there.
- **Expected:** no value, and the capacity that was set, as in IR 97 of the 12000XP.
- **Evidence:** emulated: the App's battery task with each battery type, on 12000XP App `0x07`, 6000XP `0x12` and 18kPV `0x1B`.
- **Verdict:** a client should show SOH only with a lithium battery.
- **Status:** confirmed in emulation; no real-unit check.

## Q88 — 18kPV App 0x1B: the default of HR 61 gives no reactive power

- **What:** the DSP uses HR 61 only from 1 to 80. The factory value is 100, so HR 59 = 4 or 5 gives 0 var until HR 61 is written.
- **Expected:** some reactive power, or a default in range.
- **Evidence:** emulated: 40 gives 4800 var on a 12 kW unit; 100 and 0 give 0.
- **Verdict:** a bug in the defaults.
- **Status:** confirmed in emulation; no real-unit check.

## Q89 — 18kPV Charge last: the battery may get no PV all day

- **What:** with HR 110 b4 on, PV goes to the house and then to the grid. The battery gets some only once the output is within about 50 W of its limit.
- **Expected:** the battery charges once loads are served.
- **Evidence:** emulated on App `0x1B` with DSP `0x1C`: 0 W allowed at 11.9 of 12 kW, all at 11.96.
- **Verdict:** as designed, but on a day that never reaches the limit the battery gets no PV.
- **Status:** confirmed in emulation; no real-unit check.

## Q90 — 18kPV: house load and AC-coupled power freeze while the inverter's screen shows a settings page

- **Area:** IR 114 and IR 153; IR 170 with AC coupling on (HR 179 bit 11).
- **Observed:** they are worked out by the code that fills the inverter's own screen, and only for certain pages (6, 8, 12-16, 35, 48, 49). On any other page they keep the last value; IR 27 beside them stays live.
- **Expected:** the same value whatever the screen shows.
- **Evidence:** emulated, App `0x0D`, `0x0E`, `0x1B`, `0x2A` (page 8 not on `0x0D`), all tasks running, pages 0-63 (`lcdpages.py`).
- **Verdict:** real in the code. How long a real screen stays on a settings page isn't known.
- **Status:** confirmed in emulation; no real-unit check.

## Q91 — 18kPV: a 0 written to the GridBOSS bit comes back on

- **Area:** HR 226 bit 10, HR 110 bit 15.
- **Observed:** while the DSP (0x1D or later) reports a GridBOSS, the App sets HR 226 bit 10 and clears HR 110 bit 15. A write of 0 is acknowledged and undone within a second.
- **Expected:** a refusal, or the value as written.
- **Evidence:** emulated on App `0x1E` and `0x2A` (`settings.py dspwrites`); not on `0x1C`, nor with DSP `0x1C`.
- **Verdict:** probably meant as automatic detection.
- **Status:** confirmed in emulation; no real-unit check.

## Q92 — 18kPV: the clash check of HR 233 bits 13-15 looks at the wrong field

- **Area:** HR 233 bits 13-15 and bits 4-7, App `0x1E`.
- **Observed:** while the DSP reports a port in use, 1 or 2 in bits 13-15 is refused, but taken if bits 4-7 already hold the same number.
- **Expected:** the new value compared with the old bits 13-15.
- **Evidence:** emulated with the port word put in RAM (`settings.py port`).
- **Verdict:** likely a slip. App `0x2A` refuses none of these values with the same port words.
- **Status:** confirmed in emulation; no real-unit check.

## Q93 — 18kPV: the arc board's channel 3 and 4 maxima have their bytes swapped

- **Area:** IR 151, 152 on App `0x25` and `0x26`; IR 140-143 and 149-152 on `0x0A`.
- **Observed:** 13 from the board reads 3328 (`0x0D00`).
- **Expected:** the byte order of the other registers.
- **Evidence:** emulated with a made-up arc board that answers with a valid CRC (`afci.py`).
- **Verdict:** real in the code; a client has to swap them on these versions.
- **Status:** confirmed in emulation; no real-unit check.

## Q94 — 18kPV: the arc threshold HR 180 has no effect on App 0x25 and 0x26

- **Area:** HR 180, IR 62 bit 2 (W002).
- **Observed:** the arc words are compared with HR 180 and flags are set, but nothing reads the flags. W002 never comes.
- **Expected:** the warning, as on App `0x0A`.
- **Evidence:** emulated (`afci2.py`, `bitfuzz.py`); that the flags have no reader was read.
- **Verdict:** the board or the DSP may act on its own; that isn't covered here. Don't rely on HR 180 on these versions.
- **Status:** confirmed in emulation; no real-unit check.

## Q95 — 18kPV App 0x27: a lost arc board isn't reported

- **Area:** IR 6 bit 7, IR 62 bit 1.
- **Observed:** `0x25`, `0x26` and `0x2A` report a board that doesn't answer; `0x27` doesn't even ask it unless a factory test bit is set.
- **Expected:** the same report as on the versions around it.
- **Evidence:** emulated without a board, 45 s (`afci2.py`).
- **Verdict:** real in the code for the settings tried (HR 1 bit 3 and HR 179 bit 12 on). Why isn't known.
- **Status:** confirmed in emulation; no real-unit check.

## Q96 — 12000XP and 6000XP: charging stays off for 10 minutes after its reason has gone

- **Area:** IR 95 bit 0, HR 227, HR 228, CAN 0x35C bit 7. 12000XP App `0x04`, `0x07`; 6000XP App `0x10`, `0x12`, `0x15` (`0x0A` for the battery's stop).
- **What:** after HR 227 (SOC), HR 228 (voltage), a SOC of 100 or the battery stopped lithium charging, raising HR 227 or a new permit from the battery has no effect for 30000 passes (10 minutes at 50 a second). No register says so.
- **Expected:** charging allowed again within seconds, or a visible reason.
- **Evidence:** emulated, `xp_chg_hold.py`; the stop through the tasks, the 10 minutes by calling the battery routine alone. Repeated blind through the tasks on App `0x07` and `0x12`: 611-613 s after each of the four causes, and a second stop starts the time again.
- **Verdict:** probably a wanted hold; a surprise for an automation that toggles HR 227.
- **Status:** confirmed in emulation, and again by a second check made without knowing this answer; no real-unit check.

## Q97 — 6000XP DSP `0x14`: the connect wait is off by default

- **Area:** HR 23, 24, HR 0 bit 15.
- **What:** the DSP skips both waits while HR 0 bit 15 is 1, the App's default. With 0 the waits are exact. DSP `0x15` ignores the bit.
- **Expected:** grid codes 3 and 4 wait HR 23 / 24 seconds whatever bit 15.
- **Evidence:** emulated, `dsp_wait.py`, from the Modbus write to the DSP's wait routine (run alone).
- **Verdict:** bug, or a unit variant that bit 15 names; gone in DSP `0x15`.
- **Status:** confirmed in emulation; no real-unit check.

## Q98 — 6000XP: App and DSP `0x14` / `0x15` mixed connect without a wait

- **Area:** HR 23, 24.
- **What:** App `0x12` or `0x14` with DSP `0x15` connects at once the first time and waits over 30 s after a grid loss with 12 s set. App `0x15` with DSP `0x14` (HR 0 b15 = 0) waits HR 24 the first time and not at all after a loss.
- **Expected:** the settings frame's format number should refuse the pair; both take the same number.
- **Evidence:** emulated, `dsp_wait.py`, three Apps against two DSPs.
- **Verdict:** real, only after an incomplete update.
- **Status:** confirmed in emulation; no real-unit check.

## Q99 — 6000XP App `0x0B`: IR 88-89 stuck at 0

- **What:** if CAN 0x35C comes before the first 0x359, IR 88, 89 stay 0 for 10 minutes while IR 99, 100 show the battery's warnings.
- **Expected:** the same as on the versions around it.
- **Evidence:** emulated, `xp6_hold.py`.
- **Verdict:** bug, fixed in `0x0C`.
- **Status:** confirmed in emulation; no real-unit check.

## Q100 — 6000XP App `0x0A`, `0x0B`: battery current limits ten times too large

- **What:** IR 81, 82 in 0.01 A; 50.0 A reads 5000.
- **Expected:** 0.1 A as from `0x0C`.
- **Evidence:** emulated, `bat.py limits`, through the tasks.
- **Verdict:** a client has to check HR 9.
- **Status:** confirmed in emulation, and again by a second check made without knowing this answer; no real-unit check.

## Q101 — GridBOSS App `0x16`: W006 outlives its cause by up to 120 s

- **What:** IR 124 bit 6 is only checked every 120 s. `0x11` to `0x14` clear it at once. The grid and generator relays and the AC-couple ports stay open for that time too.
- **Expected:** the same as on the versions around it.
- **Evidence:** emulated, `gb_warn.py w006`, through CAN handler and tasks.
- **Verdict:** harmless delay, but looks like a stuck warning.
- **Status:** confirmed in emulation; no real-unit check.

## Q102 — GridBOSS App `0x11`: W015 while the generator is simply off

- **What:** IR 124 bit 15 is on whenever the generator input is outside its limits. From `0x13` only after a generator that was the source has failed.
- **Expected:** the same as on the versions around it.
- **Evidence:** emulated, `gb_w015.py`, routines alone.
- **Verdict:** false warning, fixed in `0x13`.
- **Status:** confirmed in emulation; no real-unit check.

## Q103 — XR 60 App `0x07`: rating code 11 still accepts 15.5 kW in HR 66

- **What:** HR 74 and 82 end at 15.0 kW, HR 66 at 15.5.
- **Expected:** the same as on the versions around it.
- **Evidence:** emulated, `xr_rating.py`.
- **Verdict:** a limit that was missed when the rating changed; no effect shown.
- **Status:** confirmed in emulation; no real-unit check.

## Q104 — XR 60: the battery voltage reads 0.5 V too high

- **What:** IR 4 is the battery's voltage word plus 5. Without a battery frame it reads 0.5 V.
- **Expected:** the battery's own value. The 18kPV, 12000XP and 6000XP show it unchanged.
- **Evidence:** emulated, App `0x07`, brands 0, 1, 2, 3, 20, 21: 1020 gives 1025. The App stores the word times 10 (`0x080325ec`) and serves (stored + 50) ÷ 10, which adds 50 where rounding needs 5. So the word is in 0.1 V.
- **Verdict:** a bug; subtract 0.5 V, or use IR 107.
- **Status:** confirmed in emulation, and again by a second check made without knowing this answer; no real-unit check.

## Q105 — XR 60: SOC and voltage drop to 0 when the battery is lost, unlike the other models

- **What:** 60 s after the last CAN frame IR 5 low, IR 98 and IR 95 go to 0 and IR 4 to 0.5 V, with IR 62 bit 0, for brands 1, 3, 14, 17, 20 and 21. The limits, the SOH and the cells stay. With brands 0 and 2 (Q59) and 5 (Q70) nothing changes.
- **Expected:** the same on every model. The others keep the last values (Q77).
- **Evidence:** emulated: real frames, 300 s of silence, frames again; frames going on as control.
- **Verdict:** a SOC of 0 here can mean "no battery communication": look at IR 62 bit 0.
- **Status:** confirmed in emulation, and again by a second check made without knowing this answer; no real-unit check.

## Q106 — 18kPV: current and limits ten times higher than on the 12000XP and 6000XP with a Pylontech-protocol battery on RS485

- **What:** with brands 2 and 8 on RS485, the same reply gives IR 98, 81 and 82 ten times the value that the 12000XP and 6000XP give. Above 3276 units the current wraps.
- **Expected:** the same reading. If the protocol's unit is 0.1 A, as is generally said (not checked), the 18kPV is the one that is wrong.
- **Evidence:** emulated on `0x1B`, `0x2A`, 12000XP and 6000XP: current -123 gives -1230 and -123; limit 370 gives 3700 and 370.
- **Verdict:** a bug on one side. What the DSP makes of these limits wasn't checked.
- **Status:** confirmed in emulation; the unit is open.

## Q107 — 12000XP, 6000XP: a discharge current reads as +643 A with brands 9 and 20

- **What:** the battery's current loses its sign: -12.3 A reads +643.0 A in IR 98.
- **Expected:** -12.3 A, as with brand 21, whose decoder is otherwise alike.
- **Evidence:** emulated, both models: the word is divided by 10 as an unsigned number.
- **Verdict:** a bug. A reading above 327.6 A stands for itself minus 655.4 A.
- **Status:** confirmed in emulation; no real-unit check.

## Q108 — 12000XP, 6000XP: the battery voltage is a running sum with brand 23 on RS485

- **What:** IR 4 changes with every reply, although the battery sends the same cells: 12.7 V, 47.1 V, 1.9 V.
- **Expected:** the sum of the cells.
- **Evidence:** emulated, both models: the sum isn't cleared between replies.
- **Verdict:** a bug; on CAN the same brand reads right.
- **Status:** confirmed in emulation; no real-unit check.

## Q109 — Three Pylontech-protocol packs on RS485: the discharge limit comes from the charge limit

- **What:** with brand 2 and three packs, IR 82 is three times pack 1's *charge* limit. With two packs it is right. A fourth pack is ignored.
- **Expected:** the lowest discharge limit times the number of packs, as with two.
- **Evidence:** emulated, 18kPV `0x1B` and 12000XP: charge 37.0-39.0, discharge 50.0-70.0 (reply units) give 111.0 instead of 150.0. SOC and voltage are the average, current and capacity the sum.
- **Verdict:** a bug.
- **Status:** confirmed in emulation; no real-unit check. The reply's status word and packs that drop out weren't varied.

## Q110 — 18kPV, XR 60: a new battery brand shows the old battery's values

- **What:** after a write of HR 0 with another lithium brand, SOC, voltage, current, limits and cells keep the old battery's values until the new one sends its own. Registers that the new protocol never sends keep them for good.
- **Expected:** 0, as on the 12000XP and 6000XP, which clear everything at once.
- **Evidence:** emulated: brand 0 to 1, 2, 3, 5, 8, 17, 20, 28 on the 18kPV, brand 3 to 1, 2, 5, 8, 17, 20, 28 on the XR 60, 90 s each.
- **Verdict:** restart after a change of brand. A restart wasn't part of this run.
- **Status:** confirmed in emulation; no real-unit check.

## Q111 — All inverters: one missing kind of battery frame is never noticed

- **What:** when the SOC frame (`0x355`) alone stops, the SOC stays for good without any sign. The same for `0x351`, `0x356` and `0x359`. When it never comes, SOC and SOH read 0 without a sign.
- **Expected:** a time-out for each frame.
- **Evidence:** emulated, 90 s, standard set.
- **Verdict:** a stale SOC can't be told from a steady one here.
- **Status:** confirmed in emulation; no real-unit check.

## Q112 — 18kPV: the pack registers stay empty with brand 0

- **What:** the App takes the `0x4xx` pack frames only with brands 1 and 6, and only when the battery's name frame says EG4-LL or HINAESS. With brand 0, Standard, IR 5000-5119 read 0. The XR 60 takes them with 0, 1, 3 and 6; the 12000XP and 6000XP with 0, 1, 2, 6, 8, 10, 16, 17 and 19, without looking at the name.
- **Expected:** the same packs with every brand that uses the same decoder.
- **Evidence:** emulated: three packs, brands 0-29, three names on the 18kPV, two on the XR 60.
- **Verdict:** a client that finds no packs on an 18kPV should mention the brand. Pack values also stay for good after a loss on the 18kPV and XR 60.
- **Status:** confirmed in emulation; no real-unit check.

## Q113 — All inverters: a SOC above 100 is shown as it is

- **What:** bytes from 101 to 255 in the battery's SOC or SOH reach IR 5 unchanged. On the 12000XP and 6000XP a SOC of 100 or more also ends charging.
- **Expected:** a cut at 100, as on RS485 with the Pylontech protocol.
- **Evidence:** emulated, standard set.
- **Verdict:** a client should treat a value above 100 as wrong.
- **Status:** confirmed in emulation; no real-unit check. EG4's own images compute the SOC as a percentage; no value above 100 was looked for.

## Q114 — 18kPV App 0x1B and XR 60 App 0x07: a write of HR 1 is lost at the next restart

- **Area:** HR 1 (model word, high half) written alone with function `0x06`.
- **What:** it reads back and works, but isn't saved, not even after 25,000 ms. A cold start brings the old value back. It is saved along with any other setting that is written after it (HR 0, 6 and 64 tried).
  On the 18kPV the same holds for HR 2.
- **Expected:** saved like every other setting. write-order.md says that the 18kPV's periodic save writes it after about 1.9 s; in these runs no such save happened.
- **Evidence:** emulated: the whole App with its tasks and its config flash, power cut after 1,000, 3,500, 10,000 and 25,000 ms, then a cold start. Control: HR 64 written alone is kept.
- **Verdict:** a bug. After a write of HR 1, write any other setting too.
- **Status:** confirmed in emulation; no real-unit check.

## Q115 — XR 60 App 0x07: HR 184 acknowledges 1001-1200 and stores another number

- **Area:** HR 184 (Volt-Watt P2).
- **What:** 1001-1200 gets a normal reply, but only the low byte is kept: 1001 reads back as 233 and 1044 as 20.
- **Expected:** exception 3, or the value.
- **Evidence:** emulated from the defaults. Control: 0-200 is stored unchanged, 201 and 1000 are refused.
- **Verdict:** a bug. Write only 0-200.
- **Status:** confirmed in emulation; no real-unit check.

## Q116 — GridBOSS App 0x16: HR 111 = 0 gets no reply

- **Area:** HR 111 (send stored history).
- **What:** 1-90 is stored and acknowledged, 91 up is refused, and 0, which would stop it, gets no reply and changes nothing.
- **Expected:** a reply, and the sending stops.
- **Evidence:** emulated in seven starting states. Control in the same run: 1 is acknowledged and reads back.
- **Verdict:** a bug. A client that takes a missing reply as a lost link shouldn't write 0 here.
- **Status:** confirmed in emulation; no real-unit check.

## Q117 — 18kPV and XR 60: HR 181 refuses every value at 208 V

- **Area:** HR 181 (Volt-Watt V1) with HR 205 = 1 (208 V).
- **What:** all 74 values tried get exception 3, the present one (2205) included. HR 182 can be written.
- **Expected:** a window around 208 V.
- **Evidence:** emulated on App `0x1B` and `0x07`. Control: with HR 205 = 0, 2520-2616 is stored.
- **Verdict:** looks like a limit that wasn't moved with the nominal voltage. The 208 V value can't be changed over Modbus.
- **Status:** confirmed in emulation; no real-unit check.

## Q118 — 18kPV, XR 60 and GridBOSS: writing the present value can restart the unit

- **Area:** HR 203 on all three, HR 205 on the inverters, HR 0 on the 18kPV and GridBOSS. HR 1 restarts the 12000XP and 6000XP only when it changes; HR 112 = 0 there always does.
- **What:** an accepted write raises the same restart request as HR 11 bit 7, even when the value is the one already there.
- **Expected:** nothing happens when nothing changes.
- **Evidence:** emulated: the request variable was compared after every write from the defaults. The reset itself wasn't run.
- **Verdict:** a client must not write these again "to be sure"; read first and write only a new value.
- **Status:** confirmed in emulation; no real-unit check.

## Q119 — 18kPV: settings copied between parallel units skip the range check

- **Area:** settings sync, App 0x1B with DSP 0x1C (the list and receiver are the same on XR 60, App 0x2A read only in part).
- **What:** HR 101 = 900 on one unit (limit 250, put there by hand) arrived on the other as 900 after 44 rounds. A Modbus write of the same value is refused.
- **Expected:** the receiver checks the range as for a write.
- **Evidence:** `two18k.py slow`, two whole units. Control: HR 226 bit 7 off, HR 101 isn't carried (`gate`).
- **Verdict:** likely bug. The same as Q29 on the 12000XP. A bad value needs another fault first.
- **Status:** confirmed in emulation; no real-unit check.

## Q120 — 18kPV: a slave with a battery of its own shows the master's SOC and voltage

- **Area:** IR 4, 5 with HR 110 bit 3 on.
- **What:** the slave's BMS says 33 % and 48.0 V, its registers say 77 % and 53.2 V, the master's.
- **Expected:** with a BMS link of its own, its own values (the XPs do that).
- **Evidence:** `two18k.py battery`; with bit 3 off its own values come back.
- **Verdict:** by design for one shared bank, a trap when the bit is on with separate batteries.
- **Status:** confirmed in emulation; no real-unit check.

## Q121 — 18kPV: a slave keeps the dead master's SOC after the fault is already set

- **Area:** parallel loss, DSP 0x1C.
- **What:** E008 comes after 20-29 passes, IR 4 and 5 keep the last values until 40-100, then 0. IR 113 bits 0-1 say slave although the unit has taken over as master.
- **Expected:** SOC cleared with the fault, or marked as old.
- **Evidence:** `two18k.py silence`. Time of a pass not measured.
- **Verdict:** harmless on the unit, misleading over Modbus.
- **Status:** confirmed in emulation; no real-unit check.

## Q122 — 18kPV: IR 113 calls a single unit "master", and HR 114 stays 1 after the partner is gone

- **What:** alone 0x0101; HR 112 = 2 on a single unit gives 0x0102. HR 114 reads 1 as long as the parallel bus runs.
- **Evidence:** `two18k.py phase, silence`.
- **Verdict:** the field repeats the setting. Use the count.
- **Status:** confirmed in emulation; no real-unit check.

## Q123 — 18kPV: grid power is an average when units are in parallel

- **What:** own CTs 4875 W and 1598 W on the same phase give 3236 W on both units.
- **Expected:** each unit's own CT.
- **Evidence:** `two18k.py grid`; on different phases each unit shows its own.
- **Verdict:** by design (each unit controls on its share). With one CT per phase the dongles' sum is right.
- **Status:** confirmed in emulation; no real-unit check.

## Q124 — 18kPV with a GridBOSS: warning 30 needs HR 226 bit 10 to stay

- **What:** when the GridBOSS goes silent, W030 stays with bit 10 on. With it off the warning is there for one pass and the unit goes back to its own CT without another sign.
- **Evidence:** `gb18k.py silence`, App 0x2A with DSP 0x2B; bit 10 set by hand in the DSP's word.
- **Verdict:** by design; the App turns bit 10 on by itself once it has seen a GridBOSS.
- **Status:** confirmed in emulation; no real-unit check.

## Q125 — XR 60 App `0x08`: a setting is stored 15 to 30 minutes after the write

- **What:** a write acts at once, but goes to flash after 15 minutes, or after 30 when there were 20 writes or more in that time. `0x07` stores at once. HR 0, 122, 323 and 336 still do.
- **Expected:** saving flash wear is fine, but nothing tells the user that a power cut loses the change.
- **Evidence:** emulated, `xr_08.py save, restart, flags`. A power cut was run with three changed settings: after 10 s and after 890 s the old values are back, after 905 s the new
  ones stay.
- **How to store at once:** write HR 122 and HR 336 again with the values they already have (each stores its half of the settings), or restart through HR 11 bit 7. Both were run.
- **Verdict:** by design, with a risk.
- **Status:** confirmed in emulation; no real-unit check.

## Q126 — XR 60 App `0x08`: the pack number is overwritten by the pack's name

- **What:** the last register of each pack's block (IR 5026, 5056, 5086, 5116) had the pack number in its high byte. The name now has 16
  characters instead of 15, and its last one is there.
- **Expected:** a register of its own for the number, which `0x08` still keeps in RAM.
- **Evidence:** emulated, `xr_08.py pack`.
- **Verdict:** breaks clients that sort packs by the number. Up to four packs are still told apart by their slot.
- **Status:** confirmed in emulation; no real-unit check.

## Q127 — corrected: the XR 60 update to App `0x08` keeps the user's settings

- **What:** HR 223 (AC couple end voltage) and HR 242 (neutral fault limit) have lower defaults on `0x08`, 113.0 V and 7.0 V. They come only with a reset to defaults.
- **Correction (2026-12):** this entry said that the first start after `0x07` sets both to the new defaults. That was wrong. The settings check had been run with the marks for
  unreadable settings still set, and then it loads all defaults.
- **Evidence:** emulated. Settings saved by `0x07` on an emulated settings memory and loaded by `0x08`: HR 223 = 1000, 242 = 50, 252 = 9000 and 116 = 40000 all stay, and so does
  everything else up to HR 399.
- **What does lose settings:** going back to `0x06` sets the grid protection to the defaults of the grid rule ([data](wiring/ARM-UART5-dongle/data/changelog/xr60/jumps.yaml)).
- **Verdict:** not a bug.
- **Status:** withdrawn; no real-unit check.

## Q128 — XR 60 App `0x07` and `0x08`: IR 113 bits 6-7 are leftovers

- **What:** the two bits come from the stack, so they can read anything.
- **Evidence:** emulated, `xr_08.py frames`: 0 on `0x07` and 3 on `0x08` with the same input.
- **Verdict:** harmless when the register is masked.
- **Status:** confirmed in emulation; no real-unit check.

## Q129 — 18kPV: the fans can stay fast after the load has gone

- **What:** when the load drops quickly while the hottest sensor is between the fans' stop and start temperatures, the fan speed keeps its last value until the unit is cooler.
  On App `0x26` and newer that is 55 to 65 °C, up to `0x25` 65 to 75 °C.
- **Expected:** a speed that follows the lower load.
- **Evidence:** emulated on seven App images, `tools/fan18k.py`: 90 % load, then 30 % at 60 °C, leaves App `0x26` at 82 %. See [docs/83](83-18kpv-fan-logic.md).
- **Verdict:** harmless, it only costs noise and a little power. On an 18kPV build of our firmware, work the speed out again on every pass.
- **Status:** confirmed in emulation; no real-unit check.

## Q130 — 12000XP: changing HR 91 from 50 to 60 can lower the high-voltage limit

- **What:** the DSP (`CEAA-xx09`) adds up |grid V| over a ring at `0xB024`, 24 samples at 50 Hz, 20 at 60 Hz. The change clears the ring at once, but the length (`0xAEB8`) follows at the next zero crossing. If samples 20-23 are filled by then, they are never taken out of the sum again, and the unit leaves the grid at 250 V or more instead of 280 V, until a trip clears it.
- **Expected:** clear the ring when the length changes.
- **Evidence:** emulated: `test_factory_quirk_50_to_60Hz_lowers_the_voltage_limit` trips at 258 V, and holds it after the first trip. Writing HR 91 = 50, then 60 over Modbus with the grid connected left the old samples too. See [docs/85](85-12000xp-grid-switchover.md).
- **Verdict:** a needless trip, no danger. Four normal power-ups in the emulator were not affected.

## Q131 — 12000XP: three Pylontech packs on RS485 can get a wrong discharge limit

- **What:** with three packs answering in the Pylontech ASCII protocol, the charge limit is three times the smallest pack's. The discharge limit isn't always: if the first pack has the
  smallest one, three times its *charge* limit is used; otherwise always three times the second pack's, also when the third pack's is smaller.
- **Expected:** three times the smallest discharge limit, as with two packs.
- **Evidence:** emulated on `ceaa-07xx`, `sub_0803b874`: [`test_board_facts.py`](../tests/test_board_facts.py), `test_q131_three_pylontech_packs`. With discharge limits 90, 90 and 40 the total is 270, not 120.
- **Verdict:** bug. It matters when the packs report different limits, for example when one is cold or nearly empty. The packs' own protection still applies.
- **Status:** confirmed in emulation; no real-unit check.

## Q132 — 12000XP: PV and battery power are made to fit the load

- **What:** every 20 ms the ARM smooths the DSP's powers (95 % old, 5 % new) and then compares sources and use. What doesn't fit is replaced by a computed value. Off grid:

| supply | the measured value is kept from | to | outside, IR shows |
|---|---|---|---|
| battery only (IR 11) | 1.05 × load | 1.4 × load | the nearer limit |
| PV only (IR 7 + 8) | 1.02 × (load + 55 W) | 1.11 × (load + 55 W) | the nearer limit |

- **Example:** a load of 1000 W and a measured PV power of 900 W: IR 7 says 1076 W. With 1500 W it says 1171 W.
- **On grid** there are similar rules, for each combination of sources (static).
- **The energies follow:** IR 7, 8, 10 and 11 are also what the ARM adds up for the PV, charge and discharge energies (static, `sub_08035eb4` file).
- **Expected:** measured values.
- **Evidence:** emulated on `ceaa-07xx`, `sub_08018d44`: [`test_board_facts.py`](../tests/test_board_facts.py), `test_powers_are_made_to_fit`.
- **Verdict:** by design, to hide measurement errors. An efficiency calculated from these registers mostly shows the firmware's assumption.
- **Status:** confirmed in emulation; no real-unit check.

## Q133 — 12000XP: the erase of the whole flash chip sends an address

- **What:** `sub_0801c7b2` sends three address bytes after the chip-erase command `0xC7`, which takes none. It tests the command where it means the kind of erase. NOR chips normally
  ignore an erase command with extra bytes, so it would do nothing.
- **Evidence:** emulated on `ceaa-07xx`: [`test_board_facts.py`](../tests/test_board_facts.py), `test_flash_protection_is_pc4_and_chip_erase`.
- **Verdict:** harmless: no caller in this image asks for it (static).
- **Status:** confirmed in emulation; no real-unit check.

## Q134 — 12000XP: finding a 60 Hz grid can switch "Battery shared" off again

- **What:** when the DSP (`CEAA-xx09`) measures a grid frequency that differs from HR 91, it corrects it and sends its copy of all of settings group 1 to the ARM, which stores it. That group also has HR 110, among others. A change to HR 110 that has not reached the DSP yet (it takes up to about 2.5 s) is undone.
  Setting HR 112 = 1 on a new unit (HR 91 = 50 by default) in the first seconds on a 60 Hz grid sets HR 110 bit 3 and loses it again. The units still become master and slave, but bit 3 is the gate of the settings sync, so settings other than group 1 no longer follow.
- **Expected:** send back only the frequency.
- **Evidence:** emulated, ARM and DSP linked: [`test_parallel_factory_only.py`](../tests/test_parallel_factory_only.py), `test_factory_quirk_finding_60Hz_undoes_battery_shared`: lost at 60 Hz, kept at 50 Hz.
- **Verdict:** a race, only likely right after power-up. **Check HR 110 bit 3 on every unit** after setting up a parallel system, or set HR 91 first.
- **Status:** confirmed in emulation; no real-unit check.

## Q135 — 12000XP: a parallel cable pulled while running makes two masters, without a fault

- **What:** when a running slave loses the whole parallel cable, it makes itself a master in about 0.1 to 0.4 s. Both units carry on, each as master of one, with no fault. Not always without a break: after 1 of 9 boots at different moments the new master left the grid 1.5 s after the cut and was back 1.1 s later, and with that boot it did so every time. Why isn't known. With one wire cut the slave does report it: E008 (CAN), E028 (sync), E029 (switch-over wire).
- **Why it matters:** off grid, two units on one output would then each make their own voltage, no longer in step.
- **Evidence:** emulated with two units: `test_cable_pulled_makes_two_masters_and_replugged_one` (on grid; off grid seen the same in a script, for 10 s). The outputs are **not** tied together in the emulator, so what overcurrent or voltage checks would then do is unknown.
- **Verdict:** open. Not something to try on real units.

## Q136 — 12000XP: a failed generator relay check doesn't lock the generator out

- **What:** when the relay check fails on the grid, IR 92 bit 6 stays set and the grid is locked out for 5 minutes. For the generator, bit 7 is cleared in the same pass that sets it, so the 5 minutes never run.
- **Versions:** 12000XP DSP `0x09`. Others not read.
- **Expected:** the same 5 minutes as for the grid; the timer for it is there.
- **Evidence:** static. The lock ends early when the source is bad. The function that decides it for the generator, `0x9d7b9`, counts "relay check failed" itself as bad; the grid's doesn't.
- **Effect:** the generator can be tried again as soon as the check starts over (inferred).
- **Verdict:** probably a bug.
- **Status:** read from the code, not run; no real-unit check.

## Q137 — 12000XP: the DSP's bootloader accepts an update with a block missing

- **What:** `0x23` ends the update as done, and the bootloader then starts the App, although one `0x22` block in the middle was never sent and its place in flash is blank. The
  checksum in `0x21` and `0x23` can be any number, as long as both frames have the same. Only the last block can't be missing, as it holds the mark `0xAA` at `0x9FFF8`.
- **Versions:** the bootloader in `CEAA-xx08`. The file `xx09` has a different build of it, not tried.
- **Expected:** compare the checksum with what is in flash, or at least the number of blocks received with the number announced.
- **Evidence:** emulated, frames sent straight to the bootloader: with block 60 of 183 skipped, `0x23` is answered with 1 and the App runs. A changed bit in a block with a right CRC isn't noticed either.
- **Effect:** the DSP relies on the ARM, and the factory ARM does its part: it goes on only when a block is answered, and sends it again if not (emulated with damaged and lost
  blocks: [`accept_upgrade_factory_only.py`](../tests/accept_upgrade_factory_only.py)). From version `05` on it also notices gaps in what the dongle sends ([Q138](#q138--12000xp-arm-03-and-04-install-a-file-with-a-packet-missing)).
- **Also:** a block that comes again, because its answer was lost, is written again without an erase, and answered with "good" even if the flash reports an error. The contents
  are the same, so it should do no harm, but TI allows one write per erase.
- **Verdict:** no danger with the factory's ARM. **When our firmware sends updates (T18), it must stop at the first block without a good reply** and never send `0x23` after one.
- **Status:** confirmed in emulation; no real-unit check.

## Q138 — 12000XP: ARM `03` and `04` install a file with a packet missing

- **What:** the running App takes update packets (`0x22`) in any order, and `0x23` only needs the last one. With packet 3 of 4 never sent, `0x23` is answered with "good", and the App marks the
  image as ready for the bootloader. That checks only a few tags, so the gap would go into flash as it is.
- **Versions:** ARM `03` and `04`. From `05` on a packet out of order is refused, with the number of the last good one. **The 18kPV has the same bug** in ARM `1E` to `23`; from `25` on it refuses, with the number of the packet it wants next.
- **Expected:** what `05` does.
- **Evidence:** emulated over the Modbus port, up to the marker `LOCB`. The part after that is known from other runs.
- **Effect:** only with a sender that goes on after a packet without an answer.
- **Also:** in `03` to `05` the packet number in the answer to `0x23` is meaningless (`06` and `07` give the last packet's).
- **Verdict:** a bug, fixed by the vendor. **A sender must check every answer** and send that packet again.
- **Status:** `fixed-upstream` in `05`; no real-unit check.

## Q139 — 18kPV: after a new HR 0 the unit stays in standby until it is switched off and on, without saying so

- **What:** HR 0 (battery type and brand among others) is only accepted while the unit isn't running. After it is stored, the ARM tells the DSP not to run, until the next start. IR 0 is 0 (standby) and IR 60-63 show nothing.
  Within a second or so HR 0 also puts HR 23 and 24 (connect and reconnect time) back to 300 s, over values written in between.
- **Versions:** App `0x1B` with DSP `0x1C`. Others not tried.
- **Expected:** a message, or a restart by itself.
- **Evidence:** emulated, ARM and DSP linked: `test_new_battery_type_needs_a_restart` in [`test_18kpv_link_factory_only.py`](../tests/test_18kpv_link_factory_only.py).
- **Effect:** software that sets the battery type has to say that a restart is needed, and write HR 23 and 24 afterwards.
- **Status:** emulated only; no real-unit check.

## Q140 — 12000XP: with only the second AC leg present, its voltage is never used

- **What:** the DSP picks the AC input voltage it calculates with. With only leg 1 present it uses leg 1, scaled up to both legs. The branch for only leg 2 asks for leg 1 to be absent *and* present, so it can
  never run, and the measured total counts instead. The grid and the generator have the same mistake.
- **Versions:** 12000XP DSP `0x03` to `0x09`, all we have. `0x09` changed the calculation for leg 1 (120/208 V) and left the condition. Other models not read.
- **Expected:** leg 2, scaled up, as the DSP's own voltage checks do.
- **Evidence:** static. `0x9a9a2` in `0x08` tests bit 1 of the presence flags twice, where bit 2 is meant. In `0x09` (`0x9c178`) the dead branch is gone from the code.
  Emulated on `0x09` by calling the DSP's own functions one after another (voltage check, selection, derating): with 120 V on leg 2 alone the input counts as 120 V, with leg 1 alone as 240 V, for grid and generator alike.
- **Effect:** the reduction for AC under 170 V (`0x9be93`) then applies with leg 2 alone: the power limit of a 12 kW unit goes from 12.0 to 8.26 kW and its battery limit from 250 to 172 A. With leg 1 alone nothing is reduced.
  Assumes that the dead leg sits at 0 V, so that the total reads 120 V. Inferred: the AC current limits and the bus voltage target use the wrong voltage too.
- **Verdict:** a bug, probably from copying the line. **Don't replicate it:** our firmware should treat both legs alike.
- **Status:** confirmed in emulation, by direct calls only (`dsp_match/quirk_calls.py` in the private lxp-factory repo), as the linked emulator has no way to drop one leg; no real-unit check. Found for [docs/90](90-dsp-development-practices.md).

## Q141 — 12000XP: lead-acid charging stops above 58.4 V, though up to 59.0 V can be set

- **What:** the DSP forbids charging about 1 s after the battery passes 58.40 V, and allows it again about 1 s after it falls below. The limit is fixed: it doesn't follow the charge voltage that the ARM sends.
- **Versions:** DSP `0x03` to `0x09`. 6000XP not read.
- **Expected:** charging up to the voltage set. The ARM takes HR 99 and HR 149 up to 59.0 V, and HR 149 is 58.8 V by default.
- **Evidence:** emulated, ARM and DSP linked, lead-acid, HR 99 = 59.0 V: `test_factory_quirk_no_lead_acid_charging_above_58_4V` in [`test_dsp_grid_factory_only.py`](../tests/test_dsp_grid_factory_only.py). IR 14 bit 12 (charging allowed) is on
  at 58.2 V, off at 58.6 V, on again at 58.2 V. DSP `0x09`: `0x96133` sets the flag, `0x9aff3` uses it.
- **Effect:** inferred: at any setting above 58.4 V charging goes on and off around 58.4 V, so equalization at its default voltage isn't held.
- **Verdict:** a mismatch between ARM and DSP. For lithium the limit makes sense. **Until it is fixed, keep HR 99 and HR 149 at 58.4 V or less.**
- **Status:** confirmed in emulation; no real-unit check.

## Q142 — 12000XP: one full phase ends the choice of units for generator charging

- **What:** in a three-phase parallel system the master picks, by unit number, which units run. When it reaches a unit whose phase already has enough, it stops looking, instead of going on with the next unit. Phases whose units have higher numbers get none.
- **Versions:** the same loop in DSP `0x03` to `0x09`.
- **Expected:** skip that unit only.
- **Evidence:** emulated by calling `0x94980` of DSP `0x09` with made-up inputs: six slaves, two per phase, in phase order, two units wanted per phase, and the master on phase 1 charging from the generator. The master takes one of phase 1's places, and only
  one slave is picked, on phase 1; five were wanted. With the phase 1 units numbered last, five are picked.
- **Effect:** inferred: the units left out don't get the permission to charge from the generator (IR 533 bit 15, [docs/52 §9.3](52-parallel-operation.md#93-unit-staging-the-master-decides-how-many-units-run)). It takes more than one unit on a phase.
- **Verdict:** a bug.
- **Status:** confirmed in emulation, by direct calls only (`dsp_match/quirk_calls.py` in the private lxp-factory repo); no real-unit check.

## Q143 — 12000XP: no frequency warning for a source that is wrong from the start

- **What:** W018 only comes for a source that was first accepted at the right frequency. One that has the other nominal frequency from the start is refused without it.
- **Versions:** seen on DSP `0x09`; the same check is in `0x03` to `0x08`.
- **Expected:** W018 above all then, for example for a 50 Hz generator on a 60 Hz system.
- **Evidence:** emulated, ARM and DSP linked, set to 60 Hz: a 50 Hz grid that appears after an outage is refused for 8 s without W018 (`test_factory_quirk_no_frequency_warning_for_a_source_wrong_from_the_start`). A grid that goes from 60 to 50 Hz without a gap gives it
  (`test_frequency_warning_when_a_good_grid_drifts`, [same file](../tests/test_dsp_grid_factory_only.py)). DSP `0x09`: `0x9ba90` asks for the flag that only a frequency in range sets (`0x9c2b4`). The generator has its own copy, not run.
- **Doesn't apply** to the first source after a start: from that one the DSP takes the nominal frequency ([Q134](#q134--12000xp-finding-a-60-hz-grid-can-switch-battery-shared-off-again)).
- **Effect:** the source isn't used, and nothing says why. The measured frequency (IR 15 for the grid) still shows it.
- **Verdict:** a bug.
- **Status:** confirmed in emulation for the grid; no real-unit check.

## Q144 — 12000XP: one overload counter is never cleared, for some power ratings

- **What:** off grid, some ratings have an own limit for the load, for 10 s. When the unit leaves off-grid mode all overload counters go to 0 except this one. It only counts down while off grid with less load.
- **Versions:** DSP `0x07` to `0x09`; the counter is new in `0x07`.
- **Applies to** HR 0 bits 5-7 = 4, and to 5 and 7 at one output voltage setting each. **Not to 6, the 12 kW rating.**
- **Expected:** cleared like the others.
- **Evidence:** emulated by calling `0x95934` of DSP `0x09` with code 4 and a load of 130 %: a first overload trips after 500 passes (10 s). After 8 s of overload and a minute on grid, the next one trips after 100 passes (2 s).
- **Effect:** the output can go off (W028, 5 minutes) up to 10 s earlier than meant.
- **Verdict:** a bug.
- **Status:** confirmed in emulation, by direct calls only (`dsp_match/quirk_calls.py` in the private lxp-factory repo); no real-unit check.

## Q145 — 18kPV: after its stop level, a forced discharge or AC charge can't start again for 300 s, and nothing says so

- **What:** when a forced discharge that is really feeding ends at its stop SOC (HR 83) or voltage (HR 202), the App doesn't look at its conditions again for 300 s. Moving the stop back, or switching HR 21 bit 10
  off and on, doesn't end the wait. An AC charge that its stop SOC (HR 67) ends waits as long. Stopping by the end of the time window isn't meant to start the wait (static, forced discharge).
- **Versions:** run on App `1B` with DSP `1C`. The same 15000-count timers are in every 18kPV App we have, `11` to `2A` (static). The 12000XP wasn't looked at.
- **Expected:** a pause makes sense, so that the unit doesn't go on and off around the limit. But a new setting should count at once, or a status should say that it waits.
- **Evidence:** emulated, ARM and DSP linked: the wait took 300 s without skipping, then about 25 s to connect (`test_forced_discharge_waits_300_s_without_skipping` in
  [`test_18kpv_link_factory_only.py`](../tests/test_18kpv_link_factory_only.py)). Counters `0x20009996` (`0x800f5fc`, started at `0x800f856` if IR 0 bit 4 is on) and `0x2000999a` (`0x80102aa`), 50 counts a second. While HR 21 bit 10
  is off the first one stands still (static), so switching off makes the wait longer.
- **Effect:** somebody who lowers the stop level to go on discharging, or software that does, sees nothing happen for over 5 minutes. IR 6 says 0x06, battery not needed.
- **Verdict:** deliberate, but badly shown. Keep a pause, and end it when a setting changes.
- **Status:** confirmed in emulation; no real-unit check.

## Q146 — 18kPV: ARMs up to `23` can get stuck passing an update on to the DSP

- **What:** the ARM sends the first block to the DSP's bootloader again and again, though the DSP answers "good" every time. After 11 tries it gives up. The DSP's old App is erased by then.
- **Why:** in update mode the ARM looks for the DSP's bytes every 30 ms. Each look that finds the end of the data counts up, only a complete answer clears that count, and from 4 on a part of a frame is thrown away.
  So an answer (about 9 ms long) is lost if a look falls into it. The block is sent again after 510 ms, which is exactly 17 looks, so the next answer is lost the same way.
- **Versions:** every ARM we ran from `0D` to `23` (`0D`, `10`, `13`, `16` to `19`, `1B`, `1E` to `21`, `23`), none from `25` to `2A`. The cause was read in `1E` only; `1B` got stuck more often than the others.
- **How often:** it depends on how the ARM's sending and reading tasks happen to run against each other. Of 10 starts 50 ms apart, 4 got stuck with `1E` and `23`, 6 with `20` (two of them at block 2) and 9 with `1B`.
  With `1E` and later the moment of `0x23` decides. With `19` and `1B` it doesn't: there only what the ARM did before counts, such as the last packet sent twice more. A real unit's timing varies more than ours, so expect other numbers there.
- **The way out:** after giving up, the ARM becomes a wire: it passes every byte on between the dongle's port and the DSP, and doesn't answer Modbus itself. The DSP's bootloader takes the whole file that way (`0x21`, `0x22`, `0x23`, 19200 baud).
  Then the unit has to be switched off and on. Without the file it repeats all this at each start, with a new chance to get through.
- **Evidence:** [`accept_upgrade_factory_only.py`](../tests/accept_upgrade_factory_only.py), run "stuck start", emulated with the factory's ARM and DSP code, over the Modbus port.
- **Verdict:** a bug, gone in `25`. **Update the ARM to `25` or later first, then the DSP.**
- **Status:** `fixed-upstream` in `25`; no real-unit check.

## Q147 — XR 60: a safety CPU that falls silent is not noticed

- **What:** the DSP's second CPU sends a frame with temperatures, a voltage and its status over SCI-C. When it stops sending, the DSP raises no fault and runs on with the last values, so the temperatures in
  IR 64-66 stand still.
- **Why:** each pass without a byte counts up one word (`0x11ebc`), but the limit is checked on another (`0x11ebb`), which nothing counts up (static, DSP `09`).
- **Expected:** E017, as when frames arrive damaged (emulated, [docs/98](98-safety-cpus.md)) and as on the 18kPV, which stops in under 2 s.
- **Versions:** 40 s of silence without a fault on DSP `08`, `09` and `0B`, with App `06`, `07` and `08`.
- **Evidence:** emulated, ARM and DSP linked: `test_factory_quirk_a_silent_safety_cpu_goes_unnoticed` in [`test_xr60_link_factory_only.py`](../tests/test_xr60_link_factory_only.py). Once it talks again, new temperatures arrive.
- **Effect:** without fresh temperatures, the limits that depend on them can't act. Whether something else on the board catches it isn't known.
- **Verdict:** a bug, most likely.
- **Status:** confirmed in emulation; no real-unit check.

## Q148 — 12000XP and 6000XP: if the ARM is silent when the grid returns, the relays close out of phase

- **What:** after an outage the DSP turns the inverter's output into phase with the grid, then lets the relays close. If it hears nothing from the ARM from the moment the grid is back, it skips that: the relays close after
  about 0.5 s, wherever the two are. With 180° between them they closed at 180°.
- **Expected:** get in phase, or wait. The DSP measures both voltages itself.
- **Versions:** seen with `CEAA-xx09` and the 6000XP's DSP `12`, the only ones tried. With the ARM silent for 5 s before, the unit is in standby and closes 90° out of phase after about 1.2 s.
- **Evidence:** emulated, ARM and DSP linked: `test_factory_quirk_without_the_arm_the_grid_takes_over_out_of_phase` in [`test_dsp_grid_factory_only.py`](../tests/test_dsp_grid_factory_only.py) and
  [`test_6000xp_link_factory_only.py`](../tests/test_6000xp_link_factory_only.py).
- **Effect:** the bridge switches off when the relays get their order, so the inverter itself doesn't work against the grid. But the loads see the voltage jump, which motors and transformers answer with a surge of
  current. It takes an ARM that restarts or hangs, or a broken link, at that moment.
- **Not known:** what the DSP waits for from the ARM (the code wasn't read), and how long real relays take to close, which the emulator leaves out.
- **Status:** confirmed in emulation; no real-unit check.

## Q149 — 12000XP: App `07` can close the generator start contact at power-on, for about two minutes

- **What:** when the lithium batteries start together with the inverter, the charge level (IR 5) reads 0 % until the first one has answered. App `07` takes that for an empty battery and asks for generator
  charging. About a second later, when the real 55 % is there already, it closes the generator start contact (PA12), and opens it about 110 s later. The grid was there all the time.
- **Expected:** no decision before a battery has answered, or at least to drop the request as soon as the level is known.
- **Versions:** App `07` with DSP `08` and `09`. Not with App `05` and `06`, in the same story.
- **Not when the batteries are already on:** then IR 5 has the real value from the first reading, and the contact stays open (App `07`, with and without grid).
- **Evidence:** emulated, ARM, DSP and batteries on their own firmware. First seen once the ARM ran at about its real speed; with our former 4,000 half-words of code a ms it didn't happen, from 8,000 on it did.
  `generator_starts` in [`test_regressions_factory_only.py`](../tests/test_regressions_factory_only.py) therefore starts the inverter with the batteries awake.
- **Effect:** a generator with automatic start would be started for nothing. Whether a real battery takes long enough to answer isn't known; in the emulator it boots at the same moment as the inverter.
- **Status:** confirmed in emulation, by a script, without a test of its own; no real-unit check.

## Q150 — 12000XP and 6000XP: about 5 s after power-on, a setting that was just written can go back to its old value

- **What:** when HR 91 (nominal frequency) differs from the grid's, the unit corrects it about 5 s after power-on. With the new HR 91 some of its neighbours come too, as they were a moment before: a write of HR 226
  that was answered and had already read back went back to its old value. In one longer run HR 179 and HR 119 did as well.
- **Expected:** only HR 91 changes.
- **Versions:** App `07` with DSP `09`, and the 6000XP's App and DSP `12`, the only ones tried.
- **Evidence:** emulated, ARM and DSP linked. HR 226 bit 4 flipped over Modbus from 1.5 to 9 s after a restart, and read back each time. HR 91 = 50 on a 60 Hz grid: one write lost, at 5.0 s (12000XP) and 5.2 s (6000XP),
  and HR 91 reads 60 in the next round. Control, HR 91 = 60: none lost.
- **Cause, inferred:** these are the registers of tag 4 in [docs/52 §5.3](52-parallel-operation.md), which the ARM takes over from the DSP as one group. The DSP's copy is older than the write.
- **Effect:** small, as it takes a wrong HR 91 and a write in those seconds. Something that writes settings after a restart should wait: lxp-esphome's restore waits 20 s.
- **Status:** confirmed in emulation, by a script, without a test of its own; no real-unit check.

## Q151 — 18kPV: PV joins an inverter that already runs without the insulation test

- **What:** HR 21 bit 12 on, and the PV's insulation bad. If the inverter already runs from the battery or charges from the grid when the sun comes, the PV is used without a test and without W020. The same when the sun first charges the battery from standby.
- **Expected:** the test that standby makes before the PV feeds the house: W020 after 39 s and no PV power.
- **Versions:** `2A`/`2B` and `1B`/`1C`, so it is old.
- **Evidence:** emulated, ARM and DSP linked: `test_factory_quirk_pv_joins_a_running_inverter_without_the_insulation_test` in [`test_18kpv_link_factory_only.py`](../tests/test_18kpv_link_factory_only.py). 4 to 5 kW of PV for 100 to 240 s at a reading of 100, where 500 is the limit; GPIO92 and 93, which make the test, never move. Control: `test_pv_insulation_is_tested_first`.
- **Effect:** on a unit whose battery carries the house overnight, the morning sun always meets a running inverter. The DSP forgets a passed test after about 12 h (static), so a test a day looks intended.
- **Not known:** whether the residual current check or other hardware covers the same fault.
- **Status:** confirmed in emulation; no real-unit check.

## Q152 — 18kPV: after W020 the battery doesn't feed the house while the sun shines

- **What:** once the insulation test has failed (W020), a house that needs the battery gets 0 W from it as long as the strings have voltage. The unit starts to connect every 10 to 12 s and gives up each time. On the grid the house is fed by the grid.
- **Expected:** battery power without the PV, as at night.
- **Versions:** `2A`/`2B` and `1B`/`1C`.
- **Evidence:** `test_factory_quirk_no_battery_power_by_day_after_an_insulation_warning` in [`test_18kpv_link_factory_only.py`](../tests/test_18kpv_link_factory_only.py): nothing in 60 s by day, over 1800 W in the dark. By script it was still 0 W after 500 s, when W020 clears. With good insulation, or with HR 21 bit 12 off, the battery helps.
- **Not known:** the same in an outage, which wasn't run.
- **Status:** confirmed in emulation; no real-unit check.

## Q153 — 18kPV: DC in the output current is checked on leg 1 only

- **What:** W022 stops the inverter when leg 1's current has too much DC in it. Leg 2 has a sensor input and a zero correction of its own, but no check uses them (static), and a DC reading there changes nothing.
- **Versions:** `2A`/`2B` and `1B`/`1C`.
- **Evidence:** `test_factory_quirk_dc_in_leg_2_is_not_looked_at` and its control `test_dc_in_leg_1_stops_it` in [`test_18kpv_link_factory_only.py`](../tests/test_18kpv_link_factory_only.py). Leg 1 stops it after 0.86 s at 1.4 times the limit; leg 2 was ignored up to 5.3 times.
- **Effect:** only DC that returns through the neutral is missed: with a pure 240 V path both legs carry the same. The current was put on the sensor's input, so this says what the DSP does with a reading. Separate hardware or the safety CPU may act on a real one.
- **Status:** confirmed in emulation; no real-unit check.

## Q154 — 18kPV: HR 116 over 3276 W makes the battery discharge instead of wait

- **What:** HR 116 is the grid import from which the battery helps. The App takes and reads back up to 65535, but the DSP multiplies by 10 in a signed 16-bit word. From 3277 W on it wraps, mostly to the least value of 50 W. 7000 acts as 446 W; 9829 wraps to 3275 W and waits again.
- **Versions:** `2A`/`2B` and `1B`/`1C`. The XR 60 wasn't run.
- **Evidence:** `test_factory_quirk_hr_116_over_3276_w_wraps` and its control `test_battery_waits_for_the_import_of_hr_116` in [`test_18kpv_link_factory_only.py`](../tests/test_18kpv_link_factory_only.py): a house of 2000 W, and 3276 against 3277.
- **Effect:** a client must not offer more than 3276. lxp-esphome offers 50 to 100 W on the 18kPV, but its restore doesn't check the range. The "battery hold" in [docs/81](81-esphome-only-feature-ideas.md) only works up to 3276 W of import.
- **Status:** confirmed in emulation; no real-unit check.

## Q155 — 18kPV: a low HR 37 throws the unit off a good 208 or 220 V grid

- **What:** DSP `2B` also checks each leg, against half of HR 37 less 10 V. On 208 and 220 V services that goes below 0 for HR 37 under about 17.4 V, and wraps to a limit that no grid meets. The relay opens 2 s later with W017, and the unit tries the grid again and again.
- **Expected:** a limit of 0, as on a 240 V service, which stays on with HR 37 = 0.
- **Versions:** `2A`/`2B`. Not `1B`/`1C`. None between was run.
- **Evidence:** `test_a_low_hr_37_keeps_a_208_v_grid` in [`test_regressions_factory_only.py`](../tests/test_regressions_factory_only.py). By script 17.5 V stays on and 17.3 V doesn't. The bench's legs are 180° apart, not 120° as on a real 208 V service.
- **Effect:** small: the factory's HR 37 is far higher. It hits who sets 0 to switch the limit off.
- **Status:** confirmed in emulation; no real-unit check.

## Q156 — 18kPV: the DC injection trip doesn't stop AC charging, and the leakage check is off during it

- **What:** two protections that work while the unit feeds in, but not while it charges from the grid. W022 comes for 1.7 s, goes with the DC still there, and returns every 52.5 s, while charging goes on at 2.9 kW. Residual current isn't looked at in state 0x20 (AC charge) or 0x28 (PV and AC charge), though HR 21 bit 13 is on.
- **Versions:** W022: `2A`/`2B` and `1B`/`1C`. Residual current: `2A`/`2B`, and `1B`/`1C` in 0x28.
- **Evidence:** emulated, ARM and DSP linked, by a script, without a test of its own; repeated by a second agent with its own script. A large leak was ignored for 30 s in 0x28, and stopped the unit after 250 ms in 0x0C.
- **Verdict:** for the residual current it may be meant so. A W022 that repeats and does nothing looks like a bug.
- **Limits:** The current was put on the sensor's input, so this says what the DSP does with a reading. Separate hardware or the safety CPU may act on a real one.
- **Status:** confirmed in emulation; no real-unit check.

## Q157 — 18kPV: a bad leg of the grid is left only after HR 32's time, however bad it is

- **What:** the check of each leg that DSP `2B` brought uses one time, that of HR 32, 13 s. With 165 V on one leg and 75 V on the other, the house stays on that grid for 13 s. With 152 and 88 V it stays there, and no warning comes. The inverter itself stops within 10 ms, by another check of the legs' peaks.
- **Expected:** the quick time of HR 40 for a voltage that bad: with 165 V on both legs the relay opens after 0.18 s.
- **Versions:** `2A`/`2B`. Before `2B` the check didn't work at all ([changelog](changelog/18kpv.md)).
- **Evidence:** emulated, ARM and DSP linked, by a script, without a test of its own; repeated by a second agent with its own script. HR 32 = 3.00 s gives 3.03 s, HR 40 = 2.00 s changes nothing.
- **Effect:** a loose neutral does this. The house's 120 V devices see the voltage for that long.
- **Status:** confirmed in emulation; no real-unit check.

## Q158 — 18kPV: three shorted strings no longer give E024

- **What:** E024 needs all three PV inputs shorted for 100 mains cycles. DSP `2B` takes the PV as gone after 26, and then no longer counts. Shorted at once they give no message at all; one after the other, W023 stays and the unit goes on.
- **Versions:** not in `2A`/`2B`. Always in `1B`/`1C`. With `1F`/`1F` two waits of 100 cycles race: one of three runs gave it.
- **Evidence:** `test_three_shorted_strings_are_a_fault` in [`test_regressions_factory_only.py`](../tests/test_regressions_factory_only.py).
- **Effect:** probably small: a short at the terminals may show no current at the sensor behind them, and stopping the inverter may not help.
- **Status:** confirmed in emulation; no real-unit check.

## Q159 — 18kPV: a short frequency blip can leave the power capped

- **What:** with frequency-watt on (HR 21 bit 1), a deviation past HR 115 or HR 134 freezes the power limit near the power of that moment. It stays after the frequency is good again, until the inverter leaves that state. 60.05 Hz for 0.3 s at an 800 W load, then 2500 W of load: 913 W from the battery, still so after 84 s.
- **Expected:** the limit goes back with the frequency: 2582 W with the function off.
- **When:** off by default. HR 203 = 6 or 7 turns it on with narrow limits. HR 203 = 5 turns it on too, but with 61.2 and 58.2 Hz, and wasn't touched by such a blip.
- **Versions:** `2A`/`2B` and `1B`/`1C`.
- **Evidence:** emulated, ARM and DSP linked, by a script, without a test of its own; repeated by a second agent with its own script.
- **Status:** confirmed in emulation; no real-unit check.

## Q160 — 18kPV: W026 adds up separate dips of the battery voltage

- **What:** time under HR 100 is counted up to 6000 mains cycles ([docs/89](89-18kpv-linked-emulator.md)). Only time above a fixed 48.0 V takes it off again, whatever HR 100 is. With HR 100 = 46.0 V, dips of 25 s with 10 s at 47.6 V between them end the off-grid output in the fifth dip.
- **When:** HR 100 raised from its 40.0 V, or dips under 40 V. With rests at 48.4 V it never came.
- **Versions:** `2A`/`2B` and `1B`/`1C`. The 100 s came with DSP `18`.
- **Evidence:** emulated, ARM and DSP linked, by a script, without a test of its own; repeated by a second agent with its own script. Lead-acid battery type only.
- **Status:** confirmed in emulation; no real-unit check.

## Q161 — 18kPV: an external meter's import above 32767 W counts as export

- **What:** the DSP gets the meter's power in a signed 16-bit word. At 32.4 kW of import the battery helps; at 33.1 kW the unit goes to standby. IR 27 shows the right import all the time.
- **When:** a meter instead of the clamps (HR 1 bit 0 = 0), and about 137 A at 240 V.
- **Versions:** `2A`/`2B`; others weren't run.
- **Evidence:** emulated, ARM and DSP linked, by a script, without a test of its own; repeated by a second agent with its own script. A scripted meter of brand 0.
- **Status:** confirmed in emulation; no real-unit check.

## Q162 — 18kPV: the main breaker limit lets go above 327.67 A

- **What:** HR 252 makes the inverter draw less when the grid clamps near the breaker's rating. The comparison is signed 16 bit in 0.01 A, so a larger import counts as export and the inverter goes back to full power.
- **When:** only with 3000:1 clamps. Their input clips before that, so by calculation it takes about 430 A; with 1000:1 and 2000:1 clamps it can't be reached.
- **Versions:** `2A`/`2B`; others weren't run.
- **Evidence:** emulated, ARM and DSP linked, by a script, without a test of its own; repeated by a second agent with its own script. HR 252 = 400: at 363 A the inverter goes from 3070 to 92 W, at 458 A back to 3066 W.
- **Status:** confirmed in emulation; no real-unit check.

## Q163 — 18kPV: reactive power by output power looks upside down

- **What:** HR 59 = 2 gives no reactive power up to HR 190, then jumps to HR 54's share and falls to HR 187's at HR 191. With the factory's values the most comes just above half power, and none at full power.
- **Expected:** a share that grows with the power. This is from memory of the grid standard, not checked against it; the factory's values may simply not fit the formula.
- **When:** off by default, and no HR 203 choice that the US bench takes turns it on.
- **Versions:** `2A`/`2B`; DSP `1C` has the same formula (static).
- **Evidence:** emulated, ARM and DSP linked, by a script, without a test of its own; repeated by a second agent with its own script. The points were moved down to keep the bench steady, so the factory's own weren't measured.
- **Status:** confirmed in emulation; no real-unit check.

## Q164 — 18kPV: a broken wire of the parallel cable can leave one unit's output dead in an outage

- **What:** besides CAN the cable has three wires. With "switch over" broken nothing is reported, and in an outage the slave stays in standby with a dead output, also 15 s after the wire is mended. With "a master is there" broken the slave keeps making itself master and back; in an outage it carries its output alone, and the real master's is dead until the wire is back.
- **Why:** the slave waits for a command that it takes only at a falling edge of GPIO59; no time limit was found. E009 can't come at a slave: it makes itself master after 15 passes, and E009 needs 200.
- **Versions:** `2A`/`2B`; others weren't run.
- **Evidence:** emulated, two units with ARM and DSP each, by script. The outputs aren't tied together there, and the three wires were made separate in a copy of the simulator that isn't in this repo ([docs/101](101-18kpv-fault-map.md#two-units)).
- **Effect:** a plug half out would do it. Both units' loads are on one output in a real system, so what the live unit does there isn't known.
- **Status:** confirmed in emulation; no real-unit check.

## Q165 — 18kPV: E020 can't come in normal use

- **What:** the DSP's test of the output relay, the only thing that raises E020, marks itself as skipped on its first call, 0.5 s after each start. Only a factory test mode asks for it again (static).
- **Versions:** `2A`/`2B`. The 12000XP has its own reason ([Q65](#q65--12000xp-e020-load-connection-fault-can-never-fire)).
- **Evidence:** the skip is emulated, in four kinds of start; that nothing else raises it is static. The way to Modbus works: with the bit set by hand E020 shows.
- **Status:** confirmed in emulation; no real-unit check.

## Q166 — 18kPV: small oddities found with the fault map

- **PV waits longer after quick drop-outs:** 12 s, then 25 s, 12 s more each time, unless a string on input 1 or 2 is about as high as the bus target. Never after 40 s of darkness or 60 s of use. `2A`/`2B`.
- **Starts below 0 °C are slow:** the discharge limit drops from 8000 to about 2100 W and is back after about 20 s. It looks like the signed mistake of [Q60](#q60--e025-cant-clear-below-0-c). `2A`/`2B`.
- **E026's count is never cleared:** it holds between separate disturbances, so short ones add up to a fault. Only forced on the bus input; no ordinary cause was found.
- **W005 stays until a restart:** also after the grid's auto test has ended. Set by hand only: HR 98 = 1 was refused on the bench.
- **Evidence:** emulated, ARM and DSP linked, by a script, without a test of its own; repeated by a second agent with its own script.
- **Status:** confirmed in emulation; no real-unit check.
