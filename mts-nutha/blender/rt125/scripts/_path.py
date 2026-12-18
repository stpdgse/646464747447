import sys, os
_c = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "common")
if _c not in sys.path: sys.path.insert(0, _c)
_s = os.path.dirname(os.path.abspath(__file__))
if _s not in sys.path: sys.path.insert(0, _s)
