"""7.7 cm FK 96 n.A. Run: python -I build_fk96na.py [--preview]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import field_gun_gen as G  # noqa: E402

P = dict(name='FK96nA', fbx='FK96nA.fbx', seed=91, paint=(94, 96, 84), track=1.53 - 0.075, wheel_r=0.62, axle_z=0.62, trunnion_z=1.00,
         breech_y=-0.18, barrel=2.080, calibre=0.0385, trail=2.00, shield_w=0.96, shield_h=0.90, recoil=0.80,
         elev_min=-12.93, elev_max=15.13, traverse=7.25)
if __name__ == '__main__':
    out = os.path.join(HERE, 'export'); os.makedirs(out, exist_ok=True)
    G.build(P, out, '--preview' in sys.argv)
