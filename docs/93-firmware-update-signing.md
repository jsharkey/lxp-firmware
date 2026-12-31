# 93 — Firmware-update signing: ECDSA P-256, when it started, and the unsigned path that stays open

A dedicated note on how EG4/LuxPower signs firmware updates, pulled together from a focused
investigation. It consolidates and extends the scattered mentions in
[`docs/43`](43-firmware-update-bootloader.md) (update dispatch + the 12000XP signature check) and
[`docs/48`](48-arm-spiflash-update-staging.md) (the decode/staging path); the XR 60 packed-file
format is in the private `lxp-factory/unpack_enc.py` and [`xr60/README.md`](../reference/README.md#the-xr-60-image-fcaa-07xx).

Everything here is derived from the private factory images by static analysis and emulation — **facts
only; no vendor binary or code leaves `lxp-factory`.** Confidence markers: ✅ shown by executing /
verifying, 📖 read from the code (static), ❓ inferred, ⚠️ caveat.

## Headline findings

- ✅ Updates are signed with **ECDSA on NIST P-256 (secp256r1) over SHA-256**, using a **uECC-style**
  (micro-ecc) implementation. Verified end-to-end: the signing key recovered from the signatures
  matches a key embedded in the firmware, every packed file we have verifies under it, and a one-bit
  change is rejected.
- ✅ The signature rides in the **packed distribution file** (`_ENC` / `_CompressSign`), as a **96-byte
  trailer** = `SHA-256(payload)‖r‖s`. It is **not** part of the raw flash image.
- ✅ **One signing key is shared across all five models** (18kPV, 12000XP, 6000XP, XR 60, GridBOSS) and
  across releases.
- ✅ On the 12000XP, signing **first appears in ARM version `06`** (`ceaa-06xx`, 2026-01-17); versions
  `03`/`04`/`05` have no crypto at all.
- ✅/📖 The signature is enforced **only on the compressed `0x31`-`0x33` path**. The legacy raw
  `0x21`/`0x22`/`0x23` path checks marker words only — **no signature** — and that unsigned path is
  **still present and accepted in the latest firmware of all five models**. This is architectural, not
  an oversight: the raw protocol has no field a signature could live in.

## 1. The scheme — ECDSA P-256 / SHA-256 (uECC)

Each signing-capable image contains, as plain constants:

- the **NIST P-256** curve parameters (`p`, `n`, `Gx`, `Gy`, `b`), stored contiguously little-endian in
  the micro-ecc `uECC_Curve` layout;
- the **SHA-256** round-constant table and init vector;
- a **uECC verify** routine (📖 identified by the function reading `num_n_bits` from the curve struct
  and deriving byte/word counts — textbook micro-ecc).

Addresses, by image (static):

| image (App base) | P-256 `p` | SHA-256 K-table / init | embedded key `x` / `y` | verify / orchestrator |
|---|---|---|---|---|
| 12000XP `ceaa-07xx` (`0x08005000`) | `0x0802ed44` | `0x0802e958` / `0x0802f8c4` | `0x080311a1` / `0x080311c1` | verify `sub_08036e14`; decode `sub_08036d68`; orchestrator `sub_0801d256` (calls verify at `0x0801d27e`) |
| XR 60 `FCAA-07xx` (`0x0800c800`) | `0x08071e0e` (n/Gx/Gy/b follow at +`0x20`) | `0x08051620` / `0x08051720` | `0x0800cbff` / `0x0800cc1f` | uECC helper `0x08026fc8`; SHA core ~`0x08027c48` |

### The 96-byte trailer (packed file)

After a packed file is unpacked (`lxp-factory/unpack_enc.py`), the result is `payload ‖ 96-byte trailer`:

| bytes | meaning |
|---|---|
| `[0:32]` | **SHA-256(payload)**, in the clear ✅ (equals `sha256(payload)` for every file checked) |
| `[32:64]` | ECDSA **`r`** (big-endian) |
| `[64:96]` | ECDSA **`s`** (big-endian) |

That is why the block is 96 bytes, not the 64 of a bare P-256 signature: it carries the digest plus the
`r‖s` pair. ✅ Confirmed for the XR 60 ARM **and** DSP packed images (releases 0608, 0709, 080B).

### Verification (executed) ✅

Recovering the public key from the signatures (standard ECDSA key recovery) independently on an ARM and
a DSP image yields candidate sets whose intersection is a **single** key — and that exact 64-byte key is
embedded in the firmware. Verifying `r‖s` against `SHA-256(payload)` with it: **all** XR 60 packed files
(ARM + DSP, 0608/0709/080B) pass, and a flipped payload byte is rejected.

> ⚠️ Recovering a public key from one signature is ordinary ECDSA math — it does **not** imply nonce
> reuse or any weakness. It simply confirms the curve/hash and that the key matches the embedded copy.

## 2. One signing key, shared across models

The same 64-byte P-256 public key (`x‖y`, big-endian) is embedded in every signing-capable image:

```
x = 187e7f7ac188851e04cda96ed77c9a291b48e916e148953d20c594f2aaa2f99b
y = 2e7e958a8727e29cc979028edf99ef7e1c25b35b1eb4d4b48fcb2e7d2f34ae3c
```

Embedded locations (latest image per model, static):

| model | latest ARM | embedded key at |
|---|---|---|
| 18kPV (FAAB) | `FAAB-2Axx` | `0x0803a555` |
| 12000XP (CEAA) | `ceaa-07xx` | `0x080311a1` |
| 6000XP (CCAA) | `ccaa-xx15xx` | `0x0802ae0c` |
| XR 60 (FCAA) | `FCAA-08xx` | `0x0803bfcd` |
| GridBOSS (IAAB) | `IAAB-16xx` | `0x08026cb8` |

So the XR 60, 12000XP and GridBOSS "signed form" noted in the changelog all use **the same EG4 key**.

## 3. When signing began (12000XP ARM lineage)

Built every 12000XP ARM "com" app and scanned for the three tells (P-256 constants, SHA-256 tables, the
embedded key):

| ARM ver | file date | P-256 | SHA-256 | key | verify wired? |
|---|---|---|---|---|---|
| 03 | 2024-11-04 | — | — | — | no |
| 04 | 2024-12-19 | — | — | — | no |
| 05 | 2025-03-25 | — | — | — | no |
| **06** | **2026-01-17** | `0x0802da10` | `0x0802d300` | `0x0802fe93` | ✅ yes — uECC primitive `0x08022f0a` has 5 live callers |
| 07 | 2026-02-14 | `0x0802ed44` | `0x0802e958` | `0x080311a1` | ✅ yes |

✅ **`ceaa-06xx` (2026-01-17) is where signing starts.** Everything through `05` has no crypto at all.

## 4. Which path enforces the signature

Two update flavours reach the ARM over the same dongle Modbus link (see [`docs/43`](43-firmware-update-bootloader.md)):

| functions | file | checks |
|---|---|---|
| `0x21`-`0x23` | **raw** image, frame by frame | marker words only (`SNEC`/`NOTB` tags, three image markers) — **no signature** |
| `0x31`-`0x33` | **packed** (`_ENC`/`_CompressSign`) | the same markers **plus** the ECDSA signature over `SHA-256(unpacked payload)` |

📖 On the 12000XP (v07) the gating is explicit. The self-update orchestrator `sub_0801d256`:

```
r5 = sub_08036d68(src, 0x700000)      ; decompress the staged (packed) file
if ((uint8)r5 == 1) && (desc[6] == 2) ; only when a COMPRESSED file was decoded
    r4 = (sub_08036e14(...) == 1)      ; <-- the only call to the ECDSA verify
```

The verify wrapper `sub_08036e14` has **exactly one caller** — this orchestrator — and it runs only
after the decompressor reports a compressed image. The raw `0x21`-`0x23` path is a separate handler that
stages the image as-is and commits it via the `LOCB`/`NOTB` handoff, never touching the verify.

**Architectural consequence (model-independent):** the signature is a property of the *packed
distribution format* (the trailer), not of the flash image. A raw image streamed over `0x21`-`0x23`
carries no trailer, so there is nowhere for a signature to be and nothing for the firmware to check.
Signing was layered onto the packed channel without retrofitting the legacy raw protocol.

## 5. Cross-model status — the latest firmware still accepts raw `0x21`-`0x23`

For each model's newest ARM image: the signing machinery and the shared key are present, the verify is
bound to the packed/decode orchestrator, and the raw-staging handoff markers (`LOCB`/`UARB`/`NOTB`, at
the fixed marker page `0x08031800`) are all present — i.e. the unsigned raw path remains in the image.

| model | latest ARM (ver / date) | P-256 + SHA-256 | shared key | raw markers `LOCB`/`UARB`/`NOTB` | raw path accepted |
|---|---|---|---|---|---|
| 18kPV | `FAAB-2Axx` (0x2A / 2026-10-12) | `0x08041950` / `0x08041740` | ✅ | ✅ | 📖 yes (static) |
| 12000XP | `ceaa-07xx` (0x07 / 2026-02-14) | `0x0802ed44` / `0x0802e958` | ✅ | ✅ | ✅ yes (behavioural + static) |
| 6000XP | `ccaa-xx15xx` (0x15 / 2026-05-20) | `0x080056d4` / `0x0802aac0` | ✅ | ✅ | 📖 yes (static) |
| XR 60 | `FCAA-08xx` (0x08 / 2026-11-18) | `0x0806f6e0` / `0x08051630` | ✅ | ✅ | 📖 yes (static) |
| GridBOSS | `IAAB-16xx` (0x16 / 2025-09-25) | `0x08026d84` / `0x08026bb8` | ✅ | ✅ | 📖 yes (static) |

Confidence:

- ✅ **12000XP (v07, latest): proven.** The upgrade-acceptance harness
  ([`tests/accept_upgrade_factory_only.py`](../tests/accept_upgrade_factory_only.py)) drives exactly
  `0x21`/`0x22`/`0x23` and accepts all twelve files with no signature; plus the static single-caller
  gating above.
- 📖 **The other four: static.** Crypto present but bound to the packed orchestrator; raw markers
  present; plus the architectural argument (§4). ⚠️ **Not** behaviourally re-emulated per model — the
  upgrade harness is 12000XP-only today. Extending it to drive the raw path on the XR 60 and GridBOSS
  emulators would upgrade these rows from 📖 to ✅.

## 6. Why the emulator accepts bit-tweaked OTAs

It is expected, not a bug. The harness exercises the raw `0x21`-`0x23` path, which is marker-only on
every version (including v06/v07). A tweaked raw image flashes fine as long as the marker words are
preserved. To make the emulator actually exercise the ECDSA check, drive the packed `0x31`-`0x33` path
(so `sub_08036d68` fires); a tweaked image is then rejected unless re-signed — or patch the embedded
public key (`0x080311a1` on 12000XP v07) to a test key you hold and re-sign with its private half, as
[`docs/43`](43-firmware-update-bootloader.md) notes was done once.

## 7. Security note (candidate factory quirk)

The signature is a gate on the **packed** channel, **not** secure boot. The unsigned raw `0x21`-`0x23`
path remains on all current models, so a raw image pushed directly over Modbus — markers intact — is
accepted without a signature. Whether EG4 intends the raw path as a factory/service escape hatch or an
oversight is ❓ unknown; worth a verdict in [`docs/31`](31-factory-quirks.md) if we decide to act on it.
For our own clean-room firmware it means the signing key is **not** a barrier to installing our builds.

## 8. Reproduce

Flat images are rebuilt from the private `lxp-factory` hex (never committed — `.gitignore` covers
`reference/*.bin`):

```
python3 tools/hex2bin.py ../lxp-factory/12000xp/arm-firmware/ceaa-07xx_vE_260214_Br7k5_2.hex \
        reference/ceaa-07xx_vE_260214.bin
python3 tools/hex2bin.py ../lxp-factory/firmware_archive/PCS/FCAA/<file>.hex reference/<out>.bin
```

Method (all static/offline, no network):

1. **Locate the crypto** by scanning for the SHA-256 constants (`0x6a09e667…`, K-table `0x428a2f98…`)
   and the P-256 constants (`p`/`n`/`Gx`/`Gy`/`b`, little-endian) — they sit in one contiguous
   `uECC_Curve` block.
2. **Confirm the trailer** by unpacking a packed file (`lxp-factory/unpack_enc.py`) and checking
   `trailer[0:32] == sha256(payload)`.
3. **Recover the key** from `(digest, r=trailer[32:64], s=trailer[64:96])` on two images and intersect
   the candidates; search the firmware for the resulting 64-byte `x‖y`.
4. **Verify** `r‖s` over `sha256(payload)` with that key (`ecdsa`/`cryptography`), and flip a payload
   byte to confirm rejection.
