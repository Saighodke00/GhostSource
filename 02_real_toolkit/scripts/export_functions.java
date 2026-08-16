//export_functions.java — Ghidra headless export script (Java, works in all Ghidra versions)
//Exports every non-thunk function's decompiled pseudo-C into a JSON file.
//
//Usage (via analyzeHeadless.bat):
//  -postScript export_functions.java functions_export.json
//
//@category BinLift

import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.*;
import ghidra.app.decompiler.*;
import ghidra.util.task.ConsoleTaskMonitor;
import java.io.*;

public class export_functions extends GhidraScript {

    @Override
    public void run() throws Exception {
        FunctionManager fm = currentProgram.getFunctionManager();
        DecompInterface decomp = new DecompInterface();
        decomp.openProgram(currentProgram);
        ConsoleTaskMonitor taskMonitor = new ConsoleTaskMonitor();

        StringBuilder sb = new StringBuilder();
        sb.append("[\n");
        boolean first = true;
        int count = 0;

        for (Function func : fm.getFunctions(true)) {
            if (func.isThunk() || func.isExternal()) continue;

            DecompileResults result = decomp.decompileFunction(func, 60, taskMonitor);
            if (!result.decompileCompleted()) continue;

            String code = result.getDecompiledFunction().getC();

            // JSON-escape the C code
            String escaped = code
                .replace("\\", "\\\\")
                .replace("\"", "\\\"")
                .replace("\n", "\\n")
                .replace("\r", "\\r")
                .replace("\t", "\\t");

            if (!first) sb.append(",\n");
            first = false;

            sb.append("  {\n");
            sb.append("    \"address\": \"").append(func.getEntryPoint().toString()).append("\",\n");
            sb.append("    \"original_name\": \"").append(jsonEscape(func.getName())).append("\",\n");
            sb.append("    \"pseudo_c\": \"").append(escaped).append("\"\n");
            sb.append("  }");
            count++;
        }

        sb.append("\n]");
        decomp.dispose();

        // Output path comes from script args, default to current dir
        String[] args = getScriptArgs();
        String outPath = (args != null && args.length > 0) ? args[0] : "functions_export.json";

        try (PrintWriter pw = new PrintWriter(new FileWriter(outPath))) {
            pw.print(sb.toString());
        }

        println("Exported " + count + " functions to " + outPath);
    }

    private String jsonEscape(String s) {
        return s.replace("\\", "\\\\").replace("\"", "\\\"");
    }
}
