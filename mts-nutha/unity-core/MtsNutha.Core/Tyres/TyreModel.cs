using System;
namespace MtsNutha.Core.Tyres
{
    /// <summary>Contact patch conditions at one wheel.</summary>
    public struct SurfaceSample
    {
        public double Mu;                 // peak friction coefficient
        public double RollingResistance;  // Crr
        public double PeakSlipAngle;      // rad at peak lateral force
        public double PeakSlipRatio;      // slip ratio at peak longitudinal force
        public double Loose;              // 0 packed .. 1 loose (for sound, dust, tyre-pressure effects)
        public double PostPeak;           // 0..1 how far force falls after the peak (0 = none)
        public bool IsGrass;
        public bool InsideTrack;
    }

    public static class SurfacePresets
    {
        // peak mu / rolling resistance / peak slip angle (deg) / post-peak fall  [est, tune with playtests] (see research/physics-research.md 4.1)
        public static SurfaceSample PackedSand() { return Make(0.75, 0.045, 8, 0.18, 0.20); }
        public static SurfaceSample RutLine()    { return Make(0.85, 0.040, 7, 0.16, 0.15); }
        public static SurfaceSample LooseTop()   { return Make(0.45, 0.120, 13, 0.22, 0.38); }
        public static SurfaceSample Berm()       { return Make(0.90, 0.050, 9, 0.17, 0.20); }
        public static SurfaceSample Grass()      { var s = Make(0.60, 0.070, 11, 0.20, 0.30); s.IsGrass = true; return s; }
        public static SurfaceSample DeepDust()   { return Make(0.35, 0.180, 15, 0.25, 0.45); }
        public static SurfaceSample Tarmac()     { return Make(1.05, 0.012, 5, 0.12, 0.08); }
        static SurfaceSample Make(double mu, double crr, double alphaDeg, double kappa, double post)
        {
            return new SurfaceSample { Mu = mu, RollingResistance = crr, PeakSlipAngle = MathUtil.Rad(alphaDeg), PeakSlipRatio = kappa, PostPeak = post, Loose = 0, InsideTrack = true };
        }
        public static SurfaceSample Lerp(SurfaceSample a, SurfaceSample b, double t)
        {
            return new SurfaceSample
            {
                Mu = MathUtil.Lerp(a.Mu, b.Mu, t), RollingResistance = MathUtil.Lerp(a.RollingResistance, b.RollingResistance, t),
                PeakSlipAngle = MathUtil.Lerp(a.PeakSlipAngle, b.PeakSlipAngle, t), PeakSlipRatio = MathUtil.Lerp(a.PeakSlipRatio, b.PeakSlipRatio, t),
                PostPeak = MathUtil.Lerp(a.PostPeak, b.PostPeak, t), Loose = MathUtil.Lerp(a.Loose, b.Loose, t), IsGrass = t > 0.5 ? b.IsGrass : a.IsGrass, InsideTrack = t > 0.5 ? b.InsideTrack : a.InsideTrack
            };
        }
    }

    public sealed class TyreSpec
    {
        public double PressureBar = 1.4;
        public double Width = 0.075;
        public double Radius = 0.27;
        public double GripScale = 1.0;       // tyre compound / knobbliness
        public double CamberStiffness = 0.17; // equivalent slip angle per rad of lean (road ~0.17)
    }

    public static class TyreModel
    {
        const double C = 1.5;
        static readonly double B = Math.Tan(Math.PI / (2 * C));

        /// <summary>normalised saturation curve, 1 at x=1 (peak), falling to (1 - postPeak) for large x</summary>
        public static double Sat(double x, double postPeak)
        {
            double ax = Math.Abs(x);
            double g = Math.Sin(C * Math.Atan(B * ax)) / Math.Sin(C * Math.Atan(B));      // = 1 at ax=1 (approx; peak slightly right of 1)
            double fall = 1.0 - postPeak * MathUtil.SmoothStep(1.0, 3.0, ax);
            return Math.Sign(x) * g * fall;
        }

        /// <summary>Tyre pressure effect on grip: on loose ground lower pressure helps, on hard ground a little higher is better.</summary>
        public static double PressureGrip(TyreSpec t, SurfaceSample s)
        {
            double loose = MathUtil.Clamp01(s.Loose);
            return MathUtil.Clamp(1.0 + 0.15 * (1.4 - t.PressureBar) * (0.3 + loose) , 0.88, 1.18);
        }
        public static double PressureRolling(TyreSpec t, SurfaceSample s)
        {
            double loose = MathUtil.Clamp01(s.Loose);
            return MathUtil.Clamp(1.0 + 0.25 * (t.PressureBar - 1.4) * (1 - loose) - 0.20 * (t.PressureBar - 1.4) * loose, 0.8, 1.3);
        }

        /// <summary>Combined-slip forces. slipRatio = (wR - u)/|u|, alphaEq = slip angle minus camber-equivalent angle (rad), fz in N.
        /// Returns forces in the wheel frame: fx forward on the bike, fy toward +left on the bike.</summary>
        public static void Forces(TyreSpec t, SurfaceSample s, double fz, double slipRatio, double alphaEq, out double fx, out double fy)
        {
            double d = s.Mu * t.GripScale * PressureGrip(t, s) * Math.Max(fz, 0);
            double sx = slipRatio / s.PeakSlipRatio, sy = Math.Tan(alphaEq) / Math.Tan(s.PeakSlipAngle);
            double sig = Math.Sqrt(sx * sx + sy * sy);
            if (sig < 1e-9) { fx = 0; fy = 0; return; }
            double mag = d * Math.Abs(Sat(sig, s.PostPeak));
            fx = mag * sx / sig; fy = -mag * sy / sig;      // force opposes the slip
        }
    }
}
