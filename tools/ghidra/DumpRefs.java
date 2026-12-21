//List every instruction with its function and resolved references to $REF_OUT (keep it outside the repo: proprietary). Used to find all readers of a DSP RAM word (HR025_062, HR 59-62 section).
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.*;
import ghidra.program.model.symbol.*;
public class DumpRefs extends GhidraScript {
  public void run() throws Exception {
    java.io.PrintWriter pw=new java.io.PrintWriter(new java.io.FileWriter(System.getenv("REF_OUT")));
    InstructionIterator it=currentProgram.getListing().getInstructions(true);
    FunctionManager fm=currentProgram.getFunctionManager();
    while(it.hasNext()){ Instruction i=it.next();
      Function f=fm.getFunctionContaining(i.getAddress());
      StringBuilder sb=new StringBuilder();
      for(Reference r: i.getReferencesFrom()) sb.append(" ->"+r.getToAddress()+":"+r.getReferenceType());
      pw.println(i.getAddress()+"\t"+(f==null?"-":f.getName())+"\t"+i.toString()+"\t"+sb);
    }
    pw.close();
  }
}
