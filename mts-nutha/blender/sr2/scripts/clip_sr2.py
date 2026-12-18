import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "common"))
from lib import *; import build_hero
import importlib.util
spec = importlib.util.spec_from_file_location("clipcheck", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "common", "clipcheck.py")); cc = importlib.util.module_from_spec(spec); spec.loader.exec_module(cc)
if __name__ == "__main__":
    reset(); build_hero.build()
    res = cc.run(tol=0.008, max_report=60)
    sys.exit(1 if res else 0)
