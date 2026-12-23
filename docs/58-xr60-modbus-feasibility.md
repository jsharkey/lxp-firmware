# 58 — XR 60 (`FCAA`) as a fourth model: Modbus feasibility

**Status: feasible. ✅ Modbus server, IR/HR serializers and write path found and run in the emulator;
register numbering compared with the 18kPV. `[ ]` No per-register file has an XR 60 section yet.**

Image: `FCAA-07xx_M3_App_20260713` (flat md5 `e21bec8080e6ba19fc9b4db569d21e96`, App at `0x0800c800`; private,
`lxp-factory/xr60/`). Compared with the 18kPV reference `FAAB-1Bxx_20240528` and the newer `FAAB-27xx_20260330`.
EG4's GridBOSS manual v2.0.8 names the model: "XR 60 | FCAA-0709". It lists no LCD firmware for it (N/A).

## Where the Modbus code is

| what | XR 60 | 18kPV `1Bxx` |
|---|---|---|
| dispatcher (request, length, mode) | `0x080555f4` | `0x0801bf78` |
| func 04 handler, dongle frame / plain Modbus | `0x080564ac` / `0x08056340` | `0x0801c5a8` / — |
| func 03 handler, dongle frame / plain Modbus | `0x08056128` / `0x080559a8` | not compared |
| func 06 handler | `0x08057758` | not compared |
| func 10 handler | `0x08056880` | not compared |
| IR bank serializer | `0x0800d004` | `0x0803c170` |
| HR bank serializer | `0x0800f760` | `0x0803ab14` |
| serializer buffer | `0x200094d8` | `0x20005d58` |

The dongle framing is the known one (10-byte SN, little-endian start/count, CRC-16). The dispatcher also takes
functions `0x14` and `0x16`; `0x16` goes to the func 06 handler, `0x14` is not traced. Confirmed dynamically:
the booted image answers func 03/04 frames with a valid CRC, HR 7-8 read `FCAA` and HR 9 carries version `07`.

A read is limited to 127 registers. Func 04 serves 0-499 and 5000-5126. The HR serializer also fills 500-611,
1000-1020 and 5000-5017. HR 500-611 exists on `27xx` but not `1Bxx`. HR 1000-1020 is on neither (not decoded).

## Same register map as the 18kPV

Each image's serializers were run in the emulator over registers 0-499, recording which RAM each register comes from
and what the code does to it (three probe values).

| | XR 60 serves | 18kPV `1Bxx` serves | both | identical transform |
|---|---|---|---|---|
| IR | 180 | 171 | 171 | 163 |
| HR | 216 | 203 | 201 | 196 |

- IR transform differs: 77, 105, 108, 147, 148, 151, 170, 185. XR 60 only: 210, 232-237, 240-241.
- HR transform differs: 9, 19, 103, 180, 200. XR 60 only: 231, 238-240, 252-254, 256-260, 323, 336, 353. 18kPV only: 244-245.
- Against `27xx`, the only registers new to the XR 60 are IR 233-237, 240-241 and HR 323, 353.

An identical transform is strong evidence that a register means the same thing. It is **not** proof: it doesn't
show what fills that RAM. Each field still needs its source traced (DSP tag frames, BMS CAN).

## The battery is a ~100 V class pack

Func 06 writes, swept in 0.2 V steps from 0 to 300.0 V. Raw values are 0.1 V. Fresh emulated boot, no stored settings.

| HR | XR 60 accepts | 18kPV `1Bxx` accepts |
|---|---|---|
| 99 | 0-118.0 V | 0-59.0 V |
| 159, 195 | 80.0-118.0 V | 42.0-59.0 V |
| 201 | 80.0-118.0 V | 48.0-59.0 V |
| 202 | 75.0-118.0 V | 40.0-56.0 V |
| 208, 213, 219 | 75.0-118.0 V | 40.0-59.0 V |
| 169 | 0-118.0 V | 0-56.0 V |
| 223 | 80.0-118.0 V | 42.0-80.0 V |
| 228 | 75.0-118.0 V | 40.0-59.4 V |

So **register numbers carry over from the 18kPV but limits and defaults do not**. A client reusing 18kPV ranges would
offer voltages this unit rejects. Other limits that moved: HR 22 (min 100.0 V, was 140.0 V), 54, 101, 102, 105, 198, 218, 231.

Across HR 0-365 with 22 sample values each, accept/reject verdicts equal `1Bxx` on 321 of 366 registers.

## What it takes to add the model

1. **Rating rule needed first (owner decision).** Ratings here rest on the model's own front panel plus manual, and the
   XR 60 has no panel. The 6000XP lift rules in
   [provenance.md](wiring/ARM-UART5-dongle/provenance.md) are the precedent: decide what 18kPV parity is worth.
   The manual (v1.0) documents the app's settings, not registers or a Modbus map.
2. **Tooling.** `tools/reg_ram_trace.py` handles the image already. `tools/dongle_fields.py` has a fixed model list and
   requires every model's section, so all per-register files change together.
3. **Source tracing.** DSP frames and BMS CAN into the IR RAM, compared with the 18kPV on the same inputs, as
   `tools/parity6k.py` does. Start with the eight IRs whose transform differs and the battery block (IR 81-107).
   Only about a quarter of the larger functions closely match `1Bxx` by instruction pattern (110 of 431), so internals can't
   be assumed to match even where the register surface does.
4. **Holding registers.** Exact min/max/default sweep, then side effects of the changed ones.
5. **A real capture** from an XR 60 to check scales, above all IR 4, currents and energy counters.

## Reproduce

    LXP_FACTORY_IMAGE=reference/FCAA-07xx_M3_App_20260713.bin python3 tools/reg_ram_trace.py ir 0 256

The transform comparison and write sweeps were run with throwaway scripts that aren't in the repo.
