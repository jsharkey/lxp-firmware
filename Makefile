# Build the open EG4 12000XP com-MCU firmware -> build/firmware.{elf,bin,hex}
# Requires: arm-none-eabi-gcc (gcc-arm-none-eabi)

TARGET   := firmware
BUILD    := build

# --- Product variant -------------------------------------------------------
# Select the target model.  Both descriptors are always linked in (see
# src/variant.c); this picks the one the build is specialised for and the
# matching flash/partition layout.
#
#   make                 # EG4 12000XP (monolithic image, vectors @0x08000000)
#   make VARIANT=18kpv   # EG4 18kPV   (App over bootloader, vectors @0x0800C800)
#   make VARIANT=6000xp  # EG4 6000XP  (App over bootloader, vectors @0x08005000)
#
VARIANT ?= 12000xp
ifeq ($(VARIANT),18kpv)
  LDSCRIPT    := ldscripts/stm32f103_18kpv_app.ld
  VARIANT_DEF := -DINV_VARIANT_18KPV
  FLASH_ADDR  := 0x0800C800
else ifeq ($(VARIANT),6000xp)
  LDSCRIPT    := ldscripts/stm32f103_6kxp_app.ld
  VARIANT_DEF := -DINV_VARIANT_6000XP
  FLASH_ADDR  := 0x08005000
else ifeq ($(VARIANT),12000xp)
  LDSCRIPT    := ldscripts/stm32f103ve.ld
  VARIANT_DEF :=
  FLASH_ADDR  := 0x08000000
else
  $(error Unknown VARIANT '$(VARIANT)' (use 12000xp, 18kpv or 6000xp))
endif

CROSS    := arm-none-eabi-
CC       := $(CROSS)gcc
OBJCOPY  := $(CROSS)objcopy
SIZE     := $(CROSS)size

SRCS := $(shell find src -name '*.c')
OBJS := $(patsubst src/%.c,$(BUILD)/%.o,$(SRCS))

CPU     := -mcpu=cortex-m3 -mthumb
CFLAGS  := $(CPU) -std=c11 -Og -g3 -ffunction-sections -fdata-sections \
           -Wall -Wextra -Iinclude $(VARIANT_DEF) -MMD -MP
LDFLAGS := $(CPU) -T$(LDSCRIPT) -nostartfiles -Wl,--gc-sections \
           -Wl,-Map=$(BUILD)/$(TARGET).map --specs=nano.specs --specs=nosys.specs

all: $(BUILD)/$(TARGET).bin $(BUILD)/$(TARGET).hex size

$(BUILD)/%.o: src/%.c | $(BUILD)
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) -c $< -o $@

$(BUILD)/$(TARGET).elf: $(OBJS)
	$(CC) $(OBJS) $(LDFLAGS) -o $@

# Header dependencies: -MMD/-MP (CFLAGS) emit a .d per object listing the headers
# it included, so editing a header (e.g. include/inv/settings_map.h) rebuilds every
# object that uses it. Without this a header-only change silently left stale .o's.
-include $(OBJS:.o=.d)

$(BUILD)/$(TARGET).bin: $(BUILD)/$(TARGET).elf
	$(OBJCOPY) -O binary $< $@

$(BUILD)/$(TARGET).hex: $(BUILD)/$(TARGET).elf
	$(OBJCOPY) -O ihex $< $@

size: $(BUILD)/$(TARGET).elf
	$(SIZE) $<

$(BUILD):
	mkdir -p $(BUILD)

clean:
	rm -rf $(BUILD)

# The older harness is switched off (tests/old_harness.py): it calls single routines and reads RAM at addresses found with Ghidra.
# Use test-regressions. This stops before anything is built or a report is overwritten.
OLD_TESTS := test-sim test-sim-ours test-sim-factory test-window regsweep wrsem factory-coverage
ifneq ($(LXP_OLD_TESTS),1)
ifneq ($(filter $(OLD_TESTS),$(MAKECMDGOALS)),)
$(error $(filter $(OLD_TESTS),$(MAKECMDGOALS)): switched off, the older harness. Run `make test-regressions` (AGENTS.md); LXP_OLD_TESTS=1 runs it anyway)
endif
endif
export LXP_OLD_TESTS

