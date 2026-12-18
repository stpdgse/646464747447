using System;
using MtsNutha.Core.Engine;
using MtsNutha.Core.Drivetrain;
using MtsNutha.Core.Tyres;
using MtsNutha.Core.Track;
namespace MtsNutha.Core.Dynamics
{
    /// <summary>Planar single-track model (bicycle model) with roll, slip-angle tyres on a loose surface, drivetrain and thermal state.
    /// Coordinates: +X east/long axis, +Y left of travel when heading +X, yaw CCW, lean + = leaning left.</summary>
    public sealed class SingleTrackBike
    {
        public readonly BikeSpec Spec;
        public readonly TwoStrokeEngine Engine;
        public readonly Powertrain Power;
        public readonly OvalTrack Track;
        // state
        public double X, Y, Yaw, U, V, YawRate, Lean, LeanRate, Steer, OmegaF, OmegaR;
        public double Distance, Time;
        public bool Crashed, HitWall;
        public double AxCurrent, AyCurrent;
        public SurfaceSample SurfF, SurfR; public TrackFrame Frame;
        public double LastFzF, LastFzR, LastSlipAngleF, LastSlipAngleR, LastSlipRatioR;
        double _wearClock, _aDynF, _aDynR;
        public double RelaxationLength = 0.05;   // tyre lateral force lag (m of rolling); larger values destabilise the autopilot, kept small

        public SingleTrackBike(BikeSpec spec, OvalTrack track)
        {
            Spec = spec; Track = track;
            Engine = new TwoStrokeEngine(spec.Engine, spec.Carb);
            Power = new Powertrain(Engine, spec.Drive);
            Power.WheelRear_I = 0.26;
        }

        public double SpeedKmh { get { return U * 3.6; } }
        public double Rpm { get { return Engine.Rpm; } }
        double CgToFront { get { return Spec.CgBehindFront; } }
        double CgToRear { get { return Spec.Wheelbase - Spec.CgBehindFront; } }

        public void Place(double x, double y, double heading, double speed, int gear)
        {
            X = x; Y = y; Yaw = heading; U = speed; V = 0; YawRate = 0; Lean = 0; LeanRate = 0; Steer = 0;
            OmegaF = speed / Spec.TyreF.Radius; OmegaR = speed / Spec.TyreR.Radius; Crashed = false; HitWall = false;
            Power.Gear = gear; Power.ClutchLever = 0; Power.Locked = false;
            if (!Engine.Running) Engine.StartInstantly(Spec.Engine.IdleRpm);
            double ratio = Spec.Drive.TotalRatio(gear); if (ratio > 0) Engine.Omega = Math.Max(Engine.Omega, ratio * OmegaR);
            Frame = Track.Project(X, Y);
        }

        public void Step(double dt, RiderInput inp)
        {
            int n = Math.Max(1, (int)Math.Ceiling(dt / 0.001));
            double h = dt / n;
            for (int i = 0; i < n; i++) Sub(h, inp);
            Time += dt;
        }

