//Which conditions lead the 18kPV DSP into each IR 0 code (topics/operating-state.md).
//
//Runs the DSP's own per-state handlers in Ghidra's C28x p-code emulator. Each trial seeds the
//condition flags at random (no fault, single unit), asks the DSP's own predicates what they make of
//them, runs one handler, and traps the call that enters a new state. For every old -> new pair it
//prints how often each predicate held: 100 % or 0 % means the transition depends on it.
//
//  analyzeHeadless PROJ_DIR PROJ -process IMAGE.bin -noanalysis -readOnly \
//      -scriptPath "<c28x module>/ghidra_scripts;tools/ghidra" -postScript EmuState18k.java [TRIALS [SEED]]
//
//Image: fAAB-xx1C_Para375_20240619 or FAAB-xx1C_Para075_20240619. Import: docs/56 "Ghidra setup used".
//Addresses are listed for both; the program name (Para375.bin / Para075.bin) picks the column.
import ghidra.app.emulator.EmulatorHelper;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import java.util.*;

public class EmuState18k extends GhidraScript {
  static final long STOP = 0x7f0, STACK = 0x500;
  static final int[] CODE = {0x00, 0x04, 0x08, 0x0c, 0x10, 0x14, 0x20, 0x28, 0x40, 0xc0, 0x88, 0x80, 0x60, 0x01};
  // per-state handlers in CODE order; then enter-state and the grid, off-grid output, discharge and charge predicates
  static final long[][] ADDR = {
    {0x91577, 0x9184e, 0x91a3a, 0x91b56, 0x91d05, 0x91e86, 0x92015, 0x9212f, 0x922d3, 0x923e8, 0x92517, 0x9267f,
     0x9276d, 0x9287f, 0x90976, 0x90393, 0x9035d, 0x902fa, 0x90344},                         // Para375
    {0x91566, 0x9183a, 0x91a26, 0x91b42, 0x91cf1, 0x91e72, 0x92001, 0x9211b, 0x922bf, 0x923d4, 0x92503, 0x9266b,
     0x92759, 0x9286b, 0x90965, 0x90382, 0x9034c, 0x902e9, 0x90333}};                        // Para075
  static final String[] COND = {"PV", "grid", "EPS-ok", "dischg-ok", "chg-ok"};
  EmulatorHelper emu; AddressSpace sp; long[] ad;

  void w(long a, long v) throws Exception { emu.writeMemoryValue(sp.getAddress(a * 2), 2, v & 0xffff); }
  int r(long a) throws Exception { return emu.readMemoryByte(sp.getAddress(a * 2)) & 0xff
      | (emu.readMemoryByte(sp.getAddress(a * 2).add(1)) & 0xff) << 8; }

  /** Returns AL, or new<<16|old with bit 40 set when the enter-state routine is reached. */
  long call(long fn) throws Exception {
    emu.writeRegister("ACC", 0); emu.writeRegister("SP", STACK);
    emu.writeRegister("RPC", STOP); emu.writeRegister("PC", fn);
    for (int n = 0; n < 5000; n++) {
      long pc = emu.readRegister("PC").longValue() & 0x3fffff;
      if (pc == STOP) return emu.readRegister("ACC").longValue() & 0xffff;
      if (pc == ad[14]) return 1L << 40 | emu.readRegister("ACC").longValue() & 0xffffffffL;
      if (!emu.step(monitor)) throw new Exception("step failed: " + emu.getLastError());
    }
    throw new Exception("no return from 0x" + Long.toHexString(fn));
  }

