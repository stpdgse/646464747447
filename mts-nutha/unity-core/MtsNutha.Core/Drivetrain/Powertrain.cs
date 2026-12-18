using System;
using MtsNutha.Core.Engine;
namespace MtsNutha.Core.Drivetrain
{
    public sealed class DrivetrainSpec
    {
        public double Primary = 3.47;
        public double[] GearRatios = { 3.385, 2.5, 1.895, 1.545 };   // gear 1..N (loose/fixed gear pairs)
        public double FrontSprocket = 15, RearSprocket = 34;
        public double Efficiency = 0.90;
        public double ClutchCapacityFactor = 2.2;     // clutch torque capacity as a multiple of peak engine torque
        public double BiteStart = 0.18, BiteEnd = 0.68;   // lever travel where the clutch starts to slip / is fully released
        public double FinalRatio { get { return RearSprocket / FrontSprocket; } }
        public int MaxGear { get { return GearRatios.Length; } }
        public double TotalRatio(int gear) { return gear <= 0 ? 0.0 : Primary * GearRatios[gear - 1] * FinalRatio; }
        /// <summary>Road speed in m/s for a given gear, engine rpm and wheel radius with the clutch locked.</summary>
        public double RoadSpeed(int gear, double rpm, double wheelRadius) { double r = TotalRatio(gear); return r <= 0 ? 0 : MathUtil.RpmToRad(rpm) / r * wheelRadius; }
    }

    /// <summary>Engine + clutch + gearbox + chain. Integrates engine and rear wheel speed together (locked / slipping clutch).</summary>
    public sealed class Powertrain
    {
        public readonly TwoStrokeEngine Engine;
        public readonly DrivetrainSpec Spec;
        public int Gear;                 // 0 = neutral
        public double ClutchLever;       // 0 = released (engaged), 1 = pulled (disengaged)
        public bool Locked;              // clutch currently locked
        public double ClutchTorque;      // Nm transmitted last step
        public int GrindEvents;          // shifts attempted with the clutch not pulled
        public double ClutchSlipEnergyJ; // heat into the clutch
        public double WheelRear_I = 0.26;  // rear wheel + sprocket inertia kg m2

        public Powertrain(TwoStrokeEngine e, DrivetrainSpec s) { Engine = e; Spec = s; }

        public double Engagement { get { return 1.0 - MathUtil.SmoothStep(Spec.BiteStart, Spec.BiteEnd, ClutchLever); } }
        public double ClutchCapacity { get { return Spec.ClutchCapacityFactor * Engine.PeakTorqueNm() * Engagement; } }

        public bool Shift(int dir)
        {
            int g = Math.Max(0, Math.Min(Spec.MaxGear, Gear + dir));
            if (g == Gear) return false;
            if (ClutchLever < 0.6 && Engine.Running) GrindEvents++;
            Gear = g; Locked = false; return true;
        }

        /// <summary>Advance by dt. wheelOmega is rear wheel angular speed (rad/s), extWheelTorque everything acting on the wheel except the clutch chain (tyre force reaction and brake). Returns new wheel omega.</summary>
        public double Step(double dt, double throttle, double wheelOmega, double extWheelTorque)
        {
            var e = Engine; double ratio = Spec.TotalRatio(Gear), eta = Spec.Efficiency, Ie = e.Spec.Inertia, Iw = WheelRear_I;
            double Te = e.Running ? e.NetTorque(throttle) : 0.0;
            // idle / stall bookkeeping
            if (e.Running && e.Omega < MathUtil.RpmToRad(e.StallRpm)) { e.Stall(); Te = 0; }
            if (e.Seized) { e.Omega = 0; }
            if (ratio <= 0)   // neutral: engine free, wheel on its own
            {
                ClutchTorque = 0; Locked = false;
                if (!e.Seized) { double drag = e.Running ? 0 : -Math.Sign(e.Omega) * 0.15; e.Omega = Math.Max(0, e.Omega + (Te + drag) / Ie * dt); }
                if (!e.Running) e.Omega = Math.Max(0, e.Omega - 40 * dt);
                return wheelOmega + extWheelTorque / Iw * dt;
            }
            double cap = ClutchCapacity;
            double slip = e.Omega - ratio * wheelOmega;
            if (e.Seized)   // engine locked solid: the chain drags the wheel unless the clutch is pulled
            {
                double tcl = -Math.Sign(ratio * wheelOmega) * cap; if (Math.Abs(ratio * wheelOmega) < 0.5) tcl = 0;
                ClutchTorque = tcl; Locked = false;
                double w = wheelOmega + (ratio * eta * tcl + extWheelTorque) / Iw * dt;
                if (Math.Sign(w) != Math.Sign(wheelOmega) && Math.Abs(w * ratio) < 1.0) w = 0; return w;
            }
            // try locked solution
            bool tryLock = Locked || Math.Abs(slip) < 2.0;
            if (tryLock && cap > 0)
            {
                // I_e*ratio*a + I_w*a/(ratio*eta)... solve for wheel accel a with engine slaved to the wheel
                double denom = Ie * ratio + Iw / (ratio * eta);
                double a = (Te + extWheelTorque / (ratio * eta)) / denom;
                double tcl = Te - Ie * ratio * a;           // clutch torque on the engine side needed to keep it locked
                if (Math.Abs(tcl) <= cap)
                {
                    Locked = true; ClutchTorque = tcl;
                    double w = wheelOmega + a * dt; e.Omega = Math.Max(0, ratio * w);
                    if (e.Running && e.Omega < MathUtil.RpmToRad(e.StallRpm)) e.Stall();
                    return w;
                }
            }
            // slipping
            Locked = false;
            double sgn = slip >= 0 ? 1 : -1; double tclS = sgn * cap;
            if (Math.Abs(slip) < 2.0) tclS = slip / 2.0 * cap;    // smooth through zero slip
            ClutchTorque = tclS; ClutchSlipEnergyJ += Math.Abs(tclS * slip) * dt;
            double eOmega = e.Omega + (Te - tclS) / Ie * dt;
            double wNew = wheelOmega + (ratio * eta * tclS + extWheelTorque) / Iw * dt;
            if (eOmega < 0) eOmega = 0;
            e.Omega = eOmega;
            if (e.Running && e.Omega < MathUtil.RpmToRad(e.StallRpm)) e.Stall();
            return wNew;
        }
    }
}