        void Sub(double dt, RiderInput inp)
        {
            var sp = Spec; double m = sp.Mass, g = MathUtil.G, L = sp.Wheelbase, a = CgToFront, b = CgToRear, hcg = sp.CgHeight;
            double cy = Math.Cos(Yaw), sy = Math.Sin(Yaw);
            Frame = Track.Project(X, Y);
            var fpos = Track.Project(X + a * cy, Y + a * sy); var rpos = Track.Project(X - b * cy, Y - b * sy);
            SurfF = Track.SurfaceAt(fpos); SurfR = Track.SurfaceAt(rpos);

            if (Crashed)
            {   // sliding to a stop; no control
                double dec = 0.55 * g; double sp0 = Math.Sqrt(U * U + V * V);
                if (sp0 > 0.05) { double k = Math.Max(0, 1 - dec * dt / sp0); U *= k; V *= k; } else { U = 0; V = 0; }
                YawRate *= 1 - Math.Min(1, 3 * dt); LeanRate = 0; Lean = Math.Sign(Lean == 0 ? 1 : Lean) * 1.35;
                X += (U * cy - V * sy) * dt; Y += (U * sy + V * cy) * dt; Yaw += YawRate * dt; Engine.Throttle = 0;
                Power.Step(dt, 0, 0, 0); OmegaF = 0; OmegaR = 0; return;
            }
            // load transfer
            double fzf0 = m * g * b / L, fzr0 = m * g * a / L, tr = m * AxCurrent * hcg / L;
            double cosL = Math.Max(0.5, Math.Cos(Lean));
            double fzf = Math.Max(0.06 * m * g, fzf0 - tr) / cosL, fzr = Math.Max(0.06 * m * g, fzr0 + tr) / cosL;
            LastFzF = fzf; LastFzR = fzr;
            // steering (hand/arm lag) and geometry
            Steer += (MathUtil.Clamp(inp.SteerCmd, -0.6, 0.6) - Steer) * Math.Min(1.0, dt / 0.04);
            double dg = Math.Atan(Math.Tan(Steer) * Math.Cos(MathUtil.Rad(sp.RakeDeg))), cd = Math.Cos(dg), sd = Math.Sin(dg);
            double uc = Math.Max(Math.Abs(U), 1.0), us = Math.Max(Math.Abs(U), 2.5);
            double alphaF = Math.Atan2(V + a * YawRate, uc) - dg, alphaR = Math.Atan2(V - b * YawRate, uc);
            double rate = Math.Max(Math.Abs(U), 1.5) / Math.Max(0.05, RelaxationLength);
            _aDynF += (alphaF - _aDynF) * Math.Min(1.0, rate * dt); _aDynR += (alphaR - _aDynR) * Math.Min(1.0, rate * dt);
            alphaF = _aDynF; alphaR = _aDynR;
            LastSlipAngleF = alphaF; LastSlipAngleR = alphaR;
            double kf = (OmegaF * sp.TyreF.Radius - U) / us, kr = (OmegaR * sp.TyreR.Radius - U) / us;
            LastSlipRatioR = kr;
            double fxf, fyf, fxr, fyr;
            TyreModel.Forces(sp.TyreF, SurfF, fzf, kf, alphaF - sp.TyreF.CamberStiffness * Lean, out fxf, out fyf);
            TyreModel.Forces(sp.TyreR, SurfR, fzr, kr, alphaR - sp.TyreR.CamberStiffness * Lean, out fxr, out fyr);
            double fxfb = fxf * cd - fyf * sd, fyfb = fxf * sd + fyf * cd;
            // resistances
            double sgnU = Math.Tanh(U / 0.5);
            double frr = -sgnU * (SurfF.RollingResistance * TyreModel.PressureRolling(sp.TyreF, SurfF) * fzf + SurfR.RollingResistance * TyreModel.PressureRolling(sp.TyreR, SurfR) * fzr);
            double drag = -0.5 * MathUtil.Rho * sp.CdA * U * Math.Abs(U);
            // brakes (torque at the wheel, opposing rotation)
            double tbf = MathUtil.Clamp01(inp.BrakeFront) * sp.BrakeMaxFront * Math.Tanh(OmegaF / 2.0);
            double tbr = MathUtil.Clamp01(inp.BrakeRear) * sp.BrakeMaxRear * Math.Tanh(OmegaR / 2.0);
            // rider foot-out: supports the lean, costs speed
            double foot = 0, footX = 0;
            if (inp.FootOut != 0)
            {
                double side = inp.FootOut; double reach = MathUtil.SmoothStep(0.10, 0.45, side * Lean);
                double load = 0.32 * sp.RiderMass * g * reach;
                foot = -side * load * (0.45 + hcg * Math.Abs(Math.Sin(Lean)));       // roll torque opposing the lean
                footX = -Math.Tanh(U / 0.8) * 0.6 * load;
            }
            double fxTot = fxfb + fxr + frr + drag + footX, fyTot = fyfb + fyr;
            double iz = m * sp.YawRadius * sp.YawRadius, ir = m * (hcg * hcg + sp.RollGyrationK * sp.RollGyrationK);
            double dU = fxTot / m + V * YawRate, dV = fyTot / m - U * YawRate, dR = (a * fyfb - b * fyr) / iz;
            // roll: gravity falls the bike over, lateral ground force at the tyres holds it up
            double ss = 1.0 - MathUtil.SmoothStep(0.5, 2.5, Math.Abs(U));
            double ssLean = Math.Sin(Lean);
            double tRider = MathUtil.Clamp(inp.BodyLean, -1, 1) * sp.RiderLeanTorqueMax;
            double leanSteady = Math.Atan2(U * YawRate, g);
            double tAssist = -sp.LeanAssist * MathUtil.Clamp(1800 * (Lean - leanSteady) + 220 * LeanRate, -450, 450);
            double tStand = -ss * (3500 * Lean + 400 * LeanRate);
            double dLeanRate = (m * g * hcg * ssLean - fyTot * hcg * Math.Cos(Lean) + tRider + tAssist + foot + tStand - 25 * LeanRate) / ir;
            AxCurrent = 0.9 * AxCurrent + 0.1 * (fxTot / m); AyCurrent = fyTot / m;
            // wheels
            double tfWheel = -fxf * sp.TyreF.Radius - tbf - 0.02 * Math.Tanh(OmegaF);
            OmegaF += tfWheel / sp.WheelInertiaFront * dt; if (OmegaF < 0) OmegaF = 0;
            double trear = -fxr * sp.TyreR.Radius - tbr - 0.02 * Math.Tanh(OmegaR);
            Power.ClutchLever = MathUtil.Clamp01(inp.Clutch);
            OmegaR = Power.Step(dt, MathUtil.Clamp01(inp.Throttle), OmegaR, trear);
            if (OmegaR < 0) OmegaR = 0;
            // integrate
            U += dU * dt; V += dV * dt; YawRate += dR * dt; LeanRate += dLeanRate * dt; Lean += LeanRate * dt; Yaw += YawRate * dt;
            X += (U * cy - V * sy) * dt; Y += (U * sy + V * cy) * dt; Distance += Math.Abs(U) * dt;
            Engine.UpdateThermal(dt, Math.Abs(U) + 0.8);
            // consequences
            Frame = Track.Project(X, Y);
            if (Frame.D > Frame.HalfWidth + Track.WallOffset) { HitWall = true; Crashed = true; U *= 0.15; V *= 0.15; }
            else if (Math.Abs(Lean) > 1.05 && ss < 0.5) Crashed = true;
            _wearClock += dt; if (_wearClock > 0.05 && Frame.InsideTrack()) { _wearClock = 0; Track.Wear.Pass(Frame.S, Frame.T, 0.0006 * Math.Min(1.0, Math.Abs(U) / 10.0)); }
        }
    }

    public static class TrackFrameExt { public static bool InsideTrack(this TrackFrame f) { return Math.Abs(f.T) <= 1.0; } }
}
