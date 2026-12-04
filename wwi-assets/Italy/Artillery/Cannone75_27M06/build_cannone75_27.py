"""Cannone da 75/27 modello 06 (Italy) - Deport recoil field gun. Run: python -I build_cannone75_27.py [--preview]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import field_gun_gen as G  # noqa: E402

P = dict(name='Cannone75_27M06', fbx='Cannone75_27M06.fbx', seed=141, paint=(96, 98, 78), track=1.30, wheel_r=0.62, axle_z=0.62, trunnion_z=1.00, breech_y=-0.25, barrel=2.25, calibre=0.075, trail=2.40, shield_w=1.00, shield_h=0.85, recoil=0.90, elev_min=-10.0, elev_max=18.0, traverse=3.5)
if __name__ == '__main__':
    out = os.path.join(HERE, 'export'); os.makedirs(out, exist_ok=True)
    G.build(P, out, '--preview' in sys.argv)
