# Blocks 3–6 — grid-charge "slot" parameters

> **ARM→DSP** config blocks, ids `3`–`6`, `SOF 0x41`. Set `DAT_0000b300`
> `0x008`/`0x010`/`0x020`/`0x040` (block 3 also `|= 0x200` if its trailing value
> validates). Payload from `0x15`, big-endian. See the [index](fields.md).

These four blocks share a shape: a 2-byte **slot-enable mask → `0xAD54`** at `0x15`,
then runs of **6-byte groups**, each passed to one of the DSP's grid-charge slot
change-detect/commit functions (they store into the `0xAD8F…`/`0xAD9C…`/`0xADAC…`
slot records and, **in AC First**, enqueue changes via `FUN_0009C756`, docs/07). A
few direct scalars are interleaved. These correspond to the ARM-side schedule
**time-windows** (dongle holding regs 64–89 / the parallel AC-First windows).

> **ARM-source provenance (`0x17…0x21` of blocks 4 and 5):** traced end-to-end from
> the builder in `ceaa-07xx_vE_260214.bin` — see [`field-provenance`](field-provenance.md). The
> ARM writes **six sequential u16 window values** here (three `start/end` pairs), via
> the slot-committer family → slot records → the block filler. **Block 4 `0x17…0x21`
> = AC-charge windows HR 68–73**; **block 5 `0x17…0x21` = AC-First windows HR 152–157**
> ([dongle doc](../ARM-UART5-dongle/topics/schedules.md)). This
> **refines the old "triplet `[val_a, rsv, val_b]`" reading below**: `0x19`/`0x1F`
> are **not reserved** — they carry the window-*end* values. The pairs are
> `(0x17,0x19)`,`(0x1B,0x1D)`,`(0x1F,0x21)`. The DSP-side handler grouping (the
> `FUN_0009Cxxx` column) should be re-derived against this; the per-window *active
> verdict* stays ARM-side (docs/07), only the times are pushed. The schedule
> **power/SOC** (HR 66/67) and the **charge-priority / forced-discharge** features
> (HR 74–89) are **not** in the canonical settings struct and their push status is
> unresolved (field-provenance "what is NOT resolved").

### Block 3 (`b300 |= 0x008`, and `|= 0x200` if the trailing value validates)

