//GhidraRef CASES OUT: runs the cases of c28run.c in Ghidra's p-code interpreter and writes the same output.
//Statuses: 0 finished, 1 too many instructions, 2 step failed.
import ghidra.app.emulator.*;
import ghidra.app.script.GhidraScript;
import ghidra.pcode.emulate.BreakCallBack;
import ghidra.pcode.pcoderaw.PcodeOpRaw;
import ghidra.program.model.address.*;
import java.io.*;
import java.math.BigInteger;
import java.nio.*;
import java.nio.file.*;
import java.util.*;

public class GhidraRef extends GhidraScript {
  static final int RAM = 0x20000, LIMIT = 20000;
  static final String[] R = {"ACC", "P", "XT", "XAR0", "XAR1", "XAR2", "XAR3", "XAR4", "XAR5", "XAR6", "XAR7", "SP", "DP", "PC", "RPC", null, null, "IER", "R0H", "R1H", "R2H", "R3H", "R4H", "R5H", "R6H", "R7H", "STF"};
  static final String[] S0 = {"SXM", "OVM", "TC", "C", "Z", "N", "V", "PM", null, null, "OVC"};
  static final String[] S1 = {"INTM", "DBGM", "PAGE0", "VMAP", "SPA", "LOOP", "EALLOW", "IDLESTAT", "AMODE", "OBJMODE", null, "M0M1MAP", "XF", "ARP"};
  static final String[] F = {"STF_LV", "STF_LU", "STF_NF", "STF_ZF", "STF_NI", "STF_ZI", "STF_TF", null, null, "STF_RND"};
  int stf() { int v = 0; for (int i = 0; i < F.length; i++) if (F[i] != null) v |= (e.readRegister(F[i]).intValue() & 1) << i; return v; }
  EmulatorHelper e; AddressSpace sp; TreeSet<Integer> wr = new TreeSet<>(); boolean watch; HashSet<String> ops = new HashSet<>();
  int w1(String n) { return n.equals("PM") || n.equals("ARP") ? 7 : n.equals("OVC") ? 63 : 1; }
  void unpack(String[] s, int v) { for (int i = 0; i < s.length; i++) if (s[i] != null) { int x = v >> i & w1(s[i]);
      if (s[i].equals("PM")) x = 1 - x & 255; else if (s[i].equals("OVC")) x = (byte) (x << 2) >> 2 & 255;   // the module keeps PM as a signed shift, and OVC sign extended
      e.writeRegister(s[i], x); } }
  int pack(String[] s) { int v = 0; for (int i = 0; i < s.length; i++) if (s[i] != null) { int x = e.readRegister(s[i]).intValue(); if (s[i].equals("PM")) x = 1 - (byte) x; v |= (x & w1(s[i])) << i; } return v; }
  Address at(long w) { return sp.getAddress(w * 2); }
  static byte[] raw(int[] a, int p) { byte[] b = new byte[a[p + 1] * 2]; ByteBuffer.wrap(b).order(ByteOrder.LITTLE_ENDIAN).asIntBuffer().put(a, p + 2, a[p + 1] / 2); return b; }

