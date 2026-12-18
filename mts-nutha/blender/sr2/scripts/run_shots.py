import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shots, build_hero
views = sys.argv[2:] or ["q3", "side", "front"]
shots.run(build_hero.build, sys.argv[1], views)
