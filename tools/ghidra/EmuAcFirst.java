//Emulate what the 12000XP / 6000XP DSP does in AC First when HR 75/201 end PV charging
//(HR064_089-charge-discharge-schedule.md).
//
//Runs the DSP's own functions in Ghidra's C28x p-code emulator: the state choosers, the battery power
//command and the inverter output allowance. AC First, "keep charging" and hybrid mode (HR 110 bit 10)
//are set as flags in DSP RAM. Powers are 0.1 W inside the DSP; this prints watts.
//
//  analyzeHeadless PROJ_DIR PROJ -process IMAGE.bin -noanalysis -readOnly \
//      -scriptPath "<c28x module>/ghidra_scripts;tools/ghidra" -postScript EmuAcFirst.java [FRAMES [TRIALS [SEED]]]
//
//FRAMES (from tools/acfirst_hybrid.py) goes through the DSP's own frame parser, so its flags come from the
//real ARM code. TRIALS randomises every setting word and looks for a case where the HR 75/201 stop changes
//the battery command and the inverter may output power although hybrid mode is off.
//
//Images and import: docs/56 "Ghidra setup used". The image decides the model (0x80000 = 12000XP).
import ghidra.app.emulator.EmulatorHelper;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.AddressSpace;
import java.nio.file.*;
import java.util.*;

public class EmuAcFirst extends GhidraScript {
  static final long STOP = 0x7f0, STACK = 0x500;
  EmulatorHelper emu; AddressSpace sp; boolean xp12;

  void w(long a, long v) throws Exception { emu.writeMemoryValue(sp.getAddress(a * 2), 2, v & 0xffff); }
  void l(long a, long v) throws Exception { w(a, v); w(a + 1, v >> 16); }

  long call(long fn) throws Exception {
    emu.writeRegister("ACC", 0); emu.writeRegister("SP", STACK);
    emu.writeRegister("RPC", STOP); emu.writeRegister("PC", fn);
    for (int n = 0; ; n++) {
      if ((emu.readRegister("PC").longValue() & 0x3fffff) == STOP) break;
      if (!emu.step(monitor)) throw new Exception("step failed at 0x"
          + Long.toHexString(emu.readRegister("PC").longValue()) + ": " + emu.getLastError());
      if (n > 200000) throw new Exception("no return from 0x" + Long.toHexString(fn));
    }
    return emu.readRegister("ACC").longValue();
  }

  /** Healthy unit: grid qualified as the AC source, battery voltage present, no fault, bypass allowed. */
  void setup(boolean acFirst, boolean keep, boolean hybrid, boolean discharge) throws Exception {
    long f = 4 | (acFirst ? 0x10 : 0), b = 1 | (discharge ? 0x800 : 0);
    if (xp12) {
      w(0xadea, 0); w(0xadeb, 0); w(0xaa3c, 0); w(0xadd4, 0); w(0xadd5, 0); w(0xaddd, 0); w(0xade0, 0);
      w(0xb426, 0); w(0xb413, 0); w(0xb300, 1); w(0xae1c, 0); w(0xadc1, 0); w(0xae05, 0);
      w(0xadd2, 0x8000 | 0x20); w(0xadd3, 0x1000 | 0x200 | 0x40 | 0x20);
      w(0xae02, f | (keep ? 0x40 : 0)); w(0xae04, hybrid ? 0x20 : 0); w(0xb2c0, b);
    } else {
      w(0x9ae2, 0); w(0x9ae3, 0); w(0x99fe, 0); w(0x9ad4, 0); w(0x9ad5, 0); w(0x9add, 0); w(0x9ada, 0);
      w(0x9cac, 0); w(0x9c85, 0); w(0x9c48, 1); w(0x9b12, 0); w(0x9ac4, 0); w(0x9ac5, 0); w(0x9b06, 0);
      w(0x9ad2, 0x8000 | 0x20); w(0x9ad3, 0x1000 | 0x200 | 0x40 | 0x20);
      w(0x9b02, f); w(0x9b03, keep ? 1 : 0); w(0x9b05, hybrid ? 0x20 : 0); w(0x9c07, b);
    }
  }

  /** The choosers in the order the standby handler asks them. */
  String state() throws Exception {
    long off = xp12 ? 0x9a779 : 0x3ef6a8, on = xp12 ? 0x987d7 : 0x3ef726, by = xp12 ? 0x9d592 : 0x3ef878;
    if ((call(off) & 0xffff) == 1) return "0x40 off-grid";
    if ((call(on) & 0xffff) == 1) return "0x10 on-grid";
    return (call(by) & 0xffff) == 1 ? "0x11 bypass" : "0x00 standby";
  }

