"""Ordnance QF 18-pounder Mk I/II (pole trail). Run: python -I build_qf18pdr.py [--preview]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import field_gun_gen as G  # noqa: E402

P = dict(name='QF18pdr', fbx='QF18pdr.fbx', seed=93, paint=(88, 86, 64), track=1.91 - 0.075, wheel_r=0.71, axle_z=0.71, trunnion_z=1.08,
         breech_y=-0.20, barrel=2.34, calibre=0.0419, trail=2.20, shield_w=1.05, shield_h=0.95, recoil=1.0,
         elev_min=-5.0, elev_max=16.0, traverse=4.5)
if __name__ == '__main__':
    out = os.path.join(HERE, 'export'); os.makedirs(out, exist_ok=True)
    G.build(P, out, '--preview' in sys.argv)
