//Emulate what the 12000XP / 6000XP DSP does with HR 177 GenRatePower (HR176_180-power-caps-fans-FunctionEn2.md).
//
//Runs the DSP's own functions in Ghidra's C28x p-code emulator: the ARM's config block 3 goes through the
//real parser, then the AC-charge cap and the boost controller are called with a chosen load, limit and
//AC source. Powers are 0.1 W inside the DSP; this prints watts.
//
//  analyzeHeadless PROJ_DIR PROJ -process IMAGE.bin -noanalysis -readOnly \
//      -scriptPath "<c28x module>/ghidra_scripts;tools/ghidra" -postScript EmuGenLimit.java
//
//Images and import: docs/56 "Ghidra setup used". The image decides the model (0x80000 = 12000XP).
import ghidra.app.emulator.EmulatorHelper;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.AddressSpace;

public class EmuGenLimit extends GhidraScript {
  static final long STOP = 0x7f0, STACK = 0x500;
  EmulatorHelper emu; AddressSpace sp; boolean xp12;
  // word addresses, per model
  long buf, parse, limit, share, shared, cap, boost, load, imp, state, flags, boostEn, src, srcGen, vbat;

  void w(long a, long v) throws Exception { emu.writeMemoryValue(sp.getAddress(a * 2), 2, v & 0xffff); }
  void l(long a, long v) throws Exception { w(a, v); w(a + 1, v >> 16); }
  long r(long a) throws Exception { return emu.readMemoryByte(sp.getAddress(a * 2)) & 0xff
      | (emu.readMemoryByte(sp.getAddress(a * 2).add(1)) & 0xff) << 8; }

  long call(long fn, long al) throws Exception {
    emu.writeRegister("ACC", al); emu.writeRegister("SP", STACK);
    emu.writeRegister("RPC", STOP); emu.writeRegister("PC", fn);
    for (int n = 0; ; n++) {
      if ((emu.readRegister("PC").longValue() & 0x3fffff) == STOP) break;
      if (!emu.step(monitor)) throw new Exception("step failed at 0x"
          + Long.toHexString(emu.readRegister("PC").longValue()) + ": " + emu.getLastError());
      if (n > 200000) throw new Exception("no return from 0x" + Long.toHexString(fn));
    }
    return (int) emu.readRegister("ACC").longValue();
  }

  /** The ARM's block 3, one byte per DSP word: id at 0x14, HR 177 BE16 at 0x19. */
  void setLimit(int watts) throws Exception {
    for (int i = 0x14; i < 0x34; i++) w(buf + i, 0);
    w(buf + 0x14, 3); w(buf + 0x19, watts >> 8); w(buf + 0x1a, watts & 0xff);
    call(parse, 0x14);
    if (r(limit) != watts) throw new Exception("parser stored " + r(limit) + ", not " + watts);
    call(share, 0);                          // per-unit copy (divided by the parallel unit count)
    if (r(shared) != watts) throw new Exception("per-unit limit " + r(shared) + ", not " + watts);
    open();
  }

  /** Lift the battery-current and rating limits so only the generator limit can bind (the 6000XP's
   *  rating word is 16-bit, so 6553 W is its ceiling here). */
  void open() throws Exception {
    w(vbat, 5200);
    if (xp12) { w(0xb306, 3000); w(0xb30c, 3000); w(0xaf3c, 3000); l(0xae0c, 200000); l(0xae0e, 200000);
      w(0xaf2c, 3000); w(0xabd6, 5200); }
    else { w(0x9c4e, 3000); w(0x9c54, 3000); w(0x9b6d, 3000); w(0x9b6f, 3000); w(0x9b70, 3000);
      w(0x9b08, 65535); w(0x9b68, 3000); w(0x96d2, 5200); }
  }

  void source(boolean gen) throws Exception { w(src, gen ? srcGen : 0); }

  double charge(int loadW) throws Exception { l(load, loadW * 10L); return call(cap, 0) / 10.0; }

  /** Close the loop: AC-input power = load - inverter output, until it settles. */
  double[] boost(int loadW, boolean on) throws Exception {
    w(boostEn, on ? 0x8000 : 0); w(state, 0x10);
    double out = 0, in = 0;
    for (int i = 0; i < 40; i++) { in = loadW - out; l(imp, Math.round(in * 10)); out = (int) call(boost, 0) / 10.0; }
    return new double[] { loadW - out, out };
  }

  public void run() throws Exception {
    xp12 = currentProgram.getMinAddress().getOffset() / 2 <= 0x80000 && currentProgram.getMemory()
        .contains(currentProgram.getAddressFactory().getDefaultAddressSpace().getAddress(0x90000L * 2));
    if (xp12) { buf = 0xad00; parse = 0x92f59; limit = 0xae1d; share = 0x96e38; shared = 0xb30b; cap = 0x9a32e;
      boost = 0x980a1; load = 0xac02; imp = 0xac08; state = 0xade8; boostEn = 0xae04; src = 0xadc1; srcGen = 8;
      vbat = 0xabc6; flags = 0xb2c0; }
    else { buf = 0x98c0; parse = 0x3ee572; limit = 0x9b13; share = 0x3f1e9e; shared = 0x9c53; cap = 0x3f228b;
      boost = 0x3f237c; load = 0x96f0; imp = 0x96f4; state = 0x9ae0; boostEn = 0x9b05; src = 0x9ac4; srcGen = 0x100;
      vbat = 0x96c1; flags = 0x9c07; }
    sp = currentProgram.getAddressFactory().getDefaultAddressSpace();
    println((xp12 ? "12000XP" : "6000XP") + " DSP");
    for (int lim : new int[] { 1000, 3000, 5000 }) {
      emu = new EmulatorHelper(currentProgram);
      try {
        setLimit(lim); source(true);
        StringBuilder sb = new StringBuilder("HR 177 = " + lim + " W, generator: max AC-charge power at load");
        for (int ld : new int[] { 0, 500, 2000, 4000, 6000 }) sb.append("  " + ld + " W -> " + charge(ld));
        println(sb.toString());
        long bits = xp12 ? 0xadd2 : 0x9ad2, grid = xp12 ? 0xb30a : 0x9c52;
        source(false); w(grid, 20);          // the grid-side limit word, 0.1 kW per count
        println("  grid instead of generator, grid limit word = 20 (0.1 kW), no load -> " + charge(0));
        source(true); w(flags, 1); w(bits, 0x20);
        for (int ld : new int[] { 500, 6000 }) for (boolean on : new boolean[] { false, true }) {
          double[] b = boost(ld, on);
          println("  load " + ld + " W, Generator Boost " + (on ? "on " : "off") + ": generator " + b[0]
              + " W, inverter " + b[1] + " W");
        }
        w(flags, 0);
        println("  load 6000 W, boost on, battery-voltage-valid bit clear: generator " + boost(6000, true)[0] + " W");
        w(flags, 1); w(bits, 0);
        println("  load 6000 W, boost on, status bit 5 clear: generator " + boost(6000, true)[0] + " W");
        w(bits, 0x20); source(false);
        println("  load 6000 W, boost on, no generator bit: grid " + boost(6000, true)[0] + " W");
      } finally { emu.dispose(); }
    }
  }
}
