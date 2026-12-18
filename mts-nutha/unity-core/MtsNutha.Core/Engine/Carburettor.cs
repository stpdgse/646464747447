using System;
namespace MtsNutha.Core.Engine
{
    /// <summary>Slide carburettor: jets + needle + bore -> relative air/fuel ratio (lambda, 1 = stoichiometric, <1 rich, >1 lean).
    /// Reference set-up gives lambda ~0.9 at every throttle position; changing a jet moves only the circuit that is active there.</summary>
    public sealed class Carburettor
    {
        public readonly CarbSpec Spec;
        public double Choke;             // 0..1 (1 = fully closed)
        public double FloodLevel;        // 0..1 flooded bowl/crankcase
        public double TicklerHeld;       // seconds the tickler has been pressed in total (bowl primed after ~1.5 s, floods after ~6 s)
        public bool Primed { get { return TicklerHeld >= 1.5 || FloodLevel > 0.05; } }
        public Carburettor(CarbSpec s) { Spec = s; }

        static double NeedleFactor(int clip) { return 0.88 + 0.06 * (clip - 1); } // 1 -> 0.88 ... 5 -> 1.12

        double Circuit(double thr)
        {
            var s = Spec;
            double idle = s.IdleJet > 0 ? Math.Pow(s.IdleJet / s.RefIdleJet, 2) * (0.7 + 0.3 * s.IdleScrewTurns / 1.5) : 0.0;
            double needle = Math.Pow(s.NeedleJet / s.RefNeedleJet, 2) * NeedleFactor(s.NeedleClip) / NeedleFactor(s.RefNeedleClip);
            double main = Math.Pow(s.MainJet / s.RefMainJet, 2);
            double wI = s.IdleJet > 0 ? 1 - MathUtil.SmoothStep(0.04, 0.18, thr) : 0.0;
            double wM = MathUtil.SmoothStep(0.55, 0.90, thr);
            double wN = 1 - wI - wM;
            if (s.IdleJet <= 0) { /* NKJ: the needle covers 0..3/4 */ }
            return wI * idle + wN * needle + wM * main;
        }

        /// <summary>Lambda at throttle opening thr (0..1). airDensityRatio: 1 = standard day; cold/dense air leans the mixture.</summary>
        public double Lambda(double thr, double airDensityRatio = 1.0)
        {
            var s = Spec;
            double borea = (s.BoreMm * s.BoreMm) / (s.RefBoreMm * s.RefBoreMm);
            double f = Circuit(MathUtil.Clamp01(thr)) * s.FloatLevel;
            double lam = s.LambdaAtRef * borea * airDensityRatio / Math.Max(f, 0.05);
            lam /= (1.0 + 1.1 * Choke);                 // choke starves the air
            lam /= (1.0 + 2.0 * FloodLevel);            // flooded: far too rich
            return lam;
        }

        /// <summary>Largest volume flow the venturi can pass (m3/s), roughly 1.2 kPa depression.</summary>
        public double AirCapacity() { double a = Math.PI / 4.0 * Math.Pow(Spec.BoreMm * 1e-3, 2); return 0.85 * a * 44.7 * Spec.RelaxCapacity; }

        public void PressTickler(double dt) { TicklerHeld += dt; if (TicklerHeld > 6.0) FloodLevel = MathUtil.Clamp01(FloodLevel + 0.25 * dt); }
        public void DrainFlood(double dt, double rate) { FloodLevel = Math.Max(0, FloodLevel - rate * dt); }
    }
}
