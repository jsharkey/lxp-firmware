# Power-path relays — what drives them, and register-based names

> **Authoritative wiring:** the relay pin/role summary is in the [wiring overview](wiring/README.md#local-gpio-not-inter-processor-links). This doc remains the full relay-drive analysis. (Note the IR_STATE address correction: authoritative is `0x2000a0d8+0x90`.)

Status: **recovered by static + dynamic RE of the `ceaa-07xx` ARM image.** Each
relay's GPIO driver, the exact RAM fields/bits that gate it, and the one solidly
register-anchored input (**IR_STATE**, input register 0) are proven; the
physical silkscreen identity of each contactor is **reasoned from the gating +
the influencing registers** and flagged by confidence. Builds on the pin map in
[`docs/16`](16-arm-io-map.md).

The six power-path relay pins from docs/16 are driven by four logic functions:

| Relay pin | GPIO driver | Logic (per-loop) function |
|---|---|---|
| **PA12**, **PB3** | `sub_080334fc`, `sub_08033536` | `sub_08018a7c` — AC transfer pair |
| **PB2**, **PC6** | `sub_080334ae` (sel 1 / 2) | `sub_08016ec6` — state/run gating |
| **PC5** | `sub_0803348e` | `sub_08017022` — slow, state-change gated |
| **PD11** | `sub_08033556` | `sub_08035ef2` — single grid-status bit |

## The shared machinery (proven)

> **RE-CORRECTION (T02b, verified statically + executed; supersedes the note that
> stood here).** An earlier "correction" in this spot was itself an artifact of a
> disassembler base off by `0x5000` (see [`docs/19`](19-gpio-test-harness.md) §T02)
> and got the addresses backwards. The verified facts for `ceaa-07xx_vE_260214`
> (`reference/ceaa-07xx_vE_260214.bin`):
> - The telemetry bank **is `0x2000ce5c`** (22 literal refs); `0x20009e54` is the
>   one with **zero** refs (docs/22, docs/33).
> - **IR_STATE is the byte at `0x2000d0e4 + 0xa0`** — confirmed because the PC6/PB2
>   relay decider `sub_08016ec6` reads exactly `[0x2000d0e4+0xa0]` to gate PC6.
> - The classifier/state-machine is **`sub_0801a678`** (not `sub_0801b480`, which
>   is a periodic housekeeping/RTC-tick task — docs/22). `sub_0801a678` reads the
>   bank's fault (`+0xd0`) and warn (`+0xd4`), composes them into
>   `state+0x98` (fault word) / `state+0x9c` (warn word), and writes IR_STATE
>   (`+0xa0`) from the received mode byte. Feeding a USART2 mode byte on the wire
>   (T02a) now drives IR_STATE end to end (verified).
>
> **PC6 gate (`sub_08016ec6`, selector 2):** `PC6 = (IR_STATE >= 3)` on the clean
> path — closed in a running mode, open in standby/fault/programming — **except**
> it *blinks* when there is no fault (`state+0x98 == 0`) **and** a warning is
> present (`state+0x9c != 0`); a manual override (`0x2000da6c` bit 4) forces it.
> The blink path (`0x08016f7e`) toggles PC6 on a counter and does **not** read
> IR_STATE, so while a warning is present PC6 blinks regardless of mode. The two
> warnings that stand in a bare harness are both now cleared from the wire/GPIO:
> **W008** (FW-version mismatch) clears when `bank+3..6` = "ceaa" (fed in a tag-0
> frame; `sub_0801a93a`), and **W006** (comms health) clears when the **PD8 "detect"
> input** is high (GPIOD bit 8, read by `sub_0801ac2c`, docs/16) and `bank+0xca`
> bit 0 is clear. With both cleared (`state+0x9c == 0`) the decider's clean path runs
> and **PC6 cleanly follows the operating mode** fed on USART2 — demonstrated end to
> end by `test_usart2_mode_drives_pc6` (docs/39 T02b). (Programming mode, IR_STATE==2,
> is a deliberate blink.) So PC6 is a whole-inverter run-enable relay, but its inputs
> are now all pinned and drivable in the harness — it *is* a function of the mode once
> the inverter is made healthy.

**1. The operating mode = IR_STATE (input register 0).** The resolver
`sub_0801a678` reads the DSP telemetry struct `0x2000ce5c` (bytes `[0]`/`[1]` =
the DSP's working-state) and writes a mode byte to **`0x2000d0e4 + 0xa0`** plus
two extended-status dwords at **`+0x98` / `+0x9c`**. The byte values it writes —
`0x01, 0x02, 0x04, 0x08, 0x14, 0x80, 0x88, 0xC0, …` — match
[`include/inv/states.h`](../include/inv/states.h) / Modbus **IR_STATE (reg 0)**
*exactly* (`0x04`=PV on-grid, `0x40`=battery off-grid/EPS, `0x80`=PV off-grid,
`0xC0`=PV+bat off-grid, …). So **`0x2000d0e4+0xa0` is the live operating-mode
bitmask (IR_STATE)**, and the relays that test it are gated by the inverter's
working mode.

**2. The grid/EPS/fault status comes from the DSP.** `0x2000ce5c` is written by
the comms-cluster parsers (`sub_0800e60a`, `sub_080243c0`, `sub_08025ab8`,
`sub_0802677a`) — i.e. it is the **DSP-link telemetry struct**. Its status dwords
(`+0xb8`, `+0xbc`, `+0xc4`, `+0xca`, `+0xd0`, `+0xd4`) are the grid-qualified /
EPS / fault bits the ARM relays react to; these are the same quantities the ARM
re-publishes as the grid/EPS input registers (IR 12–27).

**3. A manual/AutoTest override.** The relays have a bypass path: when the
manual-mode flag **`0x2000d0e4+0xa9`** is set, they are driven directly from a
relay-command word **`0x2000da6c`** (PB3←bit0, PA12←bit1, PB2/PC6←bit4) instead
of the normal logic. Both the flag and the command word are written by
`sub_0801f596` — the **grid-protection self-test / manual relay path** (cf.
`IR_AUTOTEST`, reg 71), which must open/close the AC contactors on command.

## Relay-by-relay

### PA12 + PB3 — generator start contact (`sub_08018a7c`)

> ⚠️ **Corrected 2026-12 ([docs/71](71-xp-status-words.md#ir-174-both)):** the code closes PA12 only when generator charging, a manual generator run or a parallel
> unit asks for it, and PB3 follows the same wish 1 s later. With nothing asking, PA12 stays open. So it is a generator start contact, not a grid/EPS transfer pair as the reading
> below says. The board wiring wasn't checked.

Driven **together**, which is the signature of the grid/EPS transfer switch.

- **Normal path** gates on the DSP grid status: `0x2000ce5c+0xbc` **bit 20**
  (grid-qualified) and its **bits 29-30** (a 2-bit grid/line state, `==2`
  blocks), plus `0x2000ce5c+0xca` bit 4 and `0x2000d808+8` bit 4, all behind a
  **~50-iteration debounce** (`0x2000dba4/5/6`, cap `0x32`). When the grid is
  fully qualified → `PA12` opens and `PB3` closes; otherwise the inverse. A
  config/enable gate at `0x2000d9ca` bits 1/3 can force both off.
- **Manual path** (`+0xa9==1`): `PB3`←`0x2000da6c` bit0, `PA12`←bit1.
- **Name:** **AC transfer contactors — grid/line relay + EPS (backup-output)
  relay.** Best reading: `PB3` = grid/line (closes when grid qualified), `PA12` =
  EPS/off-grid output (opens when on-grid) — polarity needs a bench check.
- **Influencing registers:** `IR_STATE` (0); grid metering `IR_VAC_R/S/T`
  (12-14), `IR_FAC` (15); **`HR_LINE_MODE` (146** APL/UPS/GEN), **`HR_CONNECT_TIME`
  (23** — the grid-connect wait the ~50-tick debounce implements), **`IR_AC_INPUT_TYPE`
  (77** grid vs generator), **`HR_FUNC_EN` (21** — EPS / anti-island bits).
- **Confidence:** high that this is the grid/EPS transfer pair; medium on the
  exact pin→(grid vs EPS) assignment.

### PB2 + PC6 — run-enable / bypass (`sub_08016ec6`)

- `PC6` (selector 2) gates on **`IR_STATE`** (`0x2000d0e4+0xa0`): it branches on
  mode `== 2` (PROGRAMMING) and on mode `< 3` (STANDBY/FAULT/PROGRAMMING) vs
  `≥ 3` (an actual running state), combined with the extended-status flags
  `+0x98`/`+0x9c`, behind a ~101-tick debounce (`0x2000db7a`). `PB2` (selector 1)
  follows the `+0x98` "active" dword behind a ~51-tick debounce (`0x2000db79`).
- Override: `0x2000da6c` **bit 4** forces both on.
- **Name:** **inverter run-enable + bypass/secondary contactor** — relays that
  close once the unit leaves standby/fault and is actively running.
- **Influencing registers:** `IR_STATE` (0) above all; the extended-status bits
  mirror the DSP run/grid flags (IR 12-27).
- **Confidence:** high that these follow working mode; medium on "bypass" vs
  "inverter-enable" labelling.

> **Correction to [`docs/16`](16-arm-io-map.md).** docs/16 noted PC6 as tied to
> the *output-priority / AC-First* setting (reading `+0xa0 == 2` as "AC First").
> That is **wrong**: the gating value is **IR_STATE** (working mode, at
> `0x2000d0e4+0xa0` — see the RE-CORRECTION above and [`docs/22`](22-arm-dsp-core-split.md));
> `== 2` is `STATE_PROGRAMMING`, not AC-First. PC6 is gated by the **operating
> mode**, not `HR_OUTPUT_PRIO_CFG` (145). (This does not change docs/14's
> conclusion about the AC-First *time windows* ending in telemetry.)

### PC5 — slow, state-change gated (`sub_08017022`)

- Reacts to **changes** in the `IR_STATE` extended dword (`0x2000d0e4+0x98`,
  diffed against saved copies `0x2000d950`/`0x2000db7b`), gated by
  `0x2000cd5c+0x6c` bit 16, `0x2000d0e4+0x9c` bit 26, and finally
  `0x2000c85c+0x13` **bit 23**, behind a **long ~1501-iteration debounce**
  (`0x2000daae`). The long, deliberate debounce implies a relay that must switch
  slowly/rarely.
- **Name (reasoned):** a **slow AC relay — AC-couple or generator-input
  contactor**, or an anti-island reconnect relay. The generator/AC-couple reading
  fits the deliberate switching and the state-transition trigger.
- **Executed decode (2026-11-07):** confirmed state-**change**-triggered, not a
  level map: it reads the IR_STATE-extended dword `0x2000d0e4+0x98`, diffs it
  against saved copies `0x2000d950`/`0x2000db7b`, gated by `0x2000cd5c+0x6c` bit 16
  and `0x2000d0e4+0x9c` bit 26, behind the long `0x2000daae` debounce. Like PD11
  its behavioural content is **change-detection + debounce timing**, not a clean
  state→relay table — a timing micro-test target, not an oracle-vector target.
- **Influencing registers:** `IR_STATE` (0); `IR_AC_INPUT_TYPE` (77 grid/gen) and
  the generator-charge HR block if gen-input; AC-couple HRs if AC-couple.
- **Confidence:** medium-low on the specific role.

### PD11 — single grid-status bit (`sub_08035ef2`)

- Gates on `0x2000ce5c+0xc4` **bit 1** (a DSP grid/EPS status bit) → **latches**
  working flag `0x2000d9c8` bit 10 (never cleared here) and sets/clears
  `0x2000da3a` bit 1 = !(d9c8 bit10), then drives `PD11` behind a debounce
  (`0x2000daf4`, 10/25/250-tick sub-thresholds).
- **Executed decode (2026-11-07):** driving `sub_08035ef2` in isolation and
  clocking past the debounce, **PD11 ends *closed* (=1) under both `+0xc4` bit 1
  set (via the d9c8-bit10 latch, after ~10 ticks) and clear (via the da3a-bit1
  path, after ~25)** — this function only ever *closes* PD11 (GPIO setter
  **`sub_08033556`**, GPIOD bit 11, confirmed; the 250-tick cap calls
  `sub_08035ed2`). So it is **not a clean state→relay map**; its behavioural
  content is the **debounce timing**, and the *open* path (if any) is elsewhere.
- **Name (reasoned):** **EPS/backup or load-control relay** — or the user
  **dry-contact**. Given it only closes here, a normally-closed interpretation fits.
- **Confidence:** low-medium (role); the debounce structure is pinned.
- **Micro-test (locked, T14):** [`test_relay_debounce.py`](../tests/test_relay_debounce.py)
  (`make test-sim`) drives `sub_08035ef2` in isolation and confirms PD11 closes at
  **tick 10** with `+0xc4` bit 1 **set** (d9c8-bit10 latch) and at **tick 25** with
  it **clear** (da3a-bit1 path) — the "only ever closes" decode, as a regression lock.
  PC5 (`sub_08017022`) is left at the executed-decode level above (state-*change*
  triggered behind a ~1501-tick debounce — harder to drive deterministically and
  lower value, since like PD11 it is a timing behaviour, not a state→relay map).

## Authoritative summary

| Pin(s) | Function role (name) | Proven driver registers | Reasoned influencing registers |
|---|---|---|---|
| PB3 / PA12 | **Grid line + EPS transfer contactors** | `IR_STATE` (0) | `HR_LINE_MODE` (146), `HR_CONNECT_TIME` (23), `IR_AC_INPUT_TYPE` (77), `HR_FUNC_EN` (21), `IR_VAC*/IR_FAC` (12-15) |
| PC6 / PB2 | **Inverter run-enable / bypass** | `IR_STATE` (0) | grid/run status IR 12-27 |
| PC5 | **Slow AC relay (gen-input / AC-couple)** | `IR_STATE` (0) change-trigger | `IR_AC_INPUT_TYPE` (77), gen-charge / AC-couple HRs |
| PD11 | **EPS/backup or dry-contact relay** | DSP grid-status bit (`0x2000ce5c+0xc4` b1) | EPS IR 20-27; "Dry Control" HMI setting |

All six are overridden by the **AutoTest/manual** path (`0x2000d0e4+0xa9` +
`0x2000da6c`, written by `sub_0801f596`; `IR_AUTOTEST` reg 71).

## How to finish (settle the silkscreen names)

The remaining uncertainty is which physical contactor each pin wires to. Two
reproducible routes, both using the committed harness:
1. **Register-driven:** seed the DSP telemetry struct `0x2000ce5c` /
   `0x2000d0e4` to each `IR_STATE` and grid-status combination and run the four
   logic functions under Unicorn, watching which GPIO pin changes (as
   `tools/emu_acfirst.py` does for the window) — maps *state → relay* exactly.
2. **Bench:** on hardware, drive each `IR_STATE` / grid condition and read the
   relay GPIOs (or listen for the contactor) to fix the silkscreen mapping.

Tools used: `tools/disres.py` (resolving disassembler — dumps each logic
function's RAM fields), `tools/gpio_map.py`, `tools/periph_map.py`.

> **Executed finding (T14, 2026-11-07): CRACKED — the enable is `0x2000d9ca` bit 3
> OR `0x2000d810` bit 4, and the oracle runs via an *isolated* call.** The earlier
> attempt ran the relay task inside the full RTOS loop, where `sub_0801887c`
> re-derives (and clears) the enable every scheduler pass — so a poke never stuck
> and `sub_08018a7c` always took its disabled branch (`0x08018b96`). The fix: the
> *state→relay* oracle does **not** need the deriver. Driving `sub_08018a7c` in
> **isolation** with the enable byte set directly reaches the grid-eval path
> (`0x08018afc`) and the pair switches by grid state:
>
> | enable (`d9ca` b3 / `d810` b4) | grid (`0x2000ce5c+0xbc`) | PA12 | PB3 |
> |---|---|---|---|
> | off | any | 0 | 0 |
> | on | **qualified** (bit 20 set & bits 29-30 ≠ 2) | **0** | **1** |
> | on | not qualified | **1** | **1** |
>
> Verified byte-for-byte on `ceaa-07xx` by clocking `sub_08018a7c` past its three
> 50-tick debounces (`0x2000dba4/5/6`) and reading the relay setters **`sub_08033536`
> (PB3, GPIOB bit 3)** / **`sub_080334fc` (PA12, GPIOA bit 12)**. Reimplemented as the
> pure `inv_ac_transfer_decide()` (`src/relay.c`), host-tested
> ([`test_ac_transfer.c`](../tests/test_ac_transfer.c)) and factory-oracle-checked
> ([`test_ac_transfer.py`](../tests/test_ac_transfer.py), `make test-sim`).
>
> **Wired live (2026-11-07, T14):** `relay_poll()` now drives PA12/PB3 from
> `inv_ac_transfer_decide(enabled, dsp_force, dsp_grid, …)` in normal (non-manual)
> mode, and `main.c` feeds the inputs from the safety bank each loop — `dsp_force` =
> `+0xca` bit 4 (decoded by our USART2 RX, live), `dsp_grid` = `+0xbc` dword (not yet
> in our tag decode → 0 until that lands). The pure function gained the **force bit**
> (`dsp_force` → PA12=1/PB3=1 regardless of grid, the DSP "transfer to backup"
> command). PC6 now also follows the live IR_STATE in the loop. Ours sim:
> `test_ac_transfer_relays_driven_live` ([`test_arm_sim_self_only.py`](../tests/test_arm_sim_self_only.py)).
>
> **Sequencing — MEASURED (2026-11-07):** the transfer **PA12** switches behind a
> **symmetric 50-tick debounce** (`0x2000dba4/5/6`, matching the `0x32` compares):
> once enabled+settled, flipping the grid qualification takes **exactly 50**
> `sub_08018a7c` calls to take effect, both qualified→not and not→qualified. Locked
> by [`test_ac_transfer.py`](../tests/test_ac_transfer.py)`::test_factory_transfer_debounce_is_50`.
>
> **Enable — the gate has THREE sources (2026-11-07, corrects "possibly inert"):**
> the normal-path `sub_08018a7c` reaches the grid-eval path iff
> **`0x2000d9ca` bit 3 OR `0x2000d810` bit 4 OR `0x2000ce5c+0xca` bit 4**. The third
> is a **DSP-provided** bit (the `0x2000ce5c` safety/DSP bank), and it is NOT a clean
> equivalent of the ARM enable — driving it (with `d9ca` clear) both enables the
> path **and forces PA12 = 1 / PB3 = 1 (the transfer state) regardless of the grid
> word**. So `+0xca` bit 4 is the **DSP's "transfer to backup" command** (grid-lost →
> transfer), not just an enable. This means the transfer is **DSP-driven, not inert**
> (correcting the prior guess). Confirmed by driving `sub_08018a7c` in isolation
> ([`test_ac_transfer.py`](../tests/test_ac_transfer.py)`::test_factory_dsp_bit_forces_transfer`).
>
> The **ARM-local** enable `d9ca` bit 3 / `d810` bit 4 provenance is still open:
> `sub_0801887c` clocked 800× sets `d9ca` **bit 1** from config `0x2000d0e4+4` bit 9
> (and `d810` bit 3), but never bit 3 / `d810` bit 4; the other three `d9ca` writers
> (`sub_080147ac` init-zero, `sub_080358dc` bit 7, `sub_0801ef48` getter) don't
> either. `inv_ac_transfer_decide()` models the **ARM-enabled, `+0xca`-clear** case
> (PA12 follows grid qualification — verified); wiring it *live* needs the safety
> bank's `+0xbc`/`+0xca` fields populated (not yet in our USART2 tag map — a T05/T09
> tag-decode follow-on) and the `+0xca` "force transfer" refinement added.
>
> **RESOLVED (T16, 2026-11-08): `d9ca` bit 3 = generator-charge-active.** The writer
> the enable hunt was missing is the generator-charge evaluator **`sub_08035050`**:
> its combine tail (`0x0803526e`, `orr #8` / `and ~8`) sets `d9ca` bit 3 =
> `(gen-charge-by-voltage verdict 0x2000dbc0) | (gen-charge-by-SOC verdict 0x2000dbc1)
> | (settings+0xd bit15) | (d9ca bit2)` -- dynamically verified by driving the tail.
> A fresh `ramxref` of the 2-byte word gives four constant-base writers:
> `sub_080147ac` (bulk init-zero), `sub_0801887c` (bit 1), `sub_08034b9c` (bit 2), and
> `sub_08035050` (**bit 3**) -- so `sub_08035050` is the sole functional bit-3 writer.
> The AC-transfer ARM-local enable therefore asserts **because the generator is
> charging**. See
> [`generator`](wiring/ARM-UART5-dongle/topics/generator.md)
> section "Two output request flags" (T16). (`d810` bit 4 remains the one unresolved
> enable leg.)
