"""Run a devtools module under -I: put packing/ on the path, then run it as __main__."""
import runpy
import sys

packing, module, *argv = sys.argv[1:]
sys.path.insert(0, packing)
sys.argv = [module, *argv]
runpy.run_module(module, run_name="__main__")
