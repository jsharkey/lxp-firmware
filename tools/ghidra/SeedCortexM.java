//Prepare a flat Cortex-M App image for analysis: RAM and peripheral blocks, the vector table, and every function pointer and
//"push {.., lr}" as a function start. Used by tools/workbench.py. Argument: the App's base address (its vector table).
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.lang.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.mem.*;
import java.math.BigInteger;

public class SeedCortexM extends GhidraScript {
  long lo, hi; Register tmode;

  boolean start(long at) throws Exception {
    Address a = toAddr(at);
    if (getInstructionContaining(a) == null) {
      currentProgram.getProgramContext().setValue(tmode, a, a.add(1), BigInteger.ONE);
      if (!disassemble(a)) return false;
    }
    if (getInstructionAt(a) == null) return false;
    if (getFunctionAt(a) == null) createFunction(a, null);
    return true;
  }

  public void run() throws Exception {
    Memory mem = currentProgram.getMemory();
    lo = Long.decode(getScriptArgs()[0]); hi = mem.getMaxAddress().getOffset();
    mem.createUninitializedBlock("ram", toAddr(0x20000000L), 0x40000, false);
    mem.createUninitializedBlock("ccm", toAddr(0x10000000L), 0x10000, false);
    MemoryBlock p = mem.createUninitializedBlock("periph", toAddr(0x40000000L), 0x80000, false);
    p.setVolatile(true);
    tmode = currentProgram.getRegister("TMode");
    int n = 0;
    for (int i = 1; i < 256; i++) {  // the vectors
      long v = mem.getInt(toAddr(lo + 4 * i)) & 0xffffffffL;
      if ((v & 1) == 1 && v > lo && v < hi && start(v - 1)) n++;
    }
    for (long a = lo + 0x100; a < hi - 4; a += 4) {  // stored pointers to a push
      long v = mem.getInt(toAddr(a)) & 0xffffffffL;
      if ((v & 1) == 1 && v > lo + 0x100 && v < hi && isPush(mem, v - 1) && start(v - 1)) n++;
    }
    for (long a = lo + 0x100; a < hi - 4; a += 2)   // prologues that nothing above reached, after a return or padding
      if (isPush(mem, a) && getInstructionContaining(toAddr(a)) == null && afterEnd(mem, a) && start(a)) n++;
    println("seeded " + n + " functions");
  }

  boolean isPush(Memory mem, long a) throws Exception {
    int h = mem.getShort(toAddr(a)) & 0xffff;
    return (h & 0xff00) == 0xb500 && h != 0xb500 + 0xff || h == 0xe92d && (mem.getShort(toAddr(a + 2)) & 0xf000) == 0x4000;
  }

  boolean afterEnd(Memory mem, long a) throws Exception {
    int h = mem.getShort(toAddr(a - 2)) & 0xffff, g = mem.getShort(toAddr(a - 4)) & 0xffff;
    return h == 0x4770 || (h & 0xff00) == 0xbd00 || h == 0 || h == 0xbf00 || g == 0xe8bd || (h & 0xf800) == 0xe000 || getInstructionContaining(toAddr(a - 2)) != null;
  }
}
