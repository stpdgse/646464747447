using System;
using MtsNutha.Core.Tyres;
namespace MtsNutha.Core.Track
{
    public struct TrackFrame
    {
        public double S;          // arclength along the centreline from the start of the south straight, 0..Total
        public double D;          // lateral offset from the centreline in metres, + = outside (towards the tyre wall)
        public double T;          // D / half width: -1 inner edge .. +1 outer edge
        public double Heading;    // direction of travel (rad, CCW = +)
        public double Curvature;  // 1/radius of the centreline, 0 on straights
        public double HalfWidth;
        public double TurnWeight; // 0 straight .. 1 turn
        public double InsideX, InsideY;
    }

    /// <summary>Mühlenring Nutha sand oval (stadium): long axis = +X, race direction counter-clockwise. Same maths as blender/track/scripts/tk_track.py.</summary>
    public sealed class OvalTrack
    {
        public const double Len = 73.0, R = 26.5;
        public const double WhStraight = 4.5, WhTurn = 5.0;
        public static readonly double Total = 2 * Len + 2 * Math.PI * R;
        public const double StartFinishX = 12.0;
        public static double StartS { get { return StartFinishX + Len / 2; } }
        public double WallOffset = 0.55;     // tyre wall sits this far beyond the outer edge
        public TrackWear Wear = new TrackWear();

        public static double TurnWeight(double s)
        {
            double arc = Math.PI * R; s = ((s % Total) + Total) % Total; double best = 0;
            for (int i = 0; i < 2; i++)
            {
                double a = i == 0 ? Len : 2 * Len + arc, b = i == 0 ? Len + arc : Total;
                if (s >= a && s <= b) return 1.0;
                double d = Math.Min(Math.Min(Math.Abs(s - a), Total - Math.Abs(s - a)), Math.Min(Math.Abs(s - b), Total - Math.Abs(s - b)));
                best = Math.Max(best, 1.0 - MathUtil.SmoothStep(0, 10, d));
            }
            return best;
        }
        public static double HalfWidthAt(double s) { return WhStraight + (WhTurn - WhStraight) * TurnWeight(s); }

        /// <summary>Centreline point and heading at arclength s (CCW).</summary>
        public static void PointAt(double s, out double x, out double y, out double heading)
        {
            s = ((s % Total) + Total) % Total; double arc = Math.PI * R;
            if (s < Len) { x = -Len / 2 + s; y = -R; heading = 0; return; }
            s -= Len;
            if (s < arc) { double a = -Math.PI / 2 + s / R; x = Len / 2 + R * Math.Cos(a); y = R * Math.Sin(a); heading = a + Math.PI / 2; return; }
            s -= arc;
            if (s < Len) { x = Len / 2 - s; y = R; heading = Math.PI; return; }
            s -= Len; double a2 = Math.PI / 2 + s / R; x = -Len / 2 + R * Math.Cos(a2); y = R * Math.Sin(a2); heading = MathUtil.WrapPi(a2 + Math.PI / 2);
        }

        public TrackFrame Project(double x, double y)
        {
            double cx = Math.Max(-Len / 2, Math.Min(Len / 2, x)); double vx = x - cx, vy = y; double dist = Math.Sqrt(vx * vx + vy * vy);
            var f = new TrackFrame(); double arc = Math.PI * R;
            f.D = dist - R;
            if (Math.Abs(x) <= Len / 2) { if (y < 0) { f.S = x + Len / 2; f.Heading = 0; } else { f.S = Len + arc + (Len / 2 - x); f.Heading = Math.PI; } f.Curvature = 0; }
            else if (x > 0) { double a = Math.Atan2(y, x - Len / 2); f.S = Len + R * (a + Math.PI / 2); f.Heading = a + Math.PI / 2; f.Curvature = 1.0 / R; }
            else { double a = Math.Atan2(y, x + Len / 2); if (a < 0) a += 2 * Math.PI; f.S = 2 * Len + arc + R * (a - Math.PI / 2); f.Heading = MathUtil.WrapPi(a + Math.PI / 2); f.Curvature = 1.0 / R; }
            f.S = ((f.S % Total) + Total) % Total;
            f.HalfWidth = HalfWidthAt(f.S); f.TurnWeight = TurnWeight(f.S); f.T = f.D / f.HalfWidth;
            return f;
        }

        static double Groove(double t, double c, double w) { double z = (t - c) / w; return Math.Exp(-z * z); }

        /// <summary>Looseness 0..1 at (t, turn): same formula as the Blender vertex colour, minus noise.</summary>
        public static double LooseBase(double t, double tw)
        {
            double loose = 0.22 + 0.65 * MathUtil.SmoothStep(0.55, 1.0, Math.Abs(t));
            loose -= 0.45 * Groove(t, 0.55, 0.12) * (0.6 + 0.4 * tw) + 0.30 * Groove(t, -0.2, 0.12) * (0.6 + 0.4 * tw) + 0.20 * Groove(t, 0.15, 0.10) * (0.6 + 0.4 * tw);
            return MathUtil.Clamp01(loose);
        }

        public SurfaceSample SurfaceAt(TrackFrame f)
        {
            if (Math.Abs(f.T) > 1.0)
            {
                var g = SurfacePresets.Grass(); g.InsideTrack = false; g.Loose = 0.3; return g;
            }
            double loose = LooseBase(f.T, f.TurnWeight);
            double packed = Wear.Packed(f.S, f.T);
            loose = MathUtil.Clamp01(loose * (1.0 - 0.7 * packed));
            SurfaceSample s = SurfacePresets.Lerp(SurfacePresets.RutLine(), SurfacePresets.LooseTop(), loose);
            // outside berm: loaded, compacted loose sand in the turns
            double berm = MathUtil.SmoothStep(0.72, 1.0, f.T) * (0.3 + 0.7 * f.TurnWeight);
            s = SurfacePresets.Lerp(s, SurfacePresets.Berm(), berm * 0.8);
            s.Loose = loose; s.InsideTrack = true;
            return s;
        }
        public SurfaceSample SurfaceAt(double x, double y) { return SurfaceAt(Project(x, y)); }
        public bool BeyondWall(TrackFrame f) { return f.D > f.HalfWidth + WallOffset; }
    }

    /// <summary>Tyres pack the sand along the lines ridden: grid of packing 0..1 per 1 m of lap and 0.1 of normalised width.</summary>
    public sealed class TrackWear
    {
        const int NS = 313, NT = 20;
        readonly double[] _p = new double[NS * NT];
        static int Ti(double t) { return Math.Max(0, Math.Min(NT - 1, (int)((t + 1.0) * 0.5 * NT))); }
        static int Si(double s) { int i = (int)(((s % OvalTrack.Total) + OvalTrack.Total) % OvalTrack.Total); return i % NS; }
        public double Packed(double s, double t) { return _p[Si(s) * NT + Ti(t)]; }
        public void Pass(double s, double t, double amount)
        {
            int si = Si(s), ti = Ti(t);
            _p[si * NT + ti] = Math.Min(1.0, _p[si * NT + ti] + amount);
            if (ti > 0) _p[si * NT + ti - 1] = Math.Min(1.0, _p[si * NT + ti - 1] + amount * 0.4);
            if (ti < NT - 1) _p[si * NT + ti + 1] = Math.Min(1.0, _p[si * NT + ti + 1] + amount * 0.4);
        }
        /// <summary>sand drifts back loose between heats (raking / wind)</summary>
        public void Relax(double factor) { for (int i = 0; i < _p.Length; i++) _p[i] *= factor; }
    }
}
