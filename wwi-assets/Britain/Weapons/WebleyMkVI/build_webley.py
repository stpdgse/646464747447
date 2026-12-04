"""Webley Mk VI. Run: python -I build_webley.py [--preview]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import pistol_gen as G
G.webley(os.path.join(HERE, 'export'), '--preview' in sys.argv)
