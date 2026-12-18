using System;
using MtsNutha.Core.Dynamics;
using MtsNutha.Core.Track;
using MtsNutha.Core.Tyres;
namespace MtsNutha.Core.Sim
{
    /// <summary>Rider modifiers from alcohol and fatigue: reaction delay, steering noise, willingness to push.</summary>
    public sealed class RiderState
    {
        public double Bac;            // blood alcohol in per mille (0.5 = 0.05 %)
        public double Fatigue;        // 0..1
        public double ReactionMultiplier { get { return RiderModel.ReactionMultiplier(Bac, Fatigue); } }
        public double SteeringNoise { get { return RiderModel.SteeringNoise(Bac, Fatigue); } }
        public double Confidence { get { return RiderModel.Confidence(Bac, Fatigue); } }
    }

    public static class RiderModel
    {
        /// <summary>1.0 sober; no effect below 0.2 per mille (study: insignificant at 0.02 %); ~1.15 at 0.5; ~1.3 at 0.8 (estimates, see research 5)</summary>
        public static double ReactionMultiplier(double bacPromille, double fatigue)
        {
            double a = bacPromille <= 0.2 ? 1.0 : bacPromille <= 0.5 ? 1.0 + 0.15 * (bacPromille - 0.2) / 0.3 : bacPromille <= 0.8 ? 1.15 + 0.15 * (bacPromille - 0.5) / 0.3 : 1.3 + 0.2 * (bacPromille - 0.8);
            return a * (1.0 + 0.25 * MathUtil.Clamp01(fatigue));
        }
        public static double SteeringNoise(double bac, double fatigue) { return 0.004 * Math.Max(0, bac - 0.2) / 0.3 + 0.006 * MathUtil.Clamp01(fatigue); }
        /// <summary>risk taking: a drunk rider rides faster than he can</summary>
        public static double Confidence(double bac, double fatigue) { return 1.0 + 0.06 * Math.Max(0, bac - 0.2) / 0.3 - 0.04 * MathUtil.Clamp01(fatigue); }
        /// <summary>metabolism about 0.15 per mille per hour</summary>
        public static double Metabolise(double bac, double hours) { return Math.Max(0, bac - 0.15 * hours); }
    }

    /// <summary>Test rider: pure pursuit + steer-into-the-fall lean control + speed control from the friction limit + shift logic.</summary>
    public sealed class Autopilot
    {
        public double Ks = 0.90, Kd = 0.30, Ld0 = 6.0, LdK = 1.3, PhiTau = 0.35;
        public double GripUse = 0.50;
        public double LineT = 0.30;            // normalised lateral line (-1 inner .. +1 outer)
        public double Aggression = 0.92;       // fraction of the friction-limited corner speed it dares
        public double TopSpeedCap = 99;        // m/s
        public RiderState Rider = new RiderState();
        public Rng Noise = new Rng(7);
        public bool FootOutInTurns = false;   // the foot holds the lean up instead of turning the bike; only for slides
        // shift state machine
        int _shiftPhase; double _shiftTimer; int _shiftDir;
        double _delayBuf0, _phiDes, _thrI = 0.4;
        public double LastTargetSpeed, LastLeanDes, LastKappa;

