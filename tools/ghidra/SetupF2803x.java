//Map the F2803x RAM and peripheral frames (approximate, from the TI memory map) for the 6000XP DSP image. docs/56 section 5.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.mem.*;
public class SetupF2803x extends GhidraScript {
  void blk(String n,long w0,long w1,boolean x) throws Exception {
    Memory m=currentProgram.getMemory();
    AddressSpace sp=currentProgram.getAddressFactory().getDefaultAddressSpace();
    Address a=sp.getAddress(w0*2);
    MemoryBlock b=m.createUninitializedBlock(n,a,(w1-w0+1)*2,false);
    b.setRead(true);b.setWrite(true);b.setExecute(x);
    if(!x) b.setVolatile(n.startsWith("PF"));
  }
  public void run() throws Exception {
    blk("M0M1",0x0,0x7ff,true); blk("PF0",0x800,0x1fff,false);
    blk("PF1",0x6000,0x6fff,false); blk("PF2",0x7000,0x7fff,false);
    blk("L0L3",0x8000,0x9fff,true);
  }
}
