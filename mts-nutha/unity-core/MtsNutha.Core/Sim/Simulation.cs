using System;
using System.Collections.Generic;
using MtsNutha.Core.Dynamics;
using MtsNutha.Core.Track;
namespace MtsNutha.Core.Sim
{
    public sealed class LapResult
    {
        public List<double> LapTimes = new List<double>();
        public bool Crashed, Seized; public double MaxPistonTempC, MaxLean, TopSpeedKmh, Duration;
        public SeizureStageSummary Stage;
        public double Total { get { double t = 0; foreach (var l in LapTimes) t += l; return t; } }
        public double Best { get { double b = double.MaxValue; foreach (var l in LapTimes) b = Math.Min(b, l); return b; } }
    }
    public enum SeizureStageSummary { Healthy, Tight, Pinging, Scoring, Seized }

    /// <summary>Fixed-step runner: one bike, one controller, N laps from a rolling start behind the line.</summary>
    public static class Simulation
    {
        public const double Dt = 1.0 / 100.0;
        public static LapResult RunLaps(SingleTrackBike bike, Autopilot pilot, int laps, double maxSeconds = 600)
        {
            var res = new LapResult(); double startS = OvalTrack.StartS; double lastS = bike.Frame.S, lapStart = bike.Time; int crossings = 0;
            while (bike.Time < maxSeconds && res.LapTimes.Count < laps)
            {
                var inp = pilot.Control(bike, Dt); bike.Step(Dt, inp);
                double s = bike.Frame.S; double dTot = OvalTrack.Total;
                // crossing the line going forward
                double a = ((lastS - startS) % dTot + dTot) % dTot, b = ((s - startS) % dTot + dTot) % dTot;
                if (a > dTot * 0.9 && b < dTot * 0.1) { crossings++; if (crossings > 1) { res.LapTimes.Add(bike.Time - lapStart); } lapStart = bike.Time; }
                lastS = s;
                res.MaxPistonTempC = Math.Max(res.MaxPistonTempC, bike.Engine.PistonTempC); res.MaxLean = Math.Max(res.MaxLean, Math.Abs(bike.Lean)); res.TopSpeedKmh = Math.Max(res.TopSpeedKmh, bike.SpeedKmh);
                if (bike.Crashed) { res.Crashed = true; break; }
                if (bike.Engine.Seized) { res.Seized = true; break; }
            }
            res.Duration = bike.Time; res.Stage = (SeizureStageSummary)(int)bike.Engine.Stage; return res;
        }

        public static SingleTrackBike NewOnTrack(BikeSpec spec, OvalTrack track, double speed = 8.0, int gear = 2, double sBehindLine = 20.0, double lineT = 0.30)
        {
            var bike = new SingleTrackBike(spec, track); double x, y, h; double s0 = OvalTrack.StartS - sBehindLine; OvalTrack.PointAt(s0, out x, out y, out h);
            double hw = OvalTrack.HalfWidthAt(s0); x += Math.Sin(h) * lineT * hw; y += -Math.Cos(h) * lineT * hw;
            bike.Place(x, y, h, speed, gear); return bike;
        }
    }
}
