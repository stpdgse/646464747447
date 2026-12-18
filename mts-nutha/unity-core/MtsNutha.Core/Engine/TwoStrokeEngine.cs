using System;
namespace MtsNutha.Core.Engine
{
    public enum SeizureStage { Healthy = 0, Tight = 1, Pinging = 2, Scoring = 3, Seized = 4 }

    /// <summary>Torque, mixture, ignition, heat and failure of a single-cylinder two-stroke. Pure maths, no engine/engine-room code.</summary>
    public sealed class TwoStrokeEngine
    {
        public readonly EngineSpec Spec;
        public readonly Carburettor Carb;
        // state
        public double Omega;                 // crank speed rad/s
        public bool Running;
        public double PistonTempC = 20, AirTempC = 18;
        public double Damage;                // 0..1+ seizure damage accumulator
        public double FoulLevel;             // plug fouling from rich running 0..1
        public double LastLambda = 0.9, LastPowerFactor = 1, LastKnock;
        public double LastTorque;            // Nm net at the crank in the last evaluation
        public double AirDensityRatio = 1.0;
        public double IdleOpening = 0.10;    // idle screw/stop: minimum effective throttle
        public double Throttle;              // last commanded 0..1
        public double StallRpm { get { return Spec.IdleRpm * 0.45; } }
        public double Rpm { get { return MathUtil.RadToRpm(Omega); } }
        public bool Seized { get { return Stage == SeizureStage.Seized; } }

        public TwoStrokeEngine(EngineSpec spec, CarbSpec carb) { Spec = spec; Carb = new Carburettor(carb); }

        public SeizureStage Stage
        {
            get { return Damage >= 1.0 ? SeizureStage.Seized : Damage >= 0.6 ? SeizureStage.Scoring : Damage >= 0.3 ? SeizureStage.Pinging : Damage >= 0.1 ? SeizureStage.Tight : SeizureStage.Healthy; }
        }

        // ---------- torque model --------------------------------------------------------------
        public double PeakTorqueNm()
        {
            double bmep = Spec.BmepBar * 1e5;
            double crFactor = 1.0 + 0.045 * (Spec.EffectiveCR - Spec.RefEffectiveCR);
            double shift = Spec.PortRpmShift;
            double bandBonus = 1.0 + 0.00012 * shift;           // wider/higher ports: more mixture per cycle at the top, same torque lower down
            return bmep * Spec.Displacement / (2.0 * Math.PI) * crFactor * bandBonus;
        }

        /// <summary>Shape factor of the stock-fitted torque curve (1 at peak torque). Quadratic below, steeper above, tuned so power peaks at PeakPowerRpm.</summary>
        public double CurveShape(double rpm)
        {
            double shift = Spec.PortRpmShift;
            double nt = Spec.PeakTorqueRpm + shift * 0.8, np = Spec.PeakPowerRpm + shift;
            double x = rpm / nt, xp = np / nt;
            double d = xp - 1.0; double b = 1.0 / (d * d + 2 * xp * d);
            double a = 1.82;
            double f = x <= 1 ? 1 - a * (1 - x) * (1 - x) : 1 - b * (x - 1) * (x - 1);
            double over = MathUtil.SmoothStep(Spec.RedlineRpm, Spec.RedlineRpm + 1200, rpm);   // rev limiter / valve-float equivalent
            return Math.Max(f, 0.0) * (1 - over);
        }

        public double PipeBump(double rpm)
        {
            if (Spec.PipeLengthMm <= 0 || Spec.PipeGain <= 0) return 1.0;
            double nres = ExhaustTuning.ResonanceRpm(Spec.ExhaustDur, Spec.PipeLengthMm);
            double z = (rpm - nres) / (Spec.PipeWidth * nres);
            return 1.0 + Spec.PipeGain * Math.Exp(-z * z);
        }

        public double IgnitionFactor()
        {
            double d = Spec.IgnitionAdvanceDeg - Spec.OptimalAdvanceDeg;
            return MathUtil.Clamp(1.0 - 0.0016 * d * d, 0.5, 1.0);
        }

        public static double MixtureFactor(double lambda)
        {
            double dl = lambda - 0.9;
            if (lambda > 1.45 || lambda < 0.28) return 0.0;      // misfire / will not fire
            return dl >= 0 ? Math.Max(0, 1 - 3.0 * dl * dl) : Math.Max(0, 1 - 1.5 * dl * dl);
        }

        /// <summary>Volumetric limit of the carburettor at the given rpm (1 = no restriction).</summary>
        public double AirLimit(double rpm)
        {
            double demand = Spec.Displacement * rpm / 60.0 * 0.85;
            double cap = Carb.AirCapacity();
            double r = demand / cap;
            return 1.0 / Math.Pow(1.0 + Math.Pow(r, 4), 0.25);
        }

        /// <summary>Full-throttle net torque at the crank in Nm at the given rpm, including mixture, ignition, carb, pipe and damage.</summary>
        public double FullThrottleTorque(double rpm, double thr = 1.0)
        {
            double lam = Carb.Lambda(thr, AirDensityRatio);
            double t = PeakTorqueNm() * CurveShape(rpm) * PipeBump(rpm) * IgnitionFactor() * MixtureFactor(lam) * AirLimit(rpm) * (1.0 - Spec.BackPressureLoss);
            t *= (1.0 - 0.7 * Math.Min(FoulLevel, 1.0));
            t *= DamageFactor();
            return t;
        }

        double DamageFactor() { switch (Stage) { case SeizureStage.Tight: return 0.92; case SeizureStage.Pinging: return 0.8; case SeizureStage.Scoring: return 0.55; case SeizureStage.Seized: return 0.0; default: return 1.0; } }

