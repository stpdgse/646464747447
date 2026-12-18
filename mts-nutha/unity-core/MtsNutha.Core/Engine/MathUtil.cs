using System;
namespace MtsNutha.Core
{
    public static class MathUtil
    {
        public const double G = 9.80665;
        public const double Rho = 1.18; // air density kg/m3 at ~15 C, Zerbst altitude ~80 m
        public static double Clamp(double x, double a, double b) { return x < a ? a : (x > b ? b : x); }
        public static double Clamp01(double x) { return x < 0 ? 0 : (x > 1 ? 1 : x); }
        public static double Lerp(double a, double b, double t) { return a + (b - a) * t; }
        public static double SmoothStep(double a, double b, double x) { double t = Clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); }
        public static double Rad(double deg) { return deg * Math.PI / 180.0; }
        public static double Deg(double rad) { return rad * 180.0 / Math.PI; }
        public static double RpmToRad(double rpm) { return rpm * 2.0 * Math.PI / 60.0; }
        public static double RadToRpm(double w) { return w * 60.0 / (2.0 * Math.PI); }
        public static double Kmh(double ms) { return ms * 3.6; }
        public static double WrapPi(double a) { while (a > Math.PI) a -= 2 * Math.PI; while (a < -Math.PI) a += 2 * Math.PI; return a; }
    }
}
