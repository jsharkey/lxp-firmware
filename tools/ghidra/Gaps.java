//Force-disassemble every non-blank word that analysis left undisassembled; write only the new instructions, with references, to $GAP_OUT (outside the repo). Run with -readOnly. Completeness check for DumpRefs (HR025_062, HR 59-62 section).
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.*;
import ghidra.program.model.address.*;
import ghidra.program.model.mem.*;
import ghidra.program.model.symbol.*;
public class Gaps extends GhidraScript {
  public void run() throws Exception {
    Memory m=currentProgram.getMemory(); Listing L=currentProgram.getListing();
    java.io.PrintWriter pw=new java.io.PrintWriter(new java.io.FileWriter(System.getenv("GAP_OUT")));
    java.util.HashSet<Address> old=new java.util.HashSet<>();
    for(Instruction i: L.getInstructions(true)) old.add(i.getAddress());
    MemoryBlock b=m.getBlock("ram");
    Address a=b.getStart();
    while(a.compareTo(b.getEnd())<0){
      int w=(m.getByte(a)&0xff)|((m.getByte(a.add(1))&0xff)<<8);
      if(w!=0xffff && L.getInstructionContaining(a)==null){ try{ disassemble(a);}catch(Exception e){} }
      Instruction i=L.getInstructionContaining(a);
      a = (i!=null)? i.getMaxAddress().add(1) : a.add(2);
    }
    for(Instruction i: L.getInstructions(true)) if(!old.contains(i.getAddress())){
      StringBuilder sb=new StringBuilder();
      for(Reference r: i.getReferencesFrom()) sb.append(" ->"+r.getToAddress()+":"+r.getReferenceType());
      pw.println(i.getAddress()+"\t"+i+"\t"+sb);
    }
    pw.close();
  }
}
