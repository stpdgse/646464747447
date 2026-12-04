"""Stielhandgranate 15. Run: python -I build_stiel.py [--preview]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import grenade_gen as G
out = os.path.join(HERE, 'export'); os.makedirs(os.path.join(out, 'previews'), exist_ok=True)
G.build('stiel', out, 'Stielhandgranate_15', '--preview' in sys.argv)
