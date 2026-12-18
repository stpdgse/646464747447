import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path, shots, build_rt
shots.run(build_rt.build, sys.argv[1], sys.argv[2:] or ["q3"])