  public void run() throws Exception {
    String[] g = getScriptArgs(); byte[] f = Files.readAllBytes(Path.of(g[0])); int[] a = new int[f.length / 4];
    ByteBuffer.wrap(f).order(ByteOrder.LITTLE_ENDIAN).asIntBuffer().get(a);
    DataOutputStream o = new DataOutputStream(new BufferedOutputStream(new FileOutputStream(g[1]), 1 << 20));
    sp = currentProgram.getAddressFactory().getDefaultAddressSpace(); e = new EmulatorHelper(currentProgram);
    e.registerDefaultCallOtherCallback(new BreakCallBack() { public boolean pcodeCallback(PcodeOpRaw op) {
      if (ops.add(currentProgram.getLanguage().getUserDefinedOpName((int) op.getInput(0).getOffset()))) println("CALLOTHER " + ops); return true; } });
    var pm = currentProgram.getProgramContext().getRegister("pm_shift");   // product shifts follow PM, instead of what an analyzer proved
    clearListing(currentProgram.getMemory());
    currentProgram.getProgramContext().setValue(pm, at(0), at(0xfffff), BigInteger.ONE);
    byte[] ram = new byte[RAM * 2]; int p = 4;
    e.writeMemory(at(0), ram);
    for (int i = 0; i < a[1]; i++, p += 2 + a[p + 1] / 2) { byte[] b = raw(a, p); if (a[p] < RAM) System.arraycopy(b, 0, ram, a[p] * 2, b.length); e.writeMemory(at(a[p]), b); }
    int[] bl = new int[a[2]]; for (int i = 0; i < a[2]; i++, p += 2 + a[p + 1] / 2) bl[i] = p;
    MemoryAccessFilter mf = new MemoryAccessFilter() {
      protected void processRead(AddressSpace s, long off, int n, byte[] v) { }
      protected void processWrite(AddressSpace s, long off, int n, byte[] v) { if (watch && s == sp) for (long w = off / 2; w <= (off + n - 1) / 2; w++) if (w < RAM) wr.add((int) w); } };
    e.getEmulator().addMemoryAccessFilter(mf);
    byte[] cur = ram.clone(); int last = -1; long steps = 0, t0 = System.nanoTime(), fails = 0;
    for (int i = 0; i < a[3] && !monitor.isCancelled(); i++, p += 29) {
      int q = bl[a[p + 27]];
      if (last >= 0 && last != q) { byte[] b = Arrays.copyOfRange(ram, a[last] * 2, (a[last] + a[last + 1]) * 2); e.writeMemory(at(a[last]), b); System.arraycopy(b, 0, cur, a[last] * 2, b.length); }
      if (last != q) { byte[] b = raw(a, q); e.writeMemory(at(a[q]), b); System.arraycopy(b, 0, cur, a[q] * 2, b.length); last = q; }
      for (int k = 0; k < 27; k++) if (R[k] != null && k != 13) e.writeRegister(R[k], a[p + k] & 0xffffffffL);
      unpack(S0, a[p + 15]); unpack(S1, a[p + 16]); e.writeRegister("RPTC", 0);
      for (int k = 0; k < F.length; k++) if (F[k] != null) e.writeRegister(F[k], a[p + 26] >> k & 1);
      long pc = a[p + 13], end = pc; e.writeRegister("PC", pc);
      int st = 0, n = 0, op = e.readMemory(at(pc), 2)[1] & 255; boolean one = (a[p + 28] & 1) != 0;
      if (one && (op == 0xf6 || op == 0xf7)) end = pc + 1;   // RPT and the next instruction are one unit
      watch = true;
      for (;; n++) {
        long x = e.getExecutionAddress().getOffset() / 2;
        if (one ? n > 0 && (end == pc || x != end && x != pc) : x == 0x7f0 || x == 0x97f7) break;
        if (n >= LIMIT) { st = 1; break; }
        boolean ok; try { ok = e.step(monitor); } catch (Throwable t) { ok = false; }
        if (!ok) { st = 2; if (fails++ < 10) println("fail " + Long.toHexString(x) + " " + e.getLastError()); break; }
      }
      watch = false; steps += n;
      put(o, st); for (int k = 0; k < 27; k++) put(o, k == 26 ? stf() : k == 15 ? pack(S0) : k == 16 ? pack(S1) : k == 13 ? (int) (e.getExecutionAddress().getOffset() / 2) : e.readRegister(R[k]).intValue());
      ArrayList<Integer> ch = new ArrayList<>();
      for (int w : wr) { byte[] b = e.readMemory(at(w), 2); if (b[0] != cur[2 * w] || b[1] != cur[2 * w + 1]) { ch.add(w); ch.add(b[0] & 255 | (b[1] & 255) << 8); e.writeMemory(at(w), new byte[] {cur[2 * w], cur[2 * w + 1]}); } }
      wr.clear(); put(o, ch.size() / 2); for (int v : ch) put(o, v);
    }
    o.close(); println(String.format("REF %d cases, %d instructions, %.1f s", a[3], steps, (System.nanoTime() - t0) / 1e9)); e.dispose();
  }
  static void put(DataOutputStream o, int v) throws IOException { o.writeInt(Integer.reverseBytes(v)); }
}
