"""Canon de 75 modele 1897 (France), single box-trail, hydro-pneumatic recoil. Run: python -I build_canon75.py [--preview]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import field_gun_gen as G  # noqa: E402

P = dict(name='Canon75M1897', fbx='Canon75M1897.fbx', seed=131, paint=(84, 90, 82), track=1.50, wheel_r=0.65, axle_z=0.65, trunnion_z=1.05,
         breech_y=-0.25, barrel=2.70, calibre=0.075, trail=2.30, shield_w=1.00, shield_h=0.90, recoil=1.05,
         elev_min=-11.0, elev_max=18.0, traverse=3.0, box_trail=True)
if __name__ == '__main__':
    out = os.path.join(HERE, 'export'); os.makedirs(out, exist_ok=True)
    G.build(P, out, '--preview' in sys.argv)