| off | w | → |
|---|---|---|
| `0x15` | 2 | `0xAD54` (mask) |
| `0x17`/`0x19`/`0x1B` | 2·3 | →`FUN_0009C0C4`. `0x19` is **HR 177 GenRatePower**, not reserved: the call passes it in `AH`, which the decompiler drops (xx09: `FUN_0009bdeb` → `0xae1d`; [what it does](../ARM-UART5-dongle/topics/generator.md#what-the-xp-dsps-do-with-hr-177)). The other "rsv" middle words below may be the same artifact |
| `0x1D`/`0x1F`/`0x21` | 2·3 | →`FUN_0009C118` (`0x1F` rsv) |
| `0x23`/`0x25`/`0x26` | 2+1+1 | →`FUN_0009CC77` (`0x25` rsv byte; `0x26` u8 arg) |
| `0x27` | 1 | flag: if `==1`, clears `0xB254/0xB255/0xAE2D` |
| `0x28` | 2 | `0xADA3` |
| `0x2A` | 2 | `0xAD87` (stored only if `FUN_0009DA5A` validates; sets `b300 |= 0x200`) |

### Block 4 (`b300 |= 0x010`) — carries the **AC-charge** windows

| off | w | ARM source | → |
|---|---|---|---|
| `0x15` | 2 | slot mask `0x2000a7a8` | `0xAD54` (mask) |
| `0x17` | 2 | slot `a370` ← **HR 68** (w0 start) | →`FUN_0009CCBD` |
| `0x19` | 2 | slot `a372` ← **HR 69** (w0 end) | *(was "rsv" — actually w0 end)* |
| `0x1B` | 2 | slot `a374` ← **HR 70** (w1 start) | →`FUN_0009CD03`? (regroup) |
| `0x1D` | 2 | slot `a376` ← **HR 71** (w1 end) | |
| `0x1F` | 2 | slot `a378` ← **HR 72** (w2 start) | *(was "rsv" — actually w2 start)* |
| `0x21` | 2 | slot `a37a` ← **HR 73** (w2 end) | |
| `0x23` | 2 | — | `0xAD8C` |
| `0x25` | 2 | — | `0xAD55` |
| `0x27`/`0x29`/`0x2B` | 2·3 | slot `a36a`/`a36c`/… | →`FUN_0009C309` (`0x29` rsv) |

### Block 5 (`b300 |= 0x020`) — carries the **AC-First** windows

| off | w | ARM source | → |
|---|---|---|---|
| `0x15` | 2 | slot mask `0x2000a7a8` | `0xAD54` (mask) |
| `0x17` | 2 | slot `a37c` ← **HR 152** (w0 start) | →`FUN_0009CD49` |
| `0x19` | 2 | slot `a37e` ← **HR 153** (w0 end) | *(was "rsv" — actually w0 end)* |
| `0x1B` | 2 | slot `a380` ← **HR 154** (w1 start) | →`FUN_0009C7EE`? (regroup) |
| `0x1D` | 2 | slot `a382` ← **HR 155** (w1 end) | |
| `0x1F` | 2 | slot `a384` ← **HR 156** (w2 start) | *(was "rsv" — actually w2 start)* |
| `0x21` | 2 | slot `a386` ← **HR 157** (w2 end) | |
| `0x23`/`0x25`/`0x27` | 2·3 | slot records | →`FUN_0009C01C` (`0x25` rsv) |
| `0x29` | 2 | — | →`FUN_0009BC08(2, …)` — **AC-First command**, only if `b300 & 1` (block 0 already received) |

### Block 6 (`b300 |= 0x040`)

| off | w | → |
|---|---|---|
| `0x15` | 2 | `0xAD54` (mask) |
| `0x17`/`0x19`/`0x1B` | 2·3 | →`FUN_0009CBEB` (`0x19` rsv) |
| `0x1D`/`0x1F`/`0x21` | 2·3 | →`FUN_0009BFC8` (`0x1F` rsv) |
| `0x23`/`0x25`/`0x27` | 2·3 | →`FUN_0009CC31` (`0x25` rsv) |

### Differentially confirmed ARM-source scalars (T10, blocks 3 & 6)

Replayed the **real** per-block filler (`fn_fill_cfg_block` @`0x08026830`, flat base
`0x08000000`) under the fixed oracle and swept each candidate holding register
(`tests/dsppush_contract.py` `GRID_PUSH`; captured by
`tools/.../hr_sweep`). A dongle write to the register moves **exactly** these frame
bytes — pinning the scalars the DSP-side triplet map above left as "rsv":

| block | off | HR (dongle) | encoding | note |
|---|---|---|---|---|
| 6 | `0x17` | **HR 101** ChargeCurr | BE16, A→**0.1 A** (×10) | first value of the `0x17` triplet |
| 6 | `0x1B` | **HR 102** DischgCurr | BE16, A→**0.1 A** (×10) | the `0x1B` word of that triplet — **not** reserved |
| 6 | `0x25` | **HR 99** ChargeVoltRef | BE16, **0.1 V** (×1) | the `0x25` word of the third triplet — **not** reserved |
| 3 | `0x1B` | **HR 105** EOD | **u8**, % | high byte of the `0x1B` word … |
| 3 | `0x1C` | **HR 103** MaxBackFlow | **u8**, % | … and its low byte — the word packs **[EOD, backflow]** |

✅ Both ends, `ceaa-07xx` with `CEAA-xx09` running (`tools/dsp_link.py`): HR 101 ends up in DSP word `0xAE2A` and HR 102 in `0xAE2C`, in 0.1 A.

The apparent moves at payload `0x15`/`0x16` and anywhere in **block 0** are shared
modbus-RX-buffer **residue**, not fields — they appear identically across blocks
0/3/4/5 for *every* register and are excluded by looking only at the target block at
offset ≥ `0x17`. Our firmware reproduces these five fields byte-for-byte
(`src/dsp/dsp_config.c` `block3_fields`/`block6_fields`), verified ours==factory in
`test_{factory,ours}_grid_push_matches_spec`.

### Constant-template bytes — decoded provenance (T10)

The bytes no dongle HR moves (the slot voltage/time defaults elsewhere in blocks
3/6, all of block 0, and the AC-charge/AC-First slot tails `0x23+` of blocks 4/5)
are **not** a hardcodable flash constant and **not** external/per-unit config flash.
They are the factory's **default settings / model values**, computed into the ARM
working struct at boot and serialised by the same filler. Traced by instrumenting
the filler's reads (data-flow) and the boot writes:

- The sources are the **settings working struct `0x2000c8xx`** and the **slot/limit
  working struct `0x2000d3xx`**, written during boot (zero pre-boot), not copied
  from a flash const table. (An apparent flash source at `0x0802exxx` was a false
  match against the **CRC-16 lookup table** the filler also reads.)
- The values are recognisable **defaults**: block 0 `0x29:2a = 0x2ee0` = 12000
  (12 kW rated — **model-specific**), `0x1f:20 = 0x01b8` = 440 / `0x21:22 = 0x01a4`
  = 420 (voltage limits); block 6 `0x1d:1e = 0x01d0` = 46.4 V (HR 194 default),
  `0x1f:20 = 0x01e0` = 48.0 V (HR 195 default), `0x25:26 = 0x023e` = 57.4 V (HR 99
  default); block 3 `0x1d:1e`/`0x1f:20`/`0x23:24` = 464/480/588 (lead-acid limit
  defaults). I.e. the template bytes at HR-driven offsets are simply those settings'
  **default values**, and the non-HR ones are settings with no dongle HR exposed.

**Consequence for parity:** our firmware already serialises the HR-driven fields
correctly; reproducing these template bytes byte-exact is a matter of our firmware
adopting the **same settings defaults** (a settings-layer / T03 task, and the
model-specific rated-power value), not of the DSP-push mechanism, which is complete.
We deliberately do **not** hardcode this model-specific default blob into the push
builder.

**Triplet convention (superseded for `0x17…0x21`):** docs/10 read these runs as
6-byte triplets `[val_a, rsv, val_b]` → `handler(val_b, val_a)`. The ARM-source trace
above shows that is wrong for the window runs in blocks 4/5: the ARM fills **six
consecutive window u16s** (`start,end` ×3), so the middle word is a real value, not a
zero. The DSP handler column (`FUN_0009Cxxx`) is kept as-is pending a re-derivation of
how the DSP *groups* these on its side; the `docs/10` byte offsets/widths/targets are
unchanged, only the "reserved" interpretation is corrected. On-DSP storage/semantics:
[`docs/07`](../../07-dsp-ac-first-mode.md). ARM source map:
[`field-provenance`](field-provenance.md).
