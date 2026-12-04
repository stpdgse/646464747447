"""Mosin-Nagant M1891 (Russia, 1891-1918) geometry module (parametric, see tools/rifle_gen.py). Local frame: origin at trigger grip, +Y muzzle, +Z up."""
import rifle_gen
_m = rifle_gen.make('MosinNagant', 1.308, 0.8, mag='internal', bolt='bent', bands=(0.55,0.85), stock_gap=0.03, grip_l=0.40)
build_all, GRIP_R, GRIP_L, BUTT, MUZZLE = _m.build_all, _m.GRIP_R, _m.GRIP_L, _m.BUTT, _m.MUZZLE