        /// <summary>Net torque on the crank for the given throttle (0..1). Negative when closed (engine braking).</summary>
        public double NetTorque(double throttle)
        {
            Throttle = throttle;
            if (!Running) { LastTorque = 0; return 0; }
            double rpm = Rpm, thr = Math.Max(throttle, IdleOpening);
            double lam = Carb.Lambda(thr, AirDensityRatio); LastLambda = lam; LastPowerFactor = MixtureFactor(lam);
            double drive = Math.Pow(thr, 0.85) * FullThrottleTorque(rpm, thr);
            double drag = PeakTorqueNm() * 0.13 * (0.4 + 0.6 * rpm / Spec.PeakPowerRpm) * (1.0 - 0.6 * thr);
            LastTorque = drive - drag;
            return LastTorque;
        }

        // ---------- heat and failure -------------------------------------------------------------
        public double HeatInputW(double thr, double rpm)
        {
            double lam = LastLambda;
            double heat = 1.0 + 2.5 * Math.Max(0, lam - 0.9) - 0.8 * Math.Max(0, 0.9 - lam);
            double ign = 1.0 + 0.02 * Math.Max(0, Spec.IgnitionAdvanceDeg - Spec.OptimalAdvanceDeg) + 0.012 * Math.Max(0, Spec.OptimalAdvanceDeg - Spec.IgnitionAdvanceDeg);
            double load = Math.Pow(MathUtil.Clamp01(Math.Max(thr, IdleOpening)), 1.3);
            double q = Spec.MaxHeatW * load * (rpm / Spec.PeakPowerRpm) * heat * ign * (1.0 + 0.4 * Math.Max(0, Spec.EffectiveCR - Spec.RefEffectiveCR) / 3.0);
            return Running ? q : 0.0;
        }

        public double CoolingW_per_K(double airSpeed) { double v = Math.Max(airSpeed, 0); return (1.6 + 1.1 * Math.Sqrt(v)) * (1.0 - 0.45 * MathUtil.Clamp01(Spec.FinDirt)); }

        /// <summary>Oil film index: 1 = healthy at 1:33 with standard oil; below ~0.6 risky.</summary>
        public double OilIndex { get { return MathUtil.Clamp(Spec.OilFraction / 0.03 * Spec.OilQuality, 0, 1.6); } }

        public double SeizureThresholdC { get { return 350.0 + 70.0 * (OilIndex - 1.0) + 220.0 * (Spec.PistonClearanceMm - 0.035); } }

        public void UpdateThermal(double dt, double airSpeed)
        {
            double q = HeatInputW(Throttle, Rpm);
            double c = CoolingW_per_K(airSpeed) * (PistonTempC - AirTempC);
            PistonTempC += (q - c) / Spec.HeatCapacity * dt;
            double over = PistonTempC - SeizureThresholdC;
            if (over > 0 && Running) Damage += over / 70.0 * 0.02 * dt * (OilIndex < 1.0 ? (2.0 - OilIndex) : 1.0);
            else if (Damage > 0 && Damage < 1.0) Damage = Math.Max(0, Damage - 0.0004 * dt);   // light tightness eases when cooled
            LastKnock = Math.Max(0, Spec.IgnitionAdvanceDeg - Spec.OptimalAdvanceDeg - 5.0) * 0.1 + Math.Max(0, LastLambda - 1.1) * 2.0;
            // plug fouling from rich / over-oiled running at light load
            if (Running && LastLambda < 0.65 && Throttle < 0.4) FoulLevel = Math.Min(1, FoulLevel + 0.01 * dt);
            else FoulLevel = Math.Max(0, FoulLevel - 0.02 * dt * (Throttle > 0.7 ? 1.0 : 0.1));
            Carb.DrainFlood(dt, Running ? 0.15 : 0.0);
        }

        // ---------- starting -----------------------------------------------------------------------
        /// <summary>One kick-start attempt. kickEnergy 0..1 (leg speed). Deterministic via the supplied random value u in [0,1).</summary>
        public bool TryKickStart(double kickEnergy, double u)
        {
            if (Running || Seized) return false;
            double cold = PistonTempC < 45 ? 1.0 : 0.0;
            double fuel = Carb.Primed ? 1.0 : 0.15;
            if (cold > 0 && Carb.Choke < 0.5) fuel *= 0.35;
            if (cold <= 0 && Carb.Choke > 0.5) fuel *= 0.6;
            double flood = 1.0 - 0.95 * Carb.FloodLevel;
            double comp = MathUtil.Clamp((Spec.CompressionBarCranking - 6.0) / 4.0, 0.1, 1.0);
            double spark = 1.0 - 0.8 * Math.Min(FoulLevel, 1.0);
            double p = 0.92 * MathUtil.Clamp01((kickEnergy - 0.25) / 0.6) * fuel * flood * comp * spark;
            if (u < p) { Running = true; Omega = MathUtil.RpmToRad(Spec.IdleRpm * 1.6); Carb.TicklerHeld = 0; return true; }
            Carb.FloodLevel = Math.Min(1, Carb.FloodLevel + (Carb.Primed ? 0.06 : 0.0));
            return false;
        }

        public void Stall() { Running = false; }
        public void StartInstantly(double rpm) { Running = true; Omega = MathUtil.RpmToRad(rpm); }
        public double PowerW(double rpm, double thr = 1.0) { return Math.Max(0, Math.Pow(thr, 0.85) * FullThrottleTorque(rpm, thr)) * MathUtil.RpmToRad(rpm); }
    }
}
