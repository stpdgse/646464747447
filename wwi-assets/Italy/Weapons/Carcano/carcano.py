"""Carcano Mod. 1891 (Italy, 1892-1918) geometry module (parametric, see tools/rifle_gen.py). Local frame: origin at trigger grip, +Y muzzle, +Z up."""
import rifle_gen
_m = rifle_gen.make('Carcano', 1.289, 0.78, mag='protruding', bolt='straight', bands=(0.52,0.80), stock_gap=0.03, grip_l=0.38)
build_all, GRIP_R, GRIP_L, BUTT, MUZZLE = _m.build_all, _m.GRIP_R, _m.GRIP_L, _m.BUTT, _m.MUZZLE
