//Decompile every function to the file named by $DEC_OUT (stays outside the repo: proprietary). docs/56 section 5.
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;
public class DecAll extends GhidraScript {
  public void run() throws Exception {
    DecompInterface d=new DecompInterface(); d.openProgram(currentProgram);
    java.io.PrintWriter pw=new java.io.PrintWriter(new java.io.FileWriter(System.getenv("DEC_OUT")));
    for(Function f: currentProgram.getFunctionManager().getFunctions(true)){
      DecompileResults r=d.decompileFunction(f,60,monitor);
      pw.println("// ===== "+f.getName()+" @"+f.getEntryPoint());
      pw.println(r.getDecompiledFunction()==null? "// fail "+r.getErrorMessage(): r.getDecompiledFunction().getC());
    }
    pw.close();
  }
}
