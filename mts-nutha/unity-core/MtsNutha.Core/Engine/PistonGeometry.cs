using System;
namespace MtsNutha.Core.Engine
{
    /// <summary>Crank-slider geometry and port timing. Lengths in metres, angles in degrees (crank angle from TDC).</summary>
    public static class PistonGeometry
    {
        /// <summary>Piston distance below TDC at crank angle a: s = r(1-cos a) + l(1 - sqrt(1-(r/l sin a)^2)).</summary>
        public static double PistonTravel(double stroke, double rod, double crankDeg)
        {
            double r = stroke / 2.0, a = MathUtil.Rad(crankDeg), k = r / rod * Math.Sin(a);
            return r * (1 - Math.Cos(a)) + rod * (1 - Math.Sqrt(1 - k * k));
        }

        /// <summary>Crank angle (deg after TDC, 0..180) at which the piston has travelled distance s below TDC.</summary>
        public static double AngleForTravel(double stroke, double rod, double s)
        {
            if (s <= 0) return 0; if (s >= stroke) return 180;
            double lo = 0, hi = 180;
            for (int i = 0; i < 60; i++) { double mid = 0.5 * (lo + hi); if (PistonTravel(stroke, rod, mid) < s) lo = mid; else hi = mid; }
            return 0.5 * (lo + hi);
        }

        /// <summary>Opening angle (deg ATDC) of a port whose top edge is portTopAboveBdc above the piston crown at BDC.</summary>
        public static double PortOpeningAngle(double stroke, double rod, double portTopAboveBdc)
        {
            return AngleForTravel(stroke, rod, stroke - portTopAboveBdc);
        }

        /// <summary>Duration (deg) a downward-opening port stays open (symmetric about BDC).</summary>
        public static double PortDuration(double stroke, double rod, double portTopAboveBdc)
        {
            return 360.0 - 2.0 * PortOpeningAngle(stroke, rod, portTopAboveBdc);
        }

        /// <summary>Port-top height above the crown at BDC that gives the requested duration.</summary>
        public static double PortHeightForDuration(double stroke, double rod, double durationDeg)
        {
            double opening = (360.0 - durationDeg) / 2.0;
            return stroke - PistonTravel(stroke, rod, opening);
        }

        /// <summary>Ignition advance expressed as piston travel before TDC (mm) -> crank degrees BTDC.</summary>
        public static double AdvanceDegFromMm(double stroke, double rod, double mmBtdc)
        {
            return AngleForTravel(stroke, rod, mmBtdc * 1e-3);
        }
    }

    public static class ExhaustTuning
    {
        /// <summary>Graham Bell: tuned length (mm) from piston face to middle of baffle cone.</summary>
        public static double TunedLengthMm(double exhaustDurationDeg, double peakRpm) { return exhaustDurationDeg * 42545.0 / peakRpm; }
        /// <summary>rpm at which a pipe of the given tuned length resonates.</summary>
        public static double ResonanceRpm(double exhaustDurationDeg, double tunedLengthMm) { return exhaustDurationDeg * 42545.0 / tunedLengthMm; }
    }
}