# Host-side unit tests (no hardware). Uses the system gcc, not the cross tool.
HOSTCC ?= cc
HOSTFLAGS := -std=c11 -Wall -Wextra -Iinclude
test:
	@mkdir -p $(BUILD)
	$(HOSTCC) $(HOSTFLAGS) tests/test_ringbuf.c -o $(BUILD)/test_ringbuf
	@./$(BUILD)/test_ringbuf
	$(HOSTCC) $(HOSTFLAGS) src/modbus/modbus.c tests/test_modbus.c -o $(BUILD)/test_modbus
	@./$(BUILD)/test_modbus
	$(HOSTCC) $(HOSTFLAGS) src/hmi/hmi.c src/hmi/hmi_model.c tests/test_hmi.c -o $(BUILD)/test_hmi
	@./$(BUILD)/test_hmi
	$(HOSTCC) $(HOSTFLAGS) src/dsp/dsp_config.c src/dsp/dsp_slots.c src/modbus/modbus.c tests/test_dsp_config.c -o $(BUILD)/test_dsp_config
	@./$(BUILD)/test_dsp_config
	$(HOSTCC) $(HOSTFLAGS) src/variant.c tests/test_variant.c -o $(BUILD)/test_variant
	@./$(BUILD)/test_variant
	$(HOSTCC) $(HOSTFLAGS) src/can/bms_can.c tests/test_bms_can.c -o $(BUILD)/test_bms_can
	@./$(BUILD)/test_bms_can
	$(HOSTCC) $(HOSTFLAGS) src/bms/bms_limits.c tests/test_bms_limits.c -o $(BUILD)/test_bms_limits
	@./$(BUILD)/test_bms_limits
	$(HOSTCC) $(HOSTFLAGS) src/sched/acfirst.c tests/test_acfirst.c -o $(BUILD)/test_acfirst
	@./$(BUILD)/test_acfirst
	$(HOSTCC) $(HOSTFLAGS) src/sched/optchg.c tests/test_optchg.c -o $(BUILD)/test_optchg
	@./$(BUILD)/test_optchg
	$(HOSTCC) $(HOSTFLAGS) src/rtc/rtc.c tests/test_rtc.c -o $(BUILD)/test_rtc
	@./$(BUILD)/test_rtc
	$(HOSTCC) $(HOSTFLAGS) src/state/classify.c tests/test_classify.c -o $(BUILD)/test_classify
	@./$(BUILD)/test_classify
	$(HOSTCC) $(HOSTFLAGS) src/state/command.c tests/test_command.c -o $(BUILD)/test_command
	@./$(BUILD)/test_command
	$(HOSTCC) $(HOSTFLAGS) src/safety/safety_cpu.c src/variant.c tests/test_w008.c -o $(BUILD)/test_w008
	@./$(BUILD)/test_w008
	$(HOSTCC) $(HOSTFLAGS) src/energy/energy.c tests/test_energy.c -o $(BUILD)/test_energy
	@./$(BUILD)/test_energy
	$(HOSTCC) $(HOSTFLAGS) src/settings/settings_validate.c tests/test_settings_validate.c -o $(BUILD)/test_settings_validate
	@./$(BUILD)/test_settings_validate
	$(HOSTCC) $(HOSTFLAGS) src/telemetry/telemetry.c tests/test_telemetry.c -o $(BUILD)/test_telemetry
	@./$(BUILD)/test_telemetry
	$(HOSTCC) $(HOSTFLAGS) src/dsp/dsp_rx.c tests/test_dsp_rx.c -o $(BUILD)/test_dsp_rx
	@./$(BUILD)/test_dsp_rx
	$(HOSTCC) $(HOSTFLAGS) src/safety/safety_rx.c src/modbus/modbus.c tests/test_safety_rx.c -o $(BUILD)/test_safety_rx
	@./$(BUILD)/test_safety_rx
	$(HOSTCC) $(HOSTFLAGS) src/sched/dischg_gate.c tests/test_dischg_gate.c -o $(BUILD)/test_dischg_gate
	@./$(BUILD)/test_dischg_gate
	$(HOSTCC) $(HOSTFLAGS) src/relay.c tests/test_ac_transfer.c -o $(BUILD)/test_ac_transfer
	@./$(BUILD)/test_ac_transfer
	$(HOSTCC) $(HOSTFLAGS) src/sched/gen_charge.c tests/test_gen_charge.c -o $(BUILD)/test_gen_charge
	@./$(BUILD)/test_gen_charge
	@python3 tools/reg_coverage.py --check   # T22: a covering test must be recorded in its register's doc
	@python3 tools/pv_headroom.py > /dev/null
	@python3 tests/test_dongle_data.py
	@$(MAKE) --no-print-directory dongle-check

