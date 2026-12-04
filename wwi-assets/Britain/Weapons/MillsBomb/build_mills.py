"""Mills bomb No.5 Mk I. Run: python -I build_mills.py [--preview]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import grenade_gen as G
out = os.path.join(HERE, 'export'); os.makedirs(os.path.join(out, 'previews'), exist_ok=True)
G.build('mills', out, 'Mills_No5', '--preview' in sys.argv)
