"""Ordnance QF 4.5-inch howitzer (Britain). Run: python -I build_qf45.py [--preview]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import field_gun_gen as G  # noqa: E402

P = dict(name='QF45Howitzer', fbx='QF45Howitzer.fbx', seed=161, paint=(88, 86, 64), track=1.60, wheel_r=0.69, axle_z=0.69, trunnion_z=1.00, breech_y=-0.22, barrel=1.78, calibre=0.1143, trail=2.60, shield_w=1.10, shield_h=0.95, recoil=0.80, elev_min=-5.0, elev_max=45.0, traverse=3.0, box_trail=True)
if __name__ == '__main__':
    out = os.path.join(HERE, 'export'); os.makedirs(out, exist_ok=True)
    G.build(P, out, '--preview' in sys.argv)
