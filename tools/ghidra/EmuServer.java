//Runs DSP functions in Ghidra's C28x p-code emulator on request, over a local socket. tools/dsp_emu.py starts it
//and is the only client; see there for how to use it. Addresses are 16-bit-word addresses.
//
//Commands, one per line, numbers in hex; every reply is one line, "!" first on an error:
//  w ADDR V...        write words            r ADDR N          read words
//  g REG V            set a register         q REG             read a register
//  call FN MAX        call FN, stop on its return or after MAX instructions; replies ACC and the count
//  hook FN            calls to FN return at once (their number is counted); hooks: replies the counts
//  redir FROM TO      calls to FROM go to TO instead (unredir forgets them all)
//  trial FN MAX [A=V ...]   write the words A=V for good, call FN, undo what it wrote. Replies four lists separated by "|":
//                     ACC, count, XAR1-3 kept (1/0), hash of the path inside FN | A=V words left changed | words read before written |
//                     FROM>TO pairs of instructions not seen before. RAM and peripherals only, all 0 at the first trial; the stack is left out.
//  snap / rest        save / restore RAM     quit
import ghidra.app.emulator.EmulatorHelper;
import ghidra.app.emulator.MemoryAccessFilter;
import ghidra.app.script.GhidraScript;
import ghidra.pcode.emulate.BreakCallBack;
import ghidra.pcode.error.LowlevelError;
import ghidra.pcode.pcoderaw.PcodeOpRaw;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.pcode.Varnode;
import java.io.*;
import java.math.BigInteger;
import java.net.*;
import java.util.*;

public class EmuServer extends GhidraScript {
  static final long STOP = 0x7f0, STACK = 0x500, RAM = 0x20000;
  EmulatorHelper emu; AddressSpace sp; byte[] saved; Address lretr;
  final TreeMap<Long, Integer> hooks = new TreeMap<>();
  final TreeMap<String, Integer> others = new TreeMap<>();

  // Used by tools/parlab: "seg FROM STOP MAX" runs part of a task body, "tap FN A N B M" logs RAM words A..A+N and B..B+M at each entry to FN, "taps" replies and clears the log
  final Map<Long, Long> redir = new HashMap<>();
  final Set<Long> pairs = new HashSet<>();
  final TreeMap<Long, Integer> old = new TreeMap<>(); final TreeSet<Long> reads = new TreeSet<>(); boolean watch;
  static boolean stack(long w) { return w >= STACK - 2 && w < 0x800; }

  /** Notes data reads and writes during a trial. */
  class Watch extends MemoryAccessFilter {
    @Override protected void processRead(AddressSpace s, long off, int size, byte[] v) {
      if (!watch || s != sp) return;
      for (long w = off / 2; w <= (off + size - 1) / 2; w++) if (w < RAM && !stack(w) && !old.containsKey(w)) reads.add(w);
    }
    @Override protected void processWrite(AddressSpace s, long off, int size, byte[] v) {
      if (!watch || s != sp) return;
      watch = false;           // written already: only its address matters, the old value comes from "now"
      for (long w = off / 2; w <= (off + size - 1) / 2; w++) if (!stack(w)) old.putIfAbsent(w, w < RAM ? now.getOrDefault(w, 0) : image(w));
      watch = true;
    }
  }
  final HashMap<Long, Integer> now = new HashMap<>();   // RAM as the trials set it, 0 if never set
  void put(long w, int v) { emu.writeMemory(at(w), new byte[] {(byte) v, (byte) (v >> 8)}); }
  int get(long w) { byte[] b = emu.readMemory(at(w), 2); return (b[0] & 255) | (b[1] & 255) << 8; }

  /** What the image has at W, for writes through a bad pointer. */
  int image(long w) { try { return currentProgram.getMemory().getShort(at(w)) & 0xffff; } catch (Exception e) { return 0; } }

  long span = 0x400;       // how much of the function counts for the path
  boolean blank;
  String trial(long fn, long max, String[] a) throws Exception {
    if (!blank) { emu.writeMemory(at(0), new byte[(int) RAM * 2]); blank = true; }
    for (int i = 3; i < a.length; i++) {
      String[] kv = a[i].split("="); long w = Long.parseLong(kv[0], 16); int v = Integer.parseInt(kv[1], 16);
      put(w, v); now.put(w, v);
    }
    old.clear(); reads.clear();
    for (int i = 1; i < 4; i++) emu.writeRegister("XAR" + i, 0x1110 * i);
    StringBuilder fresh = new StringBuilder();
    emu.writeRegister("SP", STACK); emu.writeRegister("RPC", STOP); emu.writeRegister("PC", fn);
    long n = 0, prev = fn, pc = fn, path = 0; String err = null;
    watch = true;
    try {
      for (; n < max; n++) {
        pc = emu.getExecutionAddress().getOffset() / 2;
        if (pairs.add(prev << 24 | pc)) fresh.append(String.format("%x>%x ", prev, pc));
        if (pc == STOP) break;
        prev = pc;
        if (pc >= fn && pc < fn + span) path = path * 1000003 + pc - fn;
        Long to = redir.get(pc);
        if (to != null && pc != fn) { emu.writeRegister("PC", to); continue; }
        if (!emu.step(monitor)) { err = String.format("! step failed at %x: %s", pc, emu.getLastError()); break; }
      }
    } finally { watch = false; }
    if (err == null && pc != STOP) err = String.format("! no return, at %x", pc);
    boolean kept = true;
    for (int i = 1; i < 4; i++) kept &= emu.readRegister("XAR" + i).longValue() == 0x1110 * i;
    StringBuilder s = new StringBuilder(String.format("%x %x %d %x|", emu.readRegister("ACC").longValue() & 0xffffffffL, n, kept ? 1 : 0, path));
    for (var e : old.entrySet()) { int v = get(e.getKey()); if (v != e.getValue()) { s.append(String.format("%x=%x ", e.getKey(), v)); put(e.getKey(), e.getValue()); } }
    s.append("|"); for (long w : reads) s.append(String.format("%x ", w));
    return err != null ? err : s.append("|").append(fresh).toString();
  }

