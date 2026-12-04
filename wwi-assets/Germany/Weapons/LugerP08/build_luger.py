"""Luger P08. Run: python -I build_luger.py [--preview]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import pistol_gen as G
G.luger(os.path.join(HERE, 'export'), '--preview' in sys.argv)