# The dongle register tables (docs/wiring/ARM-UART5-dongle/data/README.md): regenerate them after an
# edit to data/ or to a topic file, or check that they're up to date. Needs PyYAML.
dongle-docs:
	@python3 tools/dongle_data.py
	@python3 tools/dongle_fields.py
	@python3 tools/changelog_docs.py

dongle-check:
	@python3 tools/dongle_data.py --check
	@python3 tools/dongle_fields.py --check
	@python3 tools/changelog_docs.py --check

# Register-coverage bookkeeping (T22): cross-reference the register map, the
# tests, and each register's `## Test coverage` doc section. Read-only.
coverage-report:
	@python3 tools/reg_coverage.py

coverage-check:
	@python3 tools/reg_coverage.py --check

# Whole-surface parity sweep (T23): read every register on both images from one
# seeded state and diff into the committed scoreboard. SLOW (seeds + warm-clones
# each image; minutes), so it is NOT in the default suites -- run on demand.
regsweep: $(BUILD)/$(TARGET).bin $(BUILD)/$(TARGET).elf $(if $(HAVE_FACTORY),$(FACTORY_BIN))
	python3 tests/test_regsweep.py $(if $(HAVE_FACTORY),$(FACTORY_BIN),) --ours-bin $(BUILD)/$(TARGET).bin --ours-elf $(BUILD)/$(TARGET).elf

# Whole-HR write-semantics sweep (T24): boundary vectors on every ranged holding
# register, fresh boot per value, factory verdict vs ours. SLOW (minutes) and
# fresh-boots each value, so it is on-demand, not in the default suites.
wrsem: $(BUILD)/$(TARGET).bin $(BUILD)/$(TARGET).elf $(if $(HAVE_FACTORY),$(FACTORY_BIN))
	python3 tests/test_wrsem_sweep.py $(if $(HAVE_FACTORY),$(FACTORY_BIN),) --ours-bin $(BUILD)/$(TARGET).bin --ours-elf $(BUILD)/$(TARGET).elf