  long tapFn = -1, tA, tN, tB, tM, stopAt = -1; final StringBuilder log = new StringBuilder();
  void words(long a, long n) { byte[] b = emu.readMemory(at(a), (int) (2 * n)); for (int i = 0; i < b.length; i += 2) log.append(String.format("%02x%02x ", b[i + 1], b[i])); }

  Address at(long word) { return sp.getAddress(word * 2); }

  /** User ops the module leaves open. The TMU operand marker passes its input through. */
  class Other extends BreakCallBack {
    @Override public boolean pcodeCallback(PcodeOpRaw op) throws LowlevelError {
      String nm = currentProgram.getLanguage().getUserDefinedOpName((int) op.getInput(0).getOffset());
      others.merge(nm, 1, Integer::sum);
      Varnode out = op.getOutput();
      var ms = emulate.getMemoryState();
      if (nm.equals("TMU_COND_OPERAND")) ms.setValue(out, ms.getValue(op.getInput(1)));
      else if (out != null) ms.setValue(out, 0);
      return true;
    }
  }

  String call(long fn, long max) throws Exception {
    emu.writeRegister("SP", stopAt < 0 ? STACK : STACK + 0x10); emu.writeRegister("RPC", STOP); emu.writeRegister("PC", fn);
    long n = 0;
    for (; n < max; n++) {
      long pc = emu.getExecutionAddress().getOffset() / 2;
      if (pc == tapFn) { words(tA, tN); words(tB, tM); log.append("/ "); }
      if (pc == STOP || (pc == stopAt && n > 0)) return String.format("%x %x", emu.readRegister("ACC").longValue() & 0xffffffffL, n);
      if (hooks.containsKey(pc) && pc != fn) {
        hooks.merge(pc, 1, Integer::sum);
        emu.writeRegister("PC", lretr.getOffset() / 2);
      }
      if (!emu.step(monitor)) return String.format("! step failed at %x: %s", pc, emu.getLastError());
    }
    return String.format("! no return, at %x", emu.getExecutionAddress().getOffset() / 2);
  }

  String run(String[] a) throws Exception {
    long x = a.length > 1 && !a[0].matches("[gq]") ? Long.parseLong(a[1], 16) : 0;
    switch (a[0]) {
      case "w": {
        byte[] b = new byte[2 * (a.length - 2)];
        for (int i = 2; i < a.length; i++) { int v = Integer.parseInt(a[i], 16); b[2 * i - 4] = (byte) v; b[2 * i - 3] = (byte) (v >> 8); }
        emu.writeMemory(at(x), b); return "ok"; }
      case "r": {
        byte[] b = emu.readMemory(at(x), 2 * Integer.parseInt(a[2], 16));
        StringBuilder s = new StringBuilder();
        for (int i = 0; i < b.length; i += 2) s.append(String.format("%02x%02x ", b[i + 1], b[i]));
        return s.toString(); }
      case "g": emu.writeRegister(a[1], new BigInteger(a[2], 16)); return "ok";
      case "q": return emu.readRegister(a[1]).toString(16);
      case "call": return call(x, Long.parseLong(a[2], 16));
      case "seg": { stopAt = Long.parseLong(a[2], 16); try { return call(x, Long.parseLong(a[3], 16)); } finally { stopAt = -1; } }
      case "tap": tapFn = x; tA = Long.parseLong(a[2], 16); tN = Long.parseLong(a[3], 16); tB = Long.parseLong(a[4], 16); tM = Long.parseLong(a[5], 16); return "ok";
      case "taps": { String r = log.length() == 0 ? "none" : log.toString(); log.setLength(0); return r; }
      case "redir": redir.put(x, Long.parseLong(a[2], 16)); return "ok";
      case "unredir": redir.clear(); return "ok";
      case "span": span = x; return "ok";
      case "forget": pairs.clear(); return "ok";      // the next trial reports every step it takes, not only new ones
      case "trial": return trial(x, Long.parseLong(a[2], 16), a);
      case "hook": hooks.put(x, 0); return "ok";
      case "hooks": return hooks + " " + others;
      case "snap": saved = emu.readMemory(at(0), (int) RAM * 2); return "ok";
      case "rest": emu.writeMemory(at(0), saved); return "ok";
      default: return "! unknown command";
    }
  }

  @Override public void run() throws Exception {
    sp = currentProgram.getAddressFactory().getDefaultAddressSpace();
    emu = new EmulatorHelper(currentProgram);
    emu.getEmulator().addMemoryAccessFilter(new Watch());
    emu.registerDefaultCallOtherCallback(new Other());
    for (Instruction i : currentProgram.getListing().getInstructions(true))
      if (i.getMnemonicString().equals("LRETR")) { lretr = i.getAddress(); break; }
    try (Socket s = new Socket(InetAddress.getLoopbackAddress(), Integer.parseInt(getScriptArgs()[0]));
         BufferedReader in = new BufferedReader(new InputStreamReader(s.getInputStream()));
         PrintWriter out = new PrintWriter(s.getOutputStream(), true)) {
      out.println("ready");
      for (String l; (l = in.readLine()) != null && !l.equals("quit"); ) {
        String r;
        try { r = run(l.trim().split(" ")); } catch (Exception e) { r = "! " + e; }
        out.println(r.replace('\n', ' '));
      }
    }
    emu.dispose();
  }
}
