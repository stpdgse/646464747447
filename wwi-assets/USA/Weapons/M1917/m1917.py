"""M1917 Enfield (USA, 1917-1918) geometry module (parametric, see tools/rifle_gen.py). Local frame: origin at trigger grip, +Y muzzle, +Z up."""
import rifle_gen
_m = rifle_gen.make('M1917', 1.175, 0.66, mag='box', bolt='bent', bands=(0.50,0.74), sight='aperture', grip_l=0.34)
build_all, GRIP_R, GRIP_L, BUTT, MUZZLE = _m.build_all, _m.GRIP_R, _m.GRIP_L, _m.BUTT, _m.MUZZLE