# GPIO-behaviour tests on the Unicorn harness (tools/arm_sim.py). Needs: pip
# install unicorn.
#
# The common tests (tests/test_arm_sim.py) run the SAME test code against each
# firmware image, given as a flat .bin on the command line (it rejects a .hex).
# Target-specific tests that must name internal symbols/addresses live in their
# own files: test_arm_sim_self_only.py (our firmware) and
# test_arm_sim_factory_only.py (the factory image).
#
#   make test-sim          # test-sim-ours + test-sim-factory
#   make test-sim-ours     # build our fw; common + self-only tests on it
#   make factory           # convert $LXP_FACTORY_HEX -> $(FACTORY_BIN)
#   make test-sim-factory  # common + factory-only tests on the factory .bin
#
# The factory image is never committed (it is proprietary). The `factory` target
# converts a vendor .hex into the flat .bin the tests load. `make test-sim` runs
# the factory half only when an image is available (a .hex to convert, or an
# already-built .bin), so it stays green on our firmware alone; point it at a
# prebuilt .bin with FACTORY_BIN=/path (LXP_FACTORY_BIN is honoured too).
# Canonical reference image: the 07-series 12000XP (ceaa-07xx_vE_260214). Drop the
# vendor .hex under reference/ -- the flat .bin is NAMED AFTER IT (so the filename
# says which image, instead of a generic com_flat.bin). Override the hex with
# LXP_FACTORY_HEX, or point straight at a prebuilt .bin with LXP_FACTORY_BIN.
FACTORY_HEX ?= $(or $(LXP_FACTORY_HEX),$(firstword $(wildcard reference/*ceaa-07xx*.hex)))
FACTORY_BIN ?= $(or $(LXP_FACTORY_BIN),$(if $(FACTORY_HEX),reference/$(basename $(notdir $(FACTORY_HEX))).bin,reference/ceaa-07xx_vE_260214.bin))
HAVE_FACTORY := $(or $(strip $(FACTORY_HEX)),$(wildcard $(FACTORY_BIN)))

# The factory flat .bin: convert the vendor Intel .hex (gaps filled with 0xFF,
# every byte at its true flash address -- see hex2bin). Built only if missing;
# `make factory` is the friendly alias. The .bin is named after the .hex.
$(FACTORY_BIN):
	@test -n "$(FACTORY_HEX)" || { \
	  echo "$@: drop the 07-series vendor .hex under reference/ (or set LXP_FACTORY_HEX=/path)"; \
	  exit 1; }
	@mkdir -p $(dir $@)
	python3 tools/hex2bin.py "$(FACTORY_HEX)" "$@"

factory: $(FACTORY_BIN)

# The four test-file invocations (shared by the aggregate and the per-half
# convenience targets, so the command lines live in one place).
SIM_OURS_COMMON = python3 tests/test_arm_sim.py $(BUILD)/$(TARGET).bin
SIM_OURS_SELF   = python3 tests/test_arm_sim_self_only.py $(BUILD)/$(TARGET).bin $(BUILD)/$(TARGET).elf
SIM_FAC_COMMON  = LXP_MODBUS_PORT=dsp python3 tests/test_arm_sim.py $(FACTORY_BIN)
SIM_FAC_ONLY    = python3 tests/test_arm_sim_factory_only.py $(FACTORY_BIN)
# The opt-in C engine (LXP_SIM_NATIVE=1) must match the Python one bit for bit.
SIM_NATIVE      = python3 tests/test_native_sim.py $(BUILD)/$(TARGET).bin
SIM_NATIVE_FAC  = python3 tests/test_native_sim.py $(FACTORY_BIN)
# Cross-image: settings persisted by one firmware are read by the other (needs both).
SIM_CROSS       = python3 tests/test_persist_crossimage.py $(BUILD)/$(TARGET).bin $(FACTORY_BIN)
# Clock, baud and CAN divider registers per model: our build and the factory images that are here.
SIM_CLOCK       = python3 tests/test_clock.py
# ARM->DSP config-push live capture: writes a holding reg over the dongle, then
# captures which config-frame byte moves. Same spec for ours + factory (the
# factory half self-skips when no image is present).
SIM_PUSH        = python3 tests/test_dsp_push.py $(if $(HAVE_FACTORY),$(FACTORY_BIN),) --ours-bin $(BUILD)/$(TARGET).bin --ours-elf $(BUILD)/$(TARGET).elf
# Accumulated energy counters (IR 28-37 / 40-59): factory accumulator vs ours.
SIM_ENERGY      = python3 tests/test_energy.py $(if $(HAVE_FACTORY),$(FACTORY_BIN),) --ours-bin $(BUILD)/$(TARGET).bin --ours-elf $(BUILD)/$(TARGET).elf
# Holding-register write semantics: out-of-range -> exception, read-only, etc.
SIM_WRSEM       = python3 tests/test_settings_validate.py $(if $(HAVE_FACTORY),$(FACTORY_BIN),) --ours-bin $(BUILD)/$(TARGET).bin --ours-elf $(BUILD)/$(TARGET).elf
# ARM-computed telemetry registers: powers /10, Seps 1:1, RunningTime split.
SIM_TELEM       = python3 tests/test_telemetry.py $(if $(HAVE_FACTORY),$(FACTORY_BIN),) --ours-bin $(BUILD)/$(TARGET).bin --ours-elf $(BUILD)/$(TARGET).elf
# USART3 RX demux: Modbus (03/04/06/10) + DSP bootloader (21/22/23); 0x49 rejected.
SIM_DSPRX       = python3 tests/test_dsp_rx.py $(if $(HAVE_FACTORY),$(FACTORY_BIN),) --ours-bin $(BUILD)/$(TARGET).bin --ours-elf $(BUILD)/$(TARGET).elf
# Discharge-by-voltage hysteresis gate: factory oracle (sub_0801ed28) vs the T15
# spec; ours' pure reimplementation is covered by the host test test_dischg_gate.c.
SIM_DGATE       = python3 tests/test_dischg_gate.py $(if $(HAVE_FACTORY),$(FACTORY_BIN),)
# AC-transfer relay decision: factory oracle (sub_08018a7c) vs the T14 spec; ours'
# pure inv_ac_transfer_decide() is covered by the host test test_ac_transfer.c.
SIM_ACXFER      = python3 tests/test_ac_transfer.py $(if $(HAVE_FACTORY),$(FACTORY_BIN),)
# PD11 dry-contact relay debounce: factory timing micro-test (sub_08035ef2). No ours
# reimplementation -- it is a change/debounce behaviour, not a state->relay map (T14).
SIM_RLYDEB      = python3 tests/test_relay_debounce.py $(if $(HAVE_FACTORY),$(FACTORY_BIN),)
SIM_BOARD       = python3 tests/test_board_facts.py $(if $(HAVE_FACTORY),$(FACTORY_BIN),)
# Generator-charge-by-voltage hysteresis gate: factory oracle (sub_08035050) vs the
# T16 spec; ours' pure inv_gen_charge_volt_gate() is covered by test_gen_charge.c.
SIM_GCHG        = python3 tests/test_gen_charge.py $(if $(HAVE_FACTORY),$(FACTORY_BIN),)
# inverter->battery CAN keep-alive TX capture (T11b): 0x305 DLC8 all-zero, both images.
SIM_CANTX       = python3 tests/test_can_tx.py $(if $(HAVE_FACTORY),$(FACTORY_BIN),) --ours-bin $(BUILD)/$(TARGET).bin --ours-elf $(BUILD)/$(TARGET).elf

# --- Factory-image coverage dashboard (docs/42-factory-coverage.md) ---------
# Run the factory-side sim tests with $LXP_COVERAGE set, so arm_sim records every
# factory basic block it executes; coverage_report.py maps those onto the
# recovered function map to produce docs/factory-coverage.md (how much of the
# factory binary our parity tests actually exercise). Pure observation (never
# changes pass/fail), scoped to the factory image by $LXP_COVERAGE_IMAGE.
COV_JSONL    := $(BUILD)/factory_cov.jsonl
COV_MD       := docs/factory-coverage.md
COV_SYMBOLS  := reference/symbols.csv
COV_CLASSIFY := tests/factory_coverage_classify.csv
COV_HMILIST  := reference/hmi_functions.csv
COV_HMI = python3 tools/hmi_classify.py --image $(FACTORY_BIN) \
  --symbols $(COV_SYMBOLS) --callgraph reference/callgraph.txt --out $(COV_HMILIST)
COV_REGEN = python3 tools/coverage_report.py --cov $(COV_JSONL) \
  --symbols $(COV_SYMBOLS) --classify $(COV_CLASSIFY) --hmi-list $(COV_HMILIST) \
  --out $(COV_MD) --image-name $$(basename $(FACTORY_BIN)) \
  --image-hash $$(sha256sum $(FACTORY_BIN) 2>/dev/null | cut -d' ' -f1)

# Standalone dashboard build: factory-side sims with coverage recording on, then
# regenerate docs/factory-coverage.md. Needs the factory image.
factory-coverage: $(BUILD)/$(TARGET).bin $(BUILD)/$(TARGET).elf $(FACTORY_BIN)
	@rm -f $(COV_JSONL)
	@rc=0; export LXP_COVERAGE=$(COV_JSONL) LXP_COVERAGE_IMAGE=$(FACTORY_BIN); \
	$(SIM_FAC_COMMON) || rc=1; $(SIM_FAC_ONLY) || rc=1; $(SIM_CROSS) || rc=1; \
	unset LXP_COVERAGE LXP_COVERAGE_IMAGE; \
	$(COV_HMI); $(COV_REGEN); \
	exit $$rc

# Every block runs even if an earlier one fails; the target fails only at the end
# if any did -- so a red test (e.g. the expected-red dongle/CAN scaffolding)
# never hides the blocks after it. Each file @-prints its own banner header,
# which stays the sole block delimiter (the recipes are @-silent).
test-sim-ours: $(BUILD)/$(TARGET).bin $(BUILD)/$(TARGET).elf
	@rc=0; $(SIM_OURS_COMMON) || rc=1; $(SIM_CLOCK) || rc=1; $(SIM_OURS_SELF) || rc=1; $(SIM_PUSH) || rc=1; $(SIM_ENERGY) || rc=1; $(SIM_WRSEM) || rc=1; $(SIM_TELEM) || rc=1; $(SIM_DSPRX) || rc=1; $(SIM_CANTX) || rc=1; $(SIM_DGATE) || rc=1; $(SIM_ACXFER) || rc=1; $(SIM_RLYDEB) || rc=1; $(SIM_BOARD) || rc=1; $(SIM_GCHG) || rc=1; exit $$rc

test-sim-factory: $(FACTORY_BIN)
	@rc=0; $(SIM_FAC_COMMON) || rc=1; $(SIM_FAC_ONLY) || rc=1; exit $$rc

# The interactive graphic-HMI simulator on screen (tools/factory_hmi_app.py,
# docs/28): renders whatever firmware's real LCD output and feeds the four keys.
# It is firmware-agnostic — defaults to the open-source build; pass FIRMWARE=path
# to run a vendor .hex/.bin instead. Open http://localhost:$(HMI_PORT)/ .
HMI_PORT ?= 8090
FIRMWARE ?=
hmi-sim: $(if $(FIRMWARE),,$(BUILD)/$(TARGET).bin)
	python3 tools/factory_hmi_app.py $(FIRMWARE) --port $(HMI_PORT)

# Convenience: the factory image specifically.
factory-hmi: $(FACTORY_BIN)
	python3 tools/factory_hmi_app.py $(FACTORY_BIN) --port $(HMI_PORT)

# Aggregate: build/convert whatever's needed up front (the factory .bin only when
# an image is available), run all blocks, then fail if any did. Green on our
# firmware alone when there is no factory image.
test-sim: $(BUILD)/$(TARGET).bin $(BUILD)/$(TARGET).elf $(if $(HAVE_FACTORY),$(FACTORY_BIN))
	@rc=0; \
	$(SIM_OURS_COMMON) || rc=1; \
	$(SIM_CLOCK) || rc=1; \
	$(SIM_OURS_SELF) || rc=1; \
	$(SIM_PUSH) || rc=1; \
	$(SIM_ENERGY) || rc=1; \
	$(SIM_WRSEM) || rc=1; \
	$(SIM_TELEM) || rc=1; \
	$(SIM_DSPRX) || rc=1; \
	$(SIM_CANTX) || rc=1; \
	$(SIM_DGATE) || rc=1; \
	$(SIM_ACXFER) || rc=1; \
	$(SIM_RLYDEB) || rc=1; \
	$(SIM_BOARD) || rc=1; \
	$(SIM_GCHG) || rc=1; \
	$(SIM_NATIVE) || rc=1; \
	$(if $(HAVE_FACTORY),$(SIM_NATIVE_FAC) || rc=1; $(SIM_FAC_COMMON) || rc=1; $(SIM_FAC_ONLY) || rc=1; $(SIM_CROSS) || rc=1;,echo "# test-sim: no factory image (set LXP_FACTORY_HEX=... or 'make factory'); ran ours only";) \
	exit $$rc

# Focused time-window micro-tests (docs/35): a cheap complement to test-sim that
# drives ONLY the window-vs-RTC evaluators -- no boot, no Modbus. The SAME vectors
# run against our firmware and the factory image, BOTH under Unicorn: our
# acfirst_window_active() is resolved by symbol from the ELF and called in
# isolation, and the factory evaluators (AC-First / AC-charge) are called the same
# way. Needs `pip install unicorn`; the factory half also needs an image, else it
# skips. Leaves `test` and `test-sim` unchanged -- this is an additional suite.
# (Host-only, toolchain-free coverage of the pure function is in test_acfirst.c.)
test-window: $(BUILD)/$(TARGET).bin $(BUILD)/$(TARGET).elf $(if $(HAVE_FACTORY),$(FACTORY_BIN))
	python3 tests/test_timewindow.py --ours-bin $(BUILD)/$(TARGET).bin --ours-elf $(BUILD)/$(TARGET).elf $(if $(HAVE_FACTORY),$(FACTORY_BIN),)

# The factory 12000XP ARM and DSP, booted and joined over their serial link (tools/dsp_link.py). About 20 s. Needs both images
# (DSP_IMAGE, ARM_IMAGE) and Unicorn with the C28x core (tools/dsp_unicorn), which pip doesn't have, so it isn't part of test-sim.
test-dsp-link:
	python3 tests/test_dsp_link_factory_only.py

# The same pair on a simulated grid: outages, voltage and frequency limits, return to grid.
test-dsp-grid:
	python3 tests/test_dsp_grid_factory_only.py

# Two such pairs on a simulated parallel cable (tools/parallel_link.py): roles, settings sync, switching together. About 45 s.
test-parallel:
	python3 tests/test_parallel_factory_only.py

# Two paralleled 12000XPs on one bank of two EG4 batteries, wired to the first (tools/bench.py: parallel). The first run boots it,
# about 90 s.
test-shared-battery:
	python3 tests/test_shared_battery_factory_only.py

# The same pair against a real unit's Modbus answers. Needs the private captures in ../lxp-factory/dongle-packet-dumps (LXP_CAPTURES).
test-dsp-capture:
	python3 tests/test_dsp_capture_factory_only.py

# The same pair with an EG4 battery's own firmware on the ARM's CAN bus (tools/bms_sim.py). Needs the battery image in ../lxp-factory
# (LXP_FACTORY_DIR or BMS_IMAGE) too.
test-bms-link:
	python3 tests/test_bms_link_factory_only.py

# BATTERIES (default 2) of those, joined by RS485: pack count, sums, and rapid shutdown from the button to every battery. Needs the same.
test-bms-packs:
	python3 tests/test_bms_packs_factory_only.py

# The 18kPV's App 1B and DSP 1C, linked: what isn't the same as on the 12000XP. Needs both images in reference/.
test-18kpv-link:
	python3 tests/test_18kpv_link_factory_only.py

# The 6000XP's App 12 and DSP 12, linked: what isn't the same as on the 12000XP. Needs both images in reference/.
test-6000xp-link:
	python3 tests/test_6000xp_link_factory_only.py

# The 6000XP's PV controller with its own firmware, alone and joined to the other two: strings, bus voltage, outage, faults. Needs also ../lxp-factory.
test-6000xp-pv:
	python3 tests/test_6000xp_pv_factory_only.py

# Load, charging, solar power and an outage on the same bench, with a model of the power stage (docs/100).
test-6000xp-power:
	python3 tests/test_6000xp_power_factory_only.py

# The XR 60's App 07 and DSP 09, linked: what isn't the same as on the 12000XP. Needs both images in reference/.
test-xr60-link:
	python3 tests/test_xr60_link_factory_only.py

# The GridBOSS, alone on a grid and with an 18kPV and two EG4 batteries on its busbar (tools/gridboss_link.py, docs/99). GRIDBOSS=14 for another
# version, BATTERIES=1 and so on for the site. Needs the vendor's files in ../lxp-factory.
test-gridboss:
	python3 tests/test_gridboss_link_factory_only.py

# What must hold on every bench: 1 inverter with 2 batteries, 1 with lead-acid, 2 inverters on one bank of 2, an 18kPV, a 6000XP with 2 and with lead-acid, an XR 60 with its battery and with lead-acid. BENCH=parallel, BATTERIES=3 and so on
# choose others (tools/bench.py, docs/87). Needs the same.
test-benches:
	python3 tests/test_benches_factory_only.py

# Bugs that one factory version brought and a later one repaired: each test must pass on the good versions and catch the bug on the bad one.
# ARM=07 DSP=09 runs them on that firmware only. Needs the vendor's files in ../lxp-factory.
test-regressions:
	python3 tests/test_regressions_factory_only.py

# Acceptance of a vendor's firmware file, by hand and once per file: a dongle sends it over Modbus, the unit installs it. Not in test-linked.
# Alone it lists what is accepted (tests/accepted_upgrades.json); ARM=07 DSP=09 runs those, FORCE=1 again, MODEL=18kpv or 6000xp for other models. Needs the vendor's files too. docs/43.
test-upgrade:
	python3 tests/accept_upgrade_factory_only.py

# lxp-esphome's Update page installs firmware in a simulated factory inverter: browser, the dongle's real firmware in QEMU, ARM and DSP. By hand,
# 15 to 55 minutes. ARM=07 DSP=09 MODEL=18kpv ONLY=faults; needs lxp-esphome, esphome, QEMU and Playwright. docs/43.
test-dongle-upgrade:
	python3 tests/dongle_upgrade_factory_only.py

# Skipping idle loops (tools/idle_skip.h) against running them: the same state bit for bit, on several versions.
test-idle-skip:
	python3 tests/test_idle_skip_factory_only.py

# The DSP's second core on Unicorn (tools/dsp_cla.h) against the interpreter that came before it, task by task, on real firmware and random programs.
test-cla:
	python3 tests/test_cla_factory_only.py

# The pair at a chosen time of day, and its AC First window. Link.clock() and Link.skip() in tools/dsp_link.py.
test-clock:
	python3 tests/test_clock_factory_only.py

# All of the linked emulators' tests above, test-dsp-link to test-clock, from one queue that keeps every core busy (tests/scenarios.py).
# ONLY="rsd unplugged" runs those with one of the words in their name; JOBS=2 limits the processes.
test-linked:
	python3 tests/run_linked.py $(ONLY)

# Flashing helpers (uncomment the one matching your tooling). FLASH_ADDR follows
# the selected VARIANT: 0x08000000 for the 12000XP, 0x0800C800 for the 18kPV App
# (the 18kPV bootloader below that address is NOT part of this image).
# flash-stlink: $(BUILD)/$(TARGET).bin
#	st-flash write $< $(FLASH_ADDR)
# flash-openocd: $(BUILD)/$(TARGET).bin
#	openocd -f interface/stlink.cfg -f target/stm32f1x.cfg \
#	  -c "program $< $(FLASH_ADDR) verify reset exit"

.PHONY: all size clean test test-sim test-sim-ours test-sim-factory test-window test-dsp-link test-dsp-grid test-parallel test-shared-battery test-dsp-capture test-bms-link test-bms-packs test-benches test-18kpv-link test-6000xp-link test-6000xp-pv test-6000xp-power test-xr60-link test-gridboss test-regressions test-idle-skip test-cla test-clock test-upgrade test-dongle-upgrade test-linked coverage-report coverage-check factory-coverage regsweep wrsem factory hmi-sim factory-hmi
