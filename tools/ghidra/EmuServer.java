//Runs DSP functions in Ghidra's C28x p-code emulator on request, over a local socket. tools/dsp_emu.py starts it
//and is the only client; see there for how to use it. Addresses are 16-bit-word addresses.
//
//Commands, one per line, numbers in hex; every reply is one line, "!" first on an error:
//  w ADDR V...        write words            r ADDR N          read words
//  g REG V            set a register         q REG             read a register
//  call FN MAX        call FN, stop on its return or after MAX instructions; replies ACC and the count
//  hook FN            calls to FN return at once (their number is counted); hooks: replies the counts
//  snap / rest        save / restore RAM     quit
import ghidra.app.emulator.EmulatorHelper;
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
