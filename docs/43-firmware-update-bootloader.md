# 43 — Firmware update: who enters the bootloader, and how

**Question.** The external Modbus dongle can drive firmware updates of the
inverter's chips (ARM com-MCU, DSP, …). Does that rely on the ARM cooperating —
entering a "flashing"/bootloader mode? **Yes, on both axes.** This doc records
the mechanism and the parity test built on it.

## The dongle doesn't flash anything itself

The dongle is a **transparent conduit** ([`docs/26`](26-dongle-firmware.md)): an
ESP32-C3 datalogger that relays opaque EG4-Modbus frames over RS-485, with the
**ARM as the Modbus slave**. It has no register map of its own and cannot write
flash on any chip. So every update path runs *through* the ARM, and the ARM has
to play along.

## DSP / peer chips: the ARM is the flashing *master*

For the control DSP (and the same family of peers), the ARM is the active
driver: it runs the `0x21/0x22/0x23` "EDSN" bootloader protocol over USART3
(session-start + sector erase → program-block → verify/commit), which the DSP's
sector-0 bootloader `FUN_00080aa8` services — **proven both ends** in
[`docs/05`](05-dsp-link.md). The dongle supplies the image bytes; nothing reaches
the DSP unless the ARM is alive and driving the loader. So a DSP update depends
**entirely** on ARM cooperation — the ARM *is* the thing that puts the DSP into
flashing mode.

## The ARM's own update: it reboots itself into its bootloader

The 07-series parts are a **bootloader + App** layout (bootloader at
`0x08000000`, App relocated to `0x08005000`; [`docs/11`](11-12000xp-revisions.md)).
To reflash the ARM App, something has to hand control back to that bootloader —
and the App does it to itself on command.

- **Trigger (proven, vendor spec).** Holding register **11 = `ResetSetting`**, a
  bitfield; **bit 7 = `InvReboot`**, documented as *"restart inverter"*
  (EG4 18kPV-12LV Modbus spec). The dongle relays an ordinary `0x06`/`0x10`
  write to reg 11 with that bit set. The other bits are sibling actions
  (`EnergyRecordClr`, `AllToDefault`, `FaultRecordClr`, BMS switch toggles, …);
  the full map is in [`include/inv/modbus_map.h`](../include/inv/modbus_map.h).
- **Mechanism (proven, static + executed).** The App contains the canonical
  inlined `NVIC_SystemReset` — `DSB; AIRCR = VECTKEY(0x05FA) | (PRIGROUP) |
  SYSRESETREQ; DSB; for(;;)` — writing **`0x05FA0004`** to **`SCB->AIRCR`
  (`0xE000ED0C`)**. Confirmed by executing the site at **`0x0802f378`** under the
  harness: it writes exactly that key (a second AIRCR site, `0x080361xx`, is a
  saturating-counter *watchdog* reset — a different path). On reset the core
  re-fetches SP/PC from `0x08000000`, i.e. the **bootloader**, which then stays
  in flash-loader mode instead of launching the App.

So: dongle → Modbus write `ResetSetting.InvReboot` → ARM `NVIC_SystemReset` →
bootloader at `0x08000000`. The ARM must cooperate (receive the command and reset
itself); the dongle cannot force it.

## How an update file is accepted (12000XP App `0x07`, 2026-12)

The file comes over Modbus in blocks and is staged in the SPI flash ([docs/48](48-arm-spiflash-update-staging.md)). Then the App decides:

| functions | file | the App's check |
|---|---|---|
| `0x21`-`0x23` | plain | three marker words in an ARM image must equal those of the running App. No signature, and the bootloader checks only its tags (below) |
| `0x31`-`0x33` | compressed | the same markers, and an ECDSA signature (secp256r1) over the SHA-256 of the unpacked image |

- ✅ The signature check (`sub_08036e14`) was run in emulation with a test key of our own: a good signature passes, a bad one doesn't. The rest is static.
- 📖 **Hand-over to the bootloader:** the App erases the page at `0x08031800` and writes `LOCB` when the image is ready in the SPI flash, or `UARB` when the
  bootloader has to receive it itself because the SPI flash can't be used. Normally the word is `NOTB`.
- 📖 Blocks for addresses below `0x08005000` are acknowledged but not written, so an update can't replace the bootloader. ✅ The same for the DSP's.

## An update from start to end (12000XP, 2026-12)

✅ Emulated with ARM and DSP linked, for every version we have. We only play the dongle, at the ARM's Modbus port (USART3); the rest is the factory's code.

1. **`0x21`, `0x22`, `0x23` to the running App.** It keeps the file in the SPI flash at `0x700000`. An ARM file goes in as it is, a DSP file frame by frame.
   The inverter goes on running, and still says the old version. [The frames](wiring/ARM-USART3-DSP/bootloader-21_23.md) are the same on both wires.
2. **ARM file:** the App writes `LOCB` and resets itself, 1.3 s after `0x23` with version `06`, about 7 s with `03` to `05`. The bootloader erases the 245 pages
   `0x08005000`-`0x0807F7FF`, copies the image and resets again. The new App starts.
