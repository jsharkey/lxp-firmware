//C28x and ARM Thumb: disassemble the code that analysis never reached (functions behind pointers, interrupt handlers, switch cases) and make functions of it.
//A run of words counts as code when it decodes without a trap up to a return or an unconditional jump, and touches the stack, a data page or
//another place in the image. Tables stay data. Run it after analysis and before DumpRefs and DecAll (tools/workbench.py does).
import ghidra.app.script.GhidraScript;
import ghidra.app.cmd.disassemble.*;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.mem.*;
import ghidra.program.model.symbol.*;
import java.util.*;
public class FillGaps extends GhidraScript {
  Listing L; FunctionManager F; Memory M; MemoryBlock B; boolean arm;
  int word(Address a) throws Exception { return (M.getByte(a)&0xff)|((M.getByte(a.add(1))&0xff)<<8); }
  long word32(Address a) throws Exception { return word(a)|((long)word(a.add(2))<<16); }
  boolean literal(Address a) throws Exception {     // ARM: a constant that an instruction loads, or a pointer in a table
    if(!arm || (a.getOffset()&3)!=0 || a.add(4).compareTo(B.getEnd())>0) return false;
    for(Reference r: getReferencesTo(a)) if(r.getReferenceType().isData()) return true;
    long v=word32(a); return v>=0x20000000L&&v<0x20040000L || v>=0x08000000L&&v<0x08100000L || v>=0x40000000L&&v<0x40030000L || v>=0xe000e000L&&v<0xe000f000L;
  }
  boolean end(Instruction i){ String n=i.getMnemonicString(); return n.startsWith("LRET")||n.equals("IRET")||(!i.hasFallthrough()&&!i.getFlowType().isCall()); }
  public void run() throws Exception {
    L=currentProgram.getListing(); F=currentProgram.getFunctionManager(); M=currentProgram.getMemory(); B=M.getBlock("ram"); arm=currentProgram.getLanguage().getProcessor().toString().equals("ARM");
    int before=F.getFunctionCount(), kept=0, dropped=0;
    for(int round=0; round<3; round++){
      int made=0;
      Address a=B.getStart();
      while(a!=null && a.compareTo(B.getEnd())<0 && !monitor.isCancelled()){
        Instruction in=L.getInstructionContaining(a);
        if(in!=null){ a=in.getMaxAddress().next(); continue; }
        if(literal(a)){ a=a.add(4); continue; }
        int w=word(a);
        if(w==0||w==0xffff){ a=a.add(2); continue; }
        // one run, linear, from here to its end
        List<Instruction> run=new ArrayList<>(); Address p=a; boolean ok=true, sign=false, ended=false;
        while(run.size()<3000){
          if(p.compareTo(B.getEnd())>=0 || literal(p)){ ok=false; break; }
          Instruction i=L.getInstructionAt(p);
          if(i!=null && !run.isEmpty() && F.getFunctionContaining(p)!=null){ ended=true; break; }   // ran into known code
          if(i==null){
            AddressSet one=new AddressSet(p,p), most=new AddressSet(p,p.add(3));
            DisassembleCommand c=arm? new ArmDisassembleCommand(one,most,true): new DisassembleCommand(one,most,false); c.enableCodeAnalysis(false); c.applyTo(currentProgram);
            i=L.getInstructionAt(p);
          }
          if(i==null || i.getMnemonicString().startsWith("ITRAP")||i.getMnemonicString().startsWith("ESTOP")){ ok=false; if(i!=null) run.add(i); break; }
          run.add(i);
          String t=i.toString();
          if(t.contains("SP")||t.startsWith("MOVW DP")||t.startsWith("LCR")||arm&&(t.startsWith("push")||t.startsWith("bl")||t.startsWith("bx lr")||t.startsWith("b.w")||t.startsWith("ldr"))) sign=true;
          p=i.getMaxAddress().next();
          if(end(i)){ ended=true; break; }
        }
        if(ok&&ended&&sign&&run.size()>=(arm?2:3)){ kept++; a=p; made++; }
        else {
          if(!run.isEmpty()) L.clearCodeUnits(run.get(0).getAddress(), run.get(run.size()-1).getMaxAddress(), false);
          dropped++; a=a.add(2);
        }
      }
      if(made==0) break;
    }
    // functions: at the first loose instruction after an end, unless a function's own code jumps there
    boolean fresh=true; int made=0;
    for(int round=0; round<2; round++){
      fresh=true;
      List<Address> starts=new ArrayList<>(); Address last=null;
      for(Instruction i: L.getInstructions(true)){
        boolean gap=last==null||!last.next().equals(i.getAddress());
        if(F.getFunctionContaining(i.getAddress())!=null){ fresh=true; last=i.getMaxAddress(); continue; }
        if(fresh||gap){
          boolean inner=false;
          for(Reference r: getReferencesTo(i.getAddress())) if(r.getReferenceType().isJump()) inner=true;
          if(!inner||round==1) starts.add(i.getAddress());
        }
        fresh=end(i); last=i.getMaxAddress();
      }
      for(Address s: starts) if(F.getFunctionContaining(s)==null && createFunction(s,null)!=null) made++;
    }
    analyzeChanges(currentProgram);
    int loose=0; for(Instruction i: L.getInstructions(true)) if(F.getFunctionContaining(i.getAddress())==null) loose++;
    println("FillGaps: runs of code "+kept+", words tried as data "+dropped+", functions "+before+" -> "+F.getFunctionCount()+", loose instructions "+loose);
  }
}