  /** Battery command and inverter output allowance, W. batt < 0 = charging, grid > 0 = importing. */
  String power(int batt, int inv, int grid, int passes) throws Exception {
    if (xp12) {
      w(0xade8, 0x1010); l(0xac0e, batt * 10); l(0xac04, inv * 10); l(0xac08, grid * 10);
      w(0xabc6, 5200); w(0xb305, 3000); w(0xb308, 3000); l(0xae0c, 200000); l(0xae0e, 200000);
      w(0xae29, 0); w(0xaf17, 0); w(0xaf21, 0); w(0xaf2c, 3000); w(0xabd6, 5200);
      w(0xaf0c, 0); w(0xaf10, 0); l(0xaf1e, 0); w(0xaf0f, 0);
    } else {
      w(0x9ae0, 0x1010); l(0x96c8, batt * 10); l(0x96f2, inv * 10); l(0x96f4, grid * 10);
      w(0x96c1, 5200); w(0x9c4d, 3000); w(0x9b6f, 3000); w(0x9b70, 3000); w(0x9c50, 3000);
      w(0x9b08, 65535); w(0x9b1f, 0); w(0x9b56, 0); w(0x9b60, 0); w(0x9b68, 3000); w(0x96d2, 5200);
      w(0x9b4e, 0); w(0x9b4c, 0); l(0x9b5a, 0); w(0x9b4f, 0);
    }
    int b = (int) call(xp12 ? 0x9740a : 0x3f278d), a = 0;
    for (int i = 0; i < passes; i++) a = (int) call(xp12 ? 0x980a1 : 0x3f237c);
    return String.format("battery command %6d W   inverter output allowance %5d W", b / 10, a / 10);
  }

  long r(long a) throws Exception { return emu.readMemoryByte(sp.getAddress(a * 2)) & 0xff
      | (emu.readMemoryByte(sp.getAddress(a * 2).add(1)) & 0xff) << 8; }

  void frames(String file, String m) throws Exception {
    long buf = xp12 ? 0xad00 : 0x98c0, hdr = xp12 ? 0xae02 : 0x9b02, flg = xp12 ? 0xae04 : 0x9b05;
    for (String line : Files.readAllLines(Paths.get(file))) {
      String[] f = line.split(";");
      String hex = f[f.length - 1];
      emu.dispose(); emu = new EmulatorHelper(currentProgram);
      setup(false, false, false, true); w(hdr, 0); w(flg, 0);
      if (!xp12) w(0x9b03, 0);
      for (int i = 0; i < hex.length() / 2; i++) w(buf + i, Integer.parseInt(hex.substring(2 * i, 2 * i + 2), 16));
      call(xp12 ? 0x9da5e : 0x3eea74);                       // header parser, which calls the block parser
      long h = r(hdr), fl = r(flg);
      String keep = xp12 ? "" + (h >> 6 & 1) : "" + (r(0x9b03) & 1);
      println(String.format("%s frame %-28s %-5s HR110 %s: DSP AC First %d keep %s hybrid %d -> %s, %s", m, f[0], f[1],
          f[4].substring(6), h >> 4 & 1, keep, fl >> 5 & 1, state(), power(-3000, 0, 1000, 1)));
    }
  }

  void search(int trials, long seed, String m) throws Exception {
    long cfg = xp12 ? 0xae00 : 0x9b00, hdr = cfg + 2, flg = xp12 ? 0xae04 : 0x9b05, prio = xp12 ? 0xae1c : 0x9b12,
         src = xp12 ? 0xadc1 : 0x9ac4, kw = xp12 ? hdr : 0x9b03;
    int kb = xp12 ? 0x40 : 1, onGrid = 0, matters = 0, outlet = 0, both = 0, bothHybrid = 0;
    Random rnd = new Random(seed);
    int[] v = new int[0x40];
    for (int t = 0; t < trials; t++) {
      setup(true, true, false, rnd.nextBoolean());
      for (int i = 0; i < v.length; i++) v[i] = rnd.nextInt(0x10000);
      v[2] = v[2] & 0x7fff | 0x14;                           // AC First on, not in standby
      if (rnd.nextInt(3) > 0) v[2] &= ~0x100;
      int pi = (int) (prio - cfg); v[pi] = rnd.nextInt(3) == 0 ? rnd.nextInt(7) : 0;
      int s = rnd.nextInt(0x10000), pv = 500 + rnd.nextInt(5500), ld = 100 + rnd.nextInt(5900);
      long[] b = new long[2]; long a = 0; String st = "";
      for (int k = 0; k < 2; k++) {
        for (int i = 0; i < v.length; i++) w(cfg + i, v[i]);
        w(src, s);
        w(kw, k == 1 ? r(kw) | kb : r(kw) & ~kb);
        if (k == 0) st = state();
        String[] p = power(-pv, 0, ld, 1).split("[^-0-9]+");
        b[k] = Long.parseLong(p[1]); a = Long.parseLong(p[2]);
      }
      if (!st.startsWith("0x10")) continue;
      onGrid++;
      boolean hy = (v[(int) (flg - cfg)] & 0x20) != 0, mt = b[0] != b[1], ou = a > 0;
      if (mt) matters++;
      if (ou) outlet++;
      if (mt && ou) { both++; if (hy) bothHybrid++;
        else println(m + " COUNTEREXAMPLE: " + Arrays.toString(v) + " src " + s + " battery " + b[0] + "/" + b[1] + " out " + a); }
    }
    println(String.format("%s search, seed " + seed + ": %d random settings, %d in state 0x10; the stop changes the battery command in %d, the "
        + "inverter may output in %d, both in %d, of which hybrid mode on in %d", m, trials, onGrid, matters, outlet, both, bothHybrid));
  }