3. **DSP file:** the ARM asks the DSP for update mode (IR 0 becomes 2). After about a second the DSP's App jumps into its bootloader. The ARM passes the file on, each
   block until it is answered. IR 213 shows the progress (not with ARM `03` and `04`: always 0). Then the DSP restarts, and the ARM says the new version. ARM `03` to
   `05` restart as well, about 5 s after the DSP; `06` and `07` run on.

What happens when something goes wrong:

| what | then |
|---|---|
| a damaged packet | no answer; send it again |
| a packet out of order | refused. ARM `03` and `04` take it ([Q138](31-factory-quirks.md)) |
| power cut while the file comes in | the old version runs on; start from the beginning |
| an ARM file with other tags | `0x23` is refused |
| power cut while the ARM's bootloader writes | it starts over by itself, from the SPI flash |
| power cut while the DSP's bootloader writes | the ARM runs, the DSP waits in its bootloader (its version reads 0). Sending the file again repairs it |
| noise between ARM and DSP | the ARM sends the block again |
| `0x21` with the same number of packets and checksum as the last one, without a restart in between | the ARM goes on after the last packet it has, also if the file was complete |

- The ARM's bootloader starts the App only with `SNEC` at `0x08005800` and `0x0807F7FC`, and `NOTB` at `0x08031800`. It checks only such tags, not the contents: one
  wrong bit in the staged image went into flash unnoticed.
  - 📖 `SNFC` is accepted in place of `SNEC` at both `0x08005800` and `0x0807F7FC` (the gate `sub_08000e44` compares each against the two-constant set; the tag table is at `0x0800299c`). `NOTB` at `0x08031800` has no alternative — a different word there sends the bootloader down the receive/copy path instead of launching (`UARB` → receive over USART3, `LOCB` → copy from SPI flash).
  - 📖 On top of the tags, the gate also rejects a bad reset vector: the App's initial `SP` at `[0x08005000]` must satisfy `SP & 0x2ffe0000 == 0x20000000`, i.e. point into on-chip RAM. A blank or half-written App page therefore fails to launch even if the tags happened to match. All of (tags + `SP`) must hold, or control stays in the bootloader.
  - 📖 The bootloader arms **no hardware watchdog** of its own — no `IWDG` (`0x40003000`) or `WWDG` (`0x40002C00`) access anywhere in the boot region. It bounds itself with SysTick timeouts / retry counters and the inlined `NVIC_SystemReset` (`0x05FA0004` → `SCB->AIRCR`). The saturating-counter watchdog reset ([§ above](#the-arms-own-update-it-reboots-itself-into-its-bootloader), `0x080361xx`) lives in the App, not here — so there is no running watchdog to service during a flash write.
- **Assumed:** the DSP's bootloader ends by setting GPIO20 and waiting in a loop. We take that pin as its reset.
- The ARM's bootloader is the one in `ceaa-05xx`, the only 12000XP file that has it; the one in newer units may differ.
- Not emulated: the compressed way, `0x31` to `0x33`.

## The same on the 18kPV (2026-12)

✅ Emulated the same way, unless marked. Requests and answers are as above. What differs:

- **Two bootloaders in the ARM.** 📖 The first one, below `0x0800C800`, is in no file we have. The second one, `0x0800C800`-`0x0800FFFF`, comes with the bridge file
  `EXT3-CC01` ([docs/92](92-18kpv-1e-crossing-offered.md)). From `1E` on the App lies at `0x08010000`-`0x0807BFFF`, and only the second one is needed to replace it.
- **ARM file:** staged at `0x703800` in the SPI flash. The marker `LOCB` is at `0x08031804`. The tags are `EAA1` at `0x0807BFFC` and `512K` at `0x0803F7F8`.
- ✅ **An App older than `1E` doesn't take a plain `1E` file.** `1B` refuses the packets from `0x0803F800` on. It takes the bridge file whole, and marks it for the first bootloader.
- ✅ **The bridge takes a plain App.** It is slow: one packet every 500 ms.
  Before it restarts, it also erases the page with its own tag (`INFM` at `0x0803F7F8`), so there is no way back to it.
- **DSP file:** staged at `0x700000`, by ARM `25` and later at `0x800000`-`0x9FFFFF`. So the SPI flash must have 16 MB or more 🟡. The Apps don't ask for its size.
- **The DSP** erases 13 sectors, `0x82000`-`0xBFFFF`, and ends by setting GPIO83. We take that as its reset. Its bootloader, `0x80000`-`0x81FFF`, stays.
- **After a DSP update** the ARM repeats `0x23` for about 30 s and then restarts itself. Until then it says the old DSP version. IR 213 isn't served.
  ARM `0D` and `10` don't restart: they end as a wire (see below), and the unit has to be switched off and on.
- **Power cut while the DSP's bootloader writes:** the DSP sends `DSPBOOTFLASH`, and after three of them the ARM sends the staged file again by itself. No dongle is needed.
  Meanwhile `0x21` isn't answered.
- **When it doesn't get through** (one block 11 times, or 5 starts without an answer) the ARM becomes a wire between dongle and DSP until it is switched off.
  A dongle can then send the file to the DSP's bootloader itself. ARMs up to `23` need this at times: [Q146](31-factory-quirks.md).

Limits: the first bootloader's part is assumed (it starts the second one), so an ARM file older than `1E` can't be accepted. DSP files are the `Para375` ones.

### Accepting a new firmware file

[`tests/accept_upgrade_factory_only.py`](../tests/accept_upgrade_factory_only.py), by hand, once for every file:

```
make test-upgrade                   # what is accepted, and what still has to run
make test-upgrade ARM=07 DSP=09     # about 5 minutes; ARM=all DSP=all takes longer
make test-upgrade MODEL=18kpv ARM=2A DSP=2B
```

The unit starts with the version before the new one, and gets the file over Modbus, as above. A file is accepted if:

- the unit says the old version in HR 9 or 10 before, and the new one after, while the other chip's version stays;
- every part of the App area is erased once and written at most once in the update, nothing else changes, and the contents equal the vendor's file;
- it comes through the troubles in the table: the power cuts, the noise, and an ARM file with a wrong tag;
- the new version takes updates too, so that it isn't the last one that can be installed. For the newest file there is no real next version, so the same unit then gets
  a made-up one: the same image with only its version number raised by one, all the way to the restart and the new number in HR 9 or 10. An older file only has to
  start another update; the rest is shown by the next version's own run;
- and the test itself notices a flash that doesn't erase, and so keeps the old version.

"The version before" is the nearest older file we have. The oldest one, `03`, is tested as a downgrade from `04`. A pass is recorded in
[`accepted_upgrades.json`](../tests/accepted_upgrades.json), by the file's SHA-256. The file runs again only if the test changes (other than comments).
`FORCE=1` runs it anyway, for example after a big change to the emulators. To save time, the line to the dongle runs at 4 times its real speed
(`BAUD=19200` for the real one), for the 18kPV at 16 times. 18kPV files need `MODEL=18kpv`.

When a real next version comes, run it: it is then tested from the version that is the newest now, and takes the place of the made-up one.

**Accepted so far:** `make test-upgrade` without a version lists it.

## What we can and cannot drive in the harness

The **command → reboot** path cannot be exercised as a pure black box in a cold
sim, for the same two reasons the relay behaviours can't ([`docs/19`](19-gpio-test-harness.md)):

- The factory's `ResetSetting` consumer runs from an **RTOS task**; and
- the factory's **dongle register writes are gated** — a reg-11 write injected on
  the USART3 harness is acknowledged but never lands in the central settings
  store `0x20009854` ([`docs/08`](08-arm-dsp-config-protocol.md)) where the
  consumer reads, so the reboot never fires. (Verified: 60M instructions after
  the write, no AIRCR access.)

What *is* solid: executing the factory's `NVIC_SystemReset` site writes the reset
key, and the architectural reset vector (`0x08000000`) sits **below** the App's
own vector table (`0x08005000`) — demonstrably the separate bootloader.

## The parity test (shared contract, per-image drive)

Following the established relay pattern ([`tests/arm_sim_contract.py`](../tests/arm_sim_contract.py)):
both images are held to one contract — *the reboot path writes
`VECTKEY|SYSRESETREQ` to `SCB->AIRCR`, requesting the reset into the bootloader* —
and each is driven through its own path:

- **Factory** ([`test_arm_sim_factory_only.py`](../tests/test_arm_sim_factory_only.py)):
  execute the `NVIC_SystemReset` site `0x0802f378` by address; assert the reset
  request + that `0x08000000` is below the App vectors. The wiring to the
  `InvReboot` command rests on the spec + static RE above, not an end-to-end cold
  drive (documented, not claimed otherwise).
- **Ours** ([`test_arm_sim_self_only.py`](../tests/test_arm_sim_self_only.py)):
  **black box** — feed the real `ResetSetting.InvReboot` Modbus write over the
  UART; our firmware now acts on it (the HR 11 `ResetSetting` bit-7 handler
  `cmd_reboot()` in [`src/main.c`](../src/main.c) writes `VECTKEY|SYSRESETREQ`
  to `SCB->AIRCR` directly, as the factory does) and requests the reset. The
  monolithic 12000XP build keeps its vectors at
  `0x08000000`, so the boot PC the core fetches is present and in flash.

The harness capability is `ArmSim.watch_system_reset()` ([`tools/arm_sim.py`](../tools/arm_sim.py)):
it flags the `AIRCR` reset-key write and halts there, so the post-reset spin
never runs and the test inspects the reset target instead.

## Status / next steps

- [x] ARM self-reboot mechanism + trigger identified; parity test green on both
      images (factory by its reset site, ours black-box by the real command).
- [ ] Drive the factory's `InvReboot` **command path** end-to-end — blocked on
      the same RTOS task-scheduling / dongle-store-routing work [`docs/19`](19-gpio-test-harness.md)
      leaves open. When that lands, the factory half can move to the common
      black-box file.
- [ ] Reimplement the DSP-side `0x21/0x22/0x23` *master* flashing driver in our
      firmware (we currently push config, not firmware) and add its parity test.
