"""76.2 mm divisional gun M1902 (Russia). Run: python -I build_putilov76.py [--preview]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import field_gun_gen as G  # noqa: E402

P = dict(name='Putilov76M1902', fbx='Putilov76M1902.fbx', seed=151, paint=(86, 92, 70), track=1.45, wheel_r=0.64, axle_z=0.64, trunnion_z=1.00, breech_y=-0.25, barrel=2.29, calibre=0.0762, trail=2.35, shield_w=1.05, shield_h=0.90, recoil=0.95, elev_min=-6.0, elev_max=17.0, traverse=2.5, box_trail=True)
if __name__ == '__main__':
    out = os.path.join(HERE, 'export'); os.makedirs(out, exist_ok=True)
    G.build(P, out, '--preview' in sys.argv)
