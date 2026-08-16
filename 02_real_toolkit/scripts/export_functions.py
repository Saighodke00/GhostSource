# export_functions.py
# RUN THIS INSIDE GHIDRA, via headless mode (see run_ghidra.sh).
# Exports every function's decompiled pseudo-C into a single JSON file
# so our Python orchestrator can process it outside Ghidra.

import json
from ghidra.app.decompiler import DecompInterface
from ghidra.util.task import ConsoleTaskMonitor

def run():
    program = getCurrentProgram()
    fm = program.getFunctionManager()
    decomp = DecompInterface()
    decomp.openProgram(program)
    monitor = ConsoleTaskMonitor()

    functions_out = []
    for func in fm.getFunctions(True):
        if func.isThunk() or func.isExternal():
            continue
        result = decomp.decompileFunction(func, 30, monitor)
        if result.decompileCompleted():
            code = result.getDecompiledFunction().getC()
            functions_out.append({
                "address": str(func.getEntryPoint()),
                "original_name": func.getName(),
                "pseudo_c": code,
            })

    out_path = getScriptArgs()[0] if getScriptArgs() else "functions_export.json"
    with open(out_path, "w") as f:
        json.dump(functions_out, f, indent=2)
    print("Exported %d functions to %s" % (len(functions_out), out_path))

run()