        public RiderInput Control(SingleTrackBike bike, double dt)
        {
            var sp = bike.Spec; var tr = bike.Track; var f = bike.Frame;
            double U = Math.Max(bike.U, 0.5);
            // --- target point on the line ahead
            double ld = Ld0 + LdK * U;
            double s2 = f.S + ld; double tx, ty, th; OvalTrack.PointAt(s2, out tx, out ty, out th);
            double hw = OvalTrack.HalfWidthAt(s2); double nx = Math.Sin(th), ny = -Math.Cos(th);   // outward normal for CCW travel
            tx += nx * LineT * hw; ty += ny * LineT * hw;
            double dx = tx - bike.X, dy = ty - bike.Y;
            double yl = -Math.Sin(bike.Yaw) * dx + Math.Cos(bike.Yaw) * dy;
            double kappa = 2 * yl / (ld * ld); LastKappa = kappa;
            double g = MathUtil.G;
            // --- speed target: friction limit through the upcoming corner
            double vt = TopSpeedCap;
            for (double look = 0; look <= 56; look += 8)
            {
                double s3 = f.S + look; double px, py, pth; OvalTrack.PointAt(s3, out px, out py, out pth);
                double hw3 = OvalTrack.HalfWidthAt(s3); double nn = OvalTrack.TurnWeight(s3);
                double rline = (OvalTrack.R + LineT * hw3) * nn + 1e9 * (1 - nn);
                var sample = tr.SurfaceAt(new TrackFrame { S = s3, T = LineT, D = LineT * hw3, HalfWidth = hw3, TurnWeight = nn });
                double vmax = Math.Sqrt(sample.Mu * sp.TyreR.GripScale * GripUse * g * Math.Min(rline, 1e6)) * Aggression * Rider.Confidence;
                // brake early enough: v^2 = vmax^2 + 2 a d
                double allow = Math.Sqrt(vmax * vmax + 2 * 2.2 * look);
                vt = Math.Min(vt, allow);
            }
            LastTargetSpeed = vt;
            // --- lean target and steering (steer into the fall)
            double phiRaw = MathUtil.Clamp(Math.Atan2(U * U * kappa, g), -0.45, 0.45); _phiDes += (phiRaw - _phiDes) * Math.Min(1.0, dt / PhiTau); double phiDes = _phiDes; LastLeanDes = phiDes;
            double ks = Ks, kd = Kd;
            double delay = RiderModel.ReactionMultiplier(Rider.Bac, Rider.Fatigue);
            double err = MathUtil.Clamp(bike.Lean - phiDes, -0.25, 0.25);
            double steer = ks * err + kd * bike.LeanRate;
            steer += -0.0 + Noise.Gauss() * Rider.SteeringNoise;
            // reaction delay as a first-order lag with time constant 0.06 s * multiplier
            double tau = 0.03 * delay; _delayBuf0 += (steer - _delayBuf0) * Math.Min(1, dt / tau);
            steer = _delayBuf0;
            var inp = new RiderInput { SteerCmd = steer, FootOut = 0 };
            if (FootOutInTurns && bike.Lean > 0.42) inp.FootOut = 1;
            // --- throttle / brake
            double dv = vt - bike.U;
            double mu = Math.Max(0.3, bike.SurfR.Mu * sp.TyreR.GripScale);
            double use = Math.Tan(Math.Abs(LastLeanDes)) / (0.9 * mu);   // demand from the smoothed lean target, not the noisy instantaneous ay
            double circle = MathUtil.Clamp(Math.Sqrt(Math.Max(0.0, 1.0 - use * use)), 0.15, 1.0);   // friction circle: lateral grip first, throttle with what is left
            _thrI = MathUtil.Clamp(_thrI + dv * 0.12 * dt, 0.0, 1.0);
            if (dv > -0.3) { inp.Throttle = MathUtil.Clamp01(_thrI + 0.5 * dv) * circle; if (dv > 3.0) inp.Throttle = circle; }
            else { inp.Throttle = 0; _thrI = Math.Max(0.0, _thrI - 0.5 * dt); double br = MathUtil.Clamp01(-dv * 0.45); inp.BrakeRear = br * 0.7; inp.BrakeFront = br * 0.7; }
            // --- shifting
            var pt = bike.Power; var eng = bike.Engine; double rpm = bike.Rpm; double np = sp.Engine.PeakPowerRpm + sp.Engine.PortRpmShift;
            if (_shiftPhase == 0)
            {
                if (bike.U > 1.0 && pt.Gear < sp.Drive.MaxGear && rpm > np * 1.08 && pt.Gear > 0) { _shiftPhase = 1; _shiftTimer = 0; _shiftDir = +1; }
                else if (bike.U > 1.0 && pt.Gear > 1 && rpm < np * 0.45 && Math.Abs(bike.Lean) < 0.10) { _shiftPhase = 1; _shiftTimer = 0; _shiftDir = -1; }
                else if (pt.Gear == 0) { pt.Shift(+1); }
                else inp.Clutch = bike.U < 1.5 && rpm < sp.Engine.IdleRpm * 2.0 ? 0.45 : 0.0;
            }
            if (_shiftPhase > 0)
            {
                _shiftTimer += dt;
                inp.Clutch = 1.0; inp.Throttle *= 0.2;
                if (_shiftPhase == 1 && _shiftTimer > 0.10) { pt.Shift(_shiftDir); _shiftPhase = 2; _shiftTimer = 0; }
                else if (_shiftPhase == 2) { inp.Clutch = Math.Max(0, 1.0 - _shiftTimer / 0.40); if (_shiftTimer > 0.40) _shiftPhase = 0; }
            }
            return inp;
        }
    }
}
