# A TI C28x core for Unicorn

`unicorn-c28x.patch` adds the inverters' DSP as a new CPU to
[Unicorn](https://github.com/unicorn-engine/unicorn), so DSP code runs at near-native speed, in the
same process as the ARM simulator if wanted.  It was written from TI's manuals (SPRU430F, SPRUHS1C).
There is no vendor code in this folder.  The patch is under the licences of Unicorn and QEMU (GPL-2.0;
the new files LGPL-2.1-or-later), not this repo's GPL-3.0.

It also has the CLA, the second core of the 18kPV's and XR 60's DSP ([below](#the-cla)).

It is a CPU only: no PIE, timers, ADC, PWM, serial or CAN.  Those are hooks for the host to fill in.

## Build and use

    tools/dsp_unicorn/install.sh

builds it and replaces the installed Unicorn, in about 20 s.  **Run it again whenever the patch changes**: the emulators refuse an older one.
It does nothing if it is up to date.  By hand:

    git clone https://github.com/unicorn-engine/unicorn && cd unicorn
    git checkout 7c5db94191defc1e04a4f66f4eb1220903cba837
    git apply --whitespace=nowarn .../tools/dsp_unicorn/unicorn-c28x.patch
    mkdir build && cd build
    cmake .. -G Ninja -DCMAKE_BUILD_TYPE=Release -DUNICORN_ARCH="c28x;arm" -DUNICORN_BUILD_TESTS=OFF && ninja
    PYTHONPATH=../bindings/python LIBUNICORN_PATH=$PWD python3 .../tools/dsp_unicorn/example.py

[`../dsp_link.py`](../dsp_link.py) boots the 12000XP's DSP on it from reset and joins it to the ARM.
`example.py` shows a peripheral register and an interrupt; `selftest.c` covers more.

The patch also makes Unicorn faster for the ARM and the C28x.  Results are the same without it, so the released Unicorn still does for ARM-only work.

- ARM stores to RAM mapped without `UC_PROT_EXEC` take the fast path, which makes the battery in [`../bms_sim.py`](../bms_sim.py) twice as fast.
- Hooks for refused accesses (`UC_HOOK_MEM_*_UNMAPPED`, `_PROT`) no longer count as watching a page.  One on all addresses, as the ARM simulator has, kept every
  store to RAM on the slow path.
- A store that a `UC_HOOK_MEM_WRITE_PROT` callback lets through is always done; after a `uc_mem_write` to the same page it was dropped.  And in a Thumb IT block the
  instruction after the block is no longer skipped.  The batteries rely on both (`on_ram()` in `bms_sim_native.c`) and do without where they are missing.
- The check for a stop request, at each block and after each load and store, is inline and no longer a call.  On x86-64 hosts only.
- `uc_mmio_map` pages, and RAM accesses made by helpers such as the C28x interrupt entry, skip the search for the memory region if there are no
  memory hooks.
- With several code or block hooks, a block that only one of them covers calls it directly.  So a hook added while the CPU is running takes
  effect at the next `uc_emu_start` in blocks that had one already.
- C28x jumps to another 4 KB page are chained like those within one.

Together, per simulated second of the 12000XP: DSP 146 to 105 ms, ARM 123 to 90 ms.

## Words and bytes: the rule

**Every address passed to or from a Unicorn call is a byte address: the C28x word address times 2.
Every value in a C28x register is a word address.**

| Byte address (word x 2) | Word address |
|---|---|
| `uc_mem_map/read/write`, `uc_mmio_map` base | `PC`, `RPC`, `SP`, `XAR0`-`XAR7` |
| `uc_emu_start` begin and until, `uc_ctl_set_exits` | `DP` (word address / 64) |
| addresses and sizes in every hook; the offset an MMIO callback gets | `VECBASE` |

Words are little endian and a 32-bit value has its low word first.  A 32-bit access ignores bit 0 of
the word address, as the chip does.  Nothing accesses a single byte of memory: `MOVB` forms read or
read-modify-write the whole word.

## Interrupts

- Raise a maskable one by setting its bit in `IFR` (bit 0 = INT1 ... bit 13 = INT14, 14 = DLOGINT,
  15 = RTOSINT).  It works from inside a hook too.
- It is taken at the start of the next block of code once `IER` has the bit and `ST1.INTM` is 0, also
  straight after `CLRC INTM`, `IRET`, `POP ST1` or a write to `IER`.  So it can arrive a few
  instructions late, never in the middle of a block.  For exact placement, stop with `count` or an
  exit address, set `IFR` and start again.
- Entry saves the 14 words of SPRU430F 3.4, clears the `IFR` and `IER` bits, sets `INTM` and `DBGM`
  and loads the vector from `VECBASE + 2 * n`.  `VECBASE` is 0xD00 unless changed.
- `IRET` restores it.  `TRAP #n` is the same entry without touching `IFR` and `IER`.
- PIE: write 1 to `UC_C28X_REG_PIE` once, and the core has the chip's interrupt controller, with its registers in memory at 0xCE0 and its vectors at
  0xD40 and 0xE00.  To raise INTx.y, set bit y-1 of `PIEIFRx`, then write `BUDGET` or `PIE`.  It waits there until it is enabled, its group has its `PIEACK`
  and the CPU takes it; the lowest y goes first.  Reading `UC_C28X_REG_PIE` gives 1 | the groups without `PIEACK` << 16; save it with the other
  registers.  `PIEACK` itself reads as 0.  Without this, INT1 to INT12 take the plain CPU vector.
- `IDLE` returns from `uc_emu_start` with PC after it.  Set `IFR` and start again to wake.
- Not there: NMI, reset, the illegal-instruction trap (it returns `UC_ERR_INSN_INVALID` instead).

## Peripheral registers

Use `uc_mmio_map` for the peripheral frames; the callbacks get the byte offset and size (2 or 4).  An
instruction such as `INC @x` or `AND @x,#m` makes one read and one write.  `PC` read inside a hook is
the instruction that made the access.  `UC_HOOK_MEM_READ/WRITE` works on RAM as well.  Add code or
memory hooks before the code first runs, or call `uc_ctl_flush_tb` after adding them: blocks already
translated do not get them.

## What is in it

All integer instructions in the 12000XP, 18kPV, 6000XP and XR60 images we listed, and the FPU and TMU ones:
moves, conversions, compares, `MPYF32`/`ADDF32`/`SUBF32` with registers, an immediate or a parallel
load, `ABSF32`, `NEGF32`, `SETFLG`, `MOVST0`, `DIVF32` and `SQRTF32`.

**Anything else stops with `UC_ERR_INSN_INVALID`; nothing is guessed.**  Not there because no image
uses it: the other TMU functions (sine, cosine, arctangent), `MACF32`, `RPTB`, `SAVE`/`RESTORE`,
64-bit floats, VCU, and the C2xLP addressing modes (the 18kPV and XR60 listings have 24 `INC`/`CMPL`
of that kind in a row of consecutive codes, which looks like data).  To add one: a line in `insn.decode`, regenerate
`decode-insn.inc.c` with QEMU's `scripts/decodetree.py --insnwidth 16 --decode decode_insn`, and a
`trans_` function in `translate.c`.

## Budget, cycles and page size

- `UC_C28X_REG_BUDGET`, an `int32_t`: once written, every block of code takes its size off it, and `uc_emu_start` returns before the block that would
  bring it below 0, with PC there.  What is left stays in it, and an interrupt can overdraw it, so add to it to go on.  It does in the generated
  code what a block hook did, without a call.  The size is in words of code, or for the CLA too, whose instructions have two each and take a cycle.
- `uc_ctl_set_page_size` works, from 512 bytes (256 words); 4096 unless set.  `uc_mem_map` and `uc_mmio_map` take multiples of it.  Worth it where registers
  with and without side effects, or code and data that is written often, are close together, as in the 6000XP's DSP.  Blocks end where they do with
  4096, unless one is longer than a page, so the results are the same.

### Cycles

With `UC_C28X_REG_CYCLES` the budget is in cycles of the chip: 1 | flash wait states << 8 | words per flash fetch << 16, written once before the first
start.  `qemu/target/c28x/cycles.inc.c` has the table.  `selftest.c` checks thirteen pieces of code counted by hand.

| | |
|---|---|
| Counted | what SPRU430F chapter 6 gives for each instruction, repeats, branches taken and not; its pipeline protection (4.4) for address registers and for a variable read right after it was written, within a block; interrupt entry, 14; the flash: its wait states after a jump, and as a limit on how fast code can be fetched |
| Left out, so the chip is a little slower | such waits from one block to the next and through pointers; wait states of peripheral registers; the DMA and the CLA taking the bus |
| Approximate | the flash's prefetch: a block takes the longer of its cycles and its fetches |

Nothing was compared with a real chip.  What supports the sum: at each chip's own clock every loop of the four inverters' DSPs is in time, with 20 to 50% to spare.

## The CLA

The CLA is a second core in the same chip, with its own registers, instructions and program counter.  It shares memory with the C28x.  Here it
is an engine of its own: another `uc_open(UC_ARCH_C28X)` with `UC_C28X_REG_CLA` set to 1 before its first start, and the same memory mapped into
both.  `uc_emu_start` at a task's address (MVECT) returns at its `MSTOP`.  [`../dsp_cla.h`](../dsp_cla.h) does that.

- `UC_C28X_REG_CLA_STATE` reads and writes all its registers at once, as `uint32_t[6]`: MR0 to MR3, MSTF, MAR0 | MAR1 << 16.
- It has every instruction that the interpreter in `dsp18k_link_native.c` knows, which are all that the images we ran use.  Any other stops it
  with `UC_ERR_INSN_INVALID`.  Also a branch or `MSTOP` in the delay slots of a branch, which the chip doesn't allow.
- Each engine only notices its own writes to code.  After the C28x has loaded another CLA program: `uc_ctl_flush_tb` on the CLA's.
  `cla_written()` in `dsp_cla.h` notices that.
- Multiply, add and subtract are the host's own, in the generated code on x86-64.  Denormals and NaNs are as on the host; the chip differs there,
  and that was so with the interpreter too.
- Time: a task runs at once; `BUDGET` tells how long it would take.  The pipeline is only there as the three delay slots, and waits for the bus aren't counted.
  What the emulators do with that: `pass()` in `dsp18k_link_native.c`.

Checked against the interpreter, which stays for that: `LXP_CLA=check` runs every task on both and stops at the first difference, and
`cla_check.py` does it with random programs.  `make test-cla` runs both.  So far over six million tasks (18kPV DSP `17`, `1C` and `2B`, XR 60 `09` and `0B`, from reset through an outage) and 90,000
random programs, without a difference.  Both were written from the same manual by the same hand, so a misread manual would not show.
It is 5 times as fast as the interpreter: 1.35 against 6.5 us for a task of 1,240 instructions.

## What its speed hangs on

None of this changes a result: benches of all four models left the same registers and RAM, from reset through an outage.

- Helpers that touch RAM go straight to it where they can (`ram()` in `op_helper.c`).  Interrupt entry, return and the look at the PIE made up 57 to
  90 % of all slow loads.
- The FPU's operations run on the host for ordinary numbers and results, and in softfloat near both ends of the range, where flags may be due.
  640 million operations, both rounding modes, gave the same bits and flags as softfloat alone.
- The CLA's program is write-protected on the C28x's engine and compared again after a write, not before every task.

Tried without success: looking up the next block in generated code instead of the helper (no faster).  Skipping the DSP's exact repeats
isn't worth it either: at most 14 % of the words on the 18kPV, 8 to 10 % on the 12000XP and XR 60 and 0.4 % on the 6000XP, before the cost of finding them.

## How far to trust it

| Check | Result |
|---|---|
| Single instructions, 12000XP, 18kPV and XR60 images, random states, against Ghidra (`cases.py insns`) | 145,849 agree, 621 differ |
| Whole 12000XP functions, random inputs, against Ghidra (`funcs`) | 2,470 agree, 8 differ |
| The big 12000XP interrupt handler, against Ghidra (`isr`) | 53 of 53 finished runs agree |
| FPU and TMU against exact arithmetic (`fpu_check.py`) | all 58,756 documented results agree |
| **Random C built with TI's own compiler 22.6.1, against the same C built for the PC** (`compiler_check.py`) | 137,869 calls, 0 differ |
| Interrupts, `TRAP`, `IDLE`, peripheral hooks (`selftest.c`) | pass |

The differences, looked at by group, not one by one:

- FPU: Ghidra has no underflow/overflow flags, no truncating mode and no denormal handling, and
  converts unsigned numbers as signed.  The exact model sides with the core.
- `MAXL`/`MINL` carry, `MOV @AH,AL,COND` and `MOV32 @ACC,RaH` flags, `MOVP T,@AL`, `TRAP`: the manual
  sides with the core.
- 32-bit accesses to an odd address (`CMPL`, and it fits the 8 functions): Ghidra does not align.
- One `PREAD` case: the reference repeated the instruction, probably a repeat count left over.

Runs where the reference did not finish or random inputs led to wild pointers are not counted: 1,254
of 3,732 function runs and 7 of 60 handler runs.

The reference is Ghidra with the public C28x module, **patched** with `../ghidra/c28x-module-fixes.patch` and
then `ghidra-c28x.patch`: several of
its instructions disagreed with the manual.  So for those, and for `PUSH`/`POP`/`IRET`, this is two
readings of the manual by the same author, not independent evidence.  One shared error was found by running
an image: `MOVDL XT,loc32` has to copy the loaded value up, not XT's old one (SPRU430F, the example on page 295).  Both patches have it right now; the table's
numbers are from before.  Nothing here has been compared with a real chip.  Worth trying on one:

- `ADD loc16,#16` clears V when there is no overflow (the manual's text; most others leave it set).
- Infinity minus infinity and 0 x infinity: the manual is silent.  The core gives +infinity and LVF.
- How integer to float conversions round: to nearest here.
- `F32TOI32`, `F32TOUI32` and `F32TOI16` out of range: saturate here; only `F32TOUI16` documents it.

`compiler_check.py` is the independent one: neither compiler knows our core or Ghidra.  900 functions of 16- and 32-bit integers and floats at five
optimisation levels; 1,082 of the 4,500 builds were skipped at an opcode the core doesn't have (no factory image uses them).  It needs TI's free
compiler, and reaches only the instructions the compiler picks: no `MOVDL`, few saturating or DSP ones.  Two of TI's own bugs came up, wrong
signed compares of widened unsigned values, and the generator avoids them.

Not modelled: cycle counts, wait states, and the pipeline.  An FPU result is visible to the next
instruction, so code that wrongly omits a delay slot works here and fails on the chip.

The 6000XP's images `0A` to `15` need nothing beyond `AND ACC,#16bit<<#16`, which was added for them: each of their 12,671 distinct instructions is
accepted, and `selftest.c` checks the new one.  They run ([docs/95](../../docs/95-6000xp-linked-emulator.md)), but weren't compared with Ghidra.

## Speed

On the 4-core cloud machine this was written on, one core: 50 million instructions a second in the
interrupt handler (1,775 instructions, 35 us a run, against about 16 ms in the Ghidra emulator), 500
million in a two-instruction loop.  Starting and stopping costs 4 us and resetting 64K words of RAM
another 4 us.  A C hook on every instruction costs 2.5 times, on every memory access 7 times.

## Running the checks

    gcc -O2 -I$U/include c28run.c -o c28run $U/build/libunicorn.a -lpthread -lm
    python3 cases.py insns IMAGE.bin LISTING i.cas          # also funcs, isr
    # run GhidraRef.java on i.cas in a Ghidra project of the image -> i.ref
    ./c28run i.cas i.new i.ref && python3 cases.py diff i.cas i.ref i.new LISTING
    python3 fpu_check.py ./c28run /tmp                      # needs no image
    python3 cla_check.py                                    # the CLA; needs no image
    gcc -O1 -I$U/include selftest.c -o selftest $U/build/libunicorn.a -lpthread -lm && ./selftest

The images are proprietary and not in this repo (see `AGENTS.md`); `selftest.c`, `example.py`, `cla_check.py` and
`fpu_check.py` need none.  Case, reference and output files contain image data: keep them out too.

`cases.py` takes a flat image that starts at word 0x80000; the RAM code copy in `funcs` and `isr` is
the 12000XP's.