  void seed(Random q, int old) throws Exception {
    long[] any = {0x10347, 0x10348, 0x10349, 0x1034a, 0x10be7, 0x10be8, 0x10be9, 0x10bea, 0x11542, 0x11543, 0x11544,
                  0x11545, 0x11546, 0x11547, 0x116c2, 0x116c3, 0x10f83, 0x10438, 0x154f, 0x10435};
    for (long a : any) w(a, q.nextInt(0x10000));
    // block words: mostly clear, or nothing but the refusal paths would run
    if (q.nextInt(4) > 0) { w(0x10347, 0); w(0x10348, 0); w(0x1034a, 0); }
    if (q.nextInt(2) > 0) w(0x10be9, 0x260 | q.nextInt(16));           // grid qualified, single-phase bits agree
    if (q.nextInt(2) > 0) w(0x10be7, q.nextInt(2) * 0x380 | q.nextInt(0x80));
    w(0x10435, q.nextInt(3) == 0 ? q.nextInt(0x100) : 0);
    w(0x11542, r(0x11542) & (q.nextInt(4) > 0 ? ~0x40 : 0xffff));
    w(0x1042c, 0); w(0x116d8, 1); w(0x10432, 0); w(0x10433, 0);        // no stop request, no fault
    w(0x154e, 0x2000); w(0x10f86, 0x8000); w(0x10fc0, 0); w(0x116da, 0); w(0x116d7, 1);
    w(0x10437, 0); w(0x10436, 0); w(0x10fc8, 0); w(0x10fda, 0); w(0x11720, q.nextInt(2)); w(0x116ee, q.nextInt(3));
    w(0x11548, q.nextInt(3) == 0 ? 3 : 1);                             // PV: 3 = none, 1 = usable
    w(0x11549, q.nextInt(4)); w(0x10341, 1 + q.nextInt(2)); w(0x10bec, q.nextInt(4));
    w(0x10bce, q.nextInt(3) > 0 ? 0x7f : q.nextInt(0x200));
    if (old == 0x40 && q.nextInt(2) > 0) w(0x11544, r(0x11544) | 0x800);  // AC-couple charge flag: 0x40 -> 0x60
    for (long a = 0x10342; a <= 0x10346; a++) w(a, 1 + q.nextInt(3));  // per-state step counters
    for (long a = 0x11553; a <= 0x1155c; a++) w(a, q.nextInt(10));
    w(0x10428, old); w(0x10429, 0);
  }

  @Override public void run() throws Exception {
    sp = currentProgram.getAddressFactory().getDefaultAddressSpace();
    emu = new EmulatorHelper(currentProgram);
    String[] a = getScriptArgs();
    int trials = a.length > 0 ? Integer.parseInt(a[0]) : 1500;
    long sd = a.length > 1 ? Long.parseLong(a[1]) : 1;
    ad = ADDR[currentProgram.getName().startsWith("Para075") ? 1 : 0];
    Random q = new Random(sd);
    TreeMap<Integer, int[]> into = new TreeMap<>();
    for (int s = 0; s < CODE.length; s++) {
      TreeMap<Integer, int[]> to = new TreeMap<>();
      for (int t = 0; t < trials; t++) {
        seed(q, CODE[s]);
        int[] c = {r(0x11548) == 1 ? 1 : 0, (int) call(ad[15]), (int) call(ad[16]), (int) call(ad[17]), (int) call(ad[18])};
        long x = call(ad[s]);
        if ((x >> 40 & 1) == 0) continue;
        if ((x & 0xffff) != CODE[s]) throw new Exception("old state mismatch");
        int nw = (int) (x >> 16 & 0xffff);
        for (int[] h : new int[][]{to.computeIfAbsent(nw, k -> new int[6]), into.computeIfAbsent(nw, k -> new int[6])}) {
          h[5]++;
          for (int i = 0; i < 5; i++) h[i] += c[i];
        }
      }
      for (var e : to.entrySet()) println(String.format("0x%02X -> 0x%02X  %s", CODE[s], e.getKey(), row(e.getValue())));
    }
    // Forced cases: a fault bit set, then an update request, everything else random
    for (int k = 0; k < 2; k++) for (int s = 0; s < CODE.length; s++) {
      TreeMap<String, Integer> to = new TreeMap<>();
      for (int t = 0; t < 100; t++) {
        seed(q, CODE[s]);
        w(0x10437, 0);
        if (k == 0) w(0x10432, 1); else w(0x1042c, 1);
        long x = call(ad[s]);
        to.merge((x >> 40 & 1) == 0 ? "stays" : String.format("0x%02X", x >> 16 & 0xffff), 1, Integer::sum);
      }
      println(String.format("%s, from 0x%02X: %s", k == 0 ? "FAULT" : "UPDATE", CODE[s], to));
    }
    for (var e : into.entrySet()) println(String.format("ANY  -> 0x%02X  %s", e.getKey(), row(e.getValue())));
    emu.dispose();
  }
  String row(int[] h) {
    StringBuilder b = new StringBuilder(String.format("n=%-5d", h[5]));
    for (int i = 0; i < 5; i++) b.append(String.format(" %s %3d%%", COND[i], Math.round(100.0 * h[i] / h[5])));
    return b.toString();
  }
}