  /** Current-loop fragment from the integrator to the final command, with random inputs and registers. */
  void clamp(int trials, long seed, String m) throws Exception {
    long hi = xp12 ? 0xaf27 : 0x9b66, lo = xp12 ? 0xaf26 : 0x9b65, from = xp12 ? 0x90c14 : 0x3e9b4e,
         to = xp12 ? 0x90cdb : 0x3e9bd0;
    long[] in = xp12 ? new long[]{0xae5d, 0xac56, 0xac5a, 0xb38a, 0xb38b, 0xb38c, 0xb38d}
                     : new long[]{0x9764, 0x972e, 0x9732, 0x9d4a, 0x9d4b, 0x9d4c, 0x9d4d};
    Random rnd = new Random(seed);
    int over = 0, reached = 0, zero = 0; long maxAtZero = -99999;
    for (int t = 0; t < trials; t++) {
      setup(true, false, false, true);
      int h = rnd.nextInt(2) == 0 ? 0 : 60 + rnd.nextInt(3000);
      w(hi, h); w(lo, -rnd.nextInt(3000));
      for (long a : in) w(a, rnd.nextInt(6000) - 3000);
      for (int i = -0x30; i < 0; i++) w(STACK + i, rnd.nextInt(6000) - 3000);
      for (int i = 0; i < 8; i++) emu.writeRegister("XAR" + i, 0x600 + rnd.nextInt(0x100));
      if (!xp12) { emu.writeRegister("AR1", rnd.nextInt(6000)); w(0x9b6a, rnd.nextInt(3000)); }
      emu.writeRegister("ACC", rnd.nextInt(6000)); emu.writeRegister("SP", STACK); emu.writeRegister("PC", from);
      for (int n = 0; (emu.readRegister("PC").longValue() & 0x3fffff) != to; n++)
        if (n > 1000 || !emu.step(monitor)) throw new Exception("clamp stuck: " + emu.getLastError());
      long c = (short) (xp12 ? r(0xaeca) : emu.readRegister("AL").longValue());
      if (c > Math.max(50, h)) over++;
      if (h > 0 && c == h) reached++;
      if (h == 0) { zero++; maxAtZero = Math.max(maxAtZero, c); }
    }
    println(String.format("%s clamp search, seed %d: %d random loop states, command above the allowance in %d; reached a "
        + "nonzero allowance exactly in %d; allowance 0 in %d, largest command then %d", m, seed, trials, over, reached, zero, maxAtZero));
  }

  @Override public void run() throws Exception {
    sp = currentProgram.getAddressFactory().getDefaultAddressSpace();
    emu = new EmulatorHelper(currentProgram);
    xp12 = currentProgram.getMemory().contains(sp.getAddress(0x90000L * 2));
    String m = xp12 ? "12000XP" : "6000XP";
    boolean[] ft = {false, true};
    for (boolean ac : ft) for (boolean hy : ft) for (boolean di : ft) {
      setup(ac, true, hy, di);
      println(String.format("%s state: AC First %-5b hybrid %-5b battery may discharge %-5b -> %s", m, ac, hy, di, state()));
    }
    // PV 3000 W all into the battery, inverter idle, grid carrying a 1000 W load
    for (boolean hy : ft) for (boolean keep : new boolean[]{true, false}) {
      setup(true, keep, hy, true);
      println(String.format("%s AC First: hybrid %-5b keep charging %-5b: %s", m, hy, keep, power(-3000, 0, 1000, 1)));
    }
    String[] args = getScriptArgs();
    if (args.length > 0) frames(args[0], m);
    if (args.length > 1) {
      long seed = args.length > 2 ? Long.parseLong(args[2]) : 1;
      search(Integer.parseInt(args[1]), seed, m);
      clamp(Integer.parseInt(args[1]), seed, m);
    }
    emu.dispose();
  }
}
