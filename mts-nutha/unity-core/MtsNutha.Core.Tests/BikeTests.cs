using System;
using System.Collections.Generic;
using NUnit.Framework;
using MtsNutha.Core;
using MtsNutha.Core.Data;
using MtsNutha.Core.Dynamics;
using MtsNutha.Core.Engine;
using MtsNutha.Core.Sim;
using MtsNutha.Core.Track;

namespace MtsNutha.Core.Tests
{
    public class BikeTests
    {
        static LapResult Run(BikeSpec spec, int laps = 3, Action<Autopilot> tweak = null, OvalTrack track = null, double maxS = 400)
        {
            track = track ?? new OvalTrack(); var bike = Simulation.NewOnTrack(spec, track, 8.0, 1); var p = new Autopilot(); tweak?.Invoke(p);
            return Simulation.RunLaps(bike, p, laps, maxS);
        }
        static void AssertFinite(SingleTrackBike b) { foreach (double v in new[] { b.X, b.Y, b.U, b.V, b.Lean, b.YawRate, b.OmegaR, b.OmegaF, b.Engine.Omega, b.Engine.PistonTempC }) Assert.IsFalse(double.IsNaN(v) || double.IsInfinity(v)); }

        [TestCase("s51")] [TestCase("sr2")] [TestCase("sr2race")] [TestCase("rt")]
        public void BikeLapsTheOval_WithoutCrashingOrSeizing(string which)
        {
            var spec = which == "s51" ? BikePresets.S51Stock() : which == "sr2" ? BikePresets.Sr2Stock() : which == "rt" ? BikePresets.Rt125Stock() : BikePresets.Sr2Race();
            var r = Run(spec, 4);
            Assert.AreEqual(4, r.LapTimes.Count, which); Assert.IsFalse(r.Crashed); Assert.IsFalse(r.Seized);
            foreach (double t in r.LapTimes) Assert.That(t, Is.InRange(22.0, 48.0), which + " lap time (real event: 35-50 km/h on ~312 m)");
            Assert.Less(MathUtil.Deg(r.MaxLean), 40.0);
        }
        [Test] public void LapTimes_AreConsistentFromLapToLap()
        {
            var r = Run(BikePresets.S51Stock(), 5); double min = 1e9, max = 0; for (int i = 1; i < r.LapTimes.Count; i++) { min = Math.Min(min, r.LapTimes[i]); max = Math.Max(max, r.LapTimes[i]); }
            Assert.Less(max - min, 1.5);
        }
        [Test] public void Ordering_TunedSr2BeatsStockSr2_AndS51BeatsStockSr2()
        {
            double sr2 = Run(BikePresets.Sr2Stock(), 3).Best, race = Run(BikePresets.Sr2Race(), 3).Best, s51 = Run(BikePresets.S51Stock(), 3).Best;
            Assert.Less(race, sr2 * 0.96); Assert.Less(s51, sr2 * 0.96);
        }
        [Test] public void Tuning_PortsAndPipe_ChangeLapTimePlausibly()
        {
            double stock = Run(BikePresets.S51Stock(), 3).Best;
            var t = BikePresets.S51Stock(); t.Engine.ExhaustDur = 165; t.Engine.TransferDur = 124; t.Engine.PipeLengthMm = ExhaustTuning.TunedLengthMm(165, 7000); t.Engine.PipeGain = 0.1; t.Engine.RedlineRpm = 9500;
            t.Engine.OilQuality = 1.3; t.Carb.MainJet = 78;
            double tuned = Run(t, 3).Best;
            Assert.That(tuned / stock, Is.InRange(0.85, 0.998), "tuning should help, but not magically (" + tuned + " vs " + stock + ")");
        }
        [Test] public void MoreWeight_SlowsAcceleration_AndTheLap()
        {
            Func<double, double> speedAfter3s = rm => { var sp = BikePresets.S51Stock(); sp.RiderMass = rm; var b = new SingleTrackBike(sp, new OvalTrack()); b.Place(-30, -26.5, 0, 3.0, 2); for (int i = 0; i < 300; i++) b.Step(0.01, new RiderInput { Throttle = 1 }); return b.U; };
            Assert.Greater(speedAfter3s(75), speedAfter3s(110) + 0.3);
            var heavy = BikePresets.S51Stock(); heavy.RiderMass = 110; Assert.GreaterOrEqual(Run(heavy, 3).Best, Run(BikePresets.S51Stock(), 3).Best - 0.05);
        }
        [Test] public void FinalDrive_TradesTopSpeedForAcceleration()
        {
            var tall = BikePresets.Sr2Stock(); tall.Drive.RearSprocket = 30; var low = BikePresets.Sr2Stock(); low.Drive.RearSprocket = 40;
            Assert.Greater(tall.Drive.RoadSpeed(2, 6000, 0.3), low.Drive.RoadSpeed(2, 6000, 0.3));
            Assert.Greater(low.Drive.TotalRatio(1), tall.Drive.TotalRatio(1));
        }
        [Test] public void Heat_StockSetupNeverSeizes_AndStaysWellBelowThreshold()
        {
            var r = Run(BikePresets.S51Stock(), 8, null, null, 600); Assert.IsFalse(r.Seized); Assert.Less(r.MaxPistonTempC, 250);
            var b = new SingleTrackBike(BikePresets.S51Stock(), new OvalTrack()); Assert.Greater(b.Engine.SeizureThresholdC, 330);
        }
        [Test] public void Heat_LeanJettingWithDirtyFins_SeizesTheEngine_WhileCorrectJettingDoesNot()
        {
            var lean = BikePresets.S51Stock(); lean.Carb.MainJet = 60; lean.Engine.FinDirt = 0.8;
            var track = new OvalTrack(); var bike = Simulation.NewOnTrack(lean, track, 8.0, 1); var p = new Autopilot(); var res = Simulation.RunLaps(bike, p, 20, 700);
            Assert.IsTrue(res.Seized || bike.Engine.Damage > 0.3, "lean mixture + dirty fins must damage the piston (damage " + bike.Engine.Damage + ", maxT " + res.MaxPistonTempC + ")");
            Assert.Greater(res.MaxPistonTempC, 330);
            var dirtyButRight = BikePresets.S51Stock(); dirtyButRight.Engine.FinDirt = 0.8; dirtyButRight.Engine.OilFraction = 0.02;
            var ok = Run(dirtyButRight, 20, null, null, 700); Assert.IsFalse(ok.Seized); Assert.IsFalse(ok.Crashed);
        }
        [Test] public void Heat_LeanJetting_RunsHotterThanCorrectJetting_AndSlowsTheBike()
        {
            var lean = BikePresets.S51Stock(); lean.Carb.MainJet = 62; var a = Run(BikePresets.S51Stock(), 6); var b = Run(lean, 6);
            Assert.Greater(b.MaxPistonTempC, a.MaxPistonTempC + 60); Assert.GreaterOrEqual(b.Best, a.Best - 0.05);
        }
        [Test] public void Heat_SeizureProgressesMonotonically_AndLockedEngineLocksTheWheelUnlessClutchPulled()
        {
            var lean = BikePresets.S51Stock(); lean.Carb.MainJet = 60; lean.Carb.NeedleJet = 195;
            var e = new TwoStrokeEngine(lean.Engine, lean.Carb); e.StartInstantly(5500); double prev = 0; SeizureStage st = SeizureStage.Healthy;
            for (int i = 0; i < 60000; i++) { e.NetTorque(1.0); e.UpdateThermal(0.01, 8.0); Assert.GreaterOrEqual(e.Damage, prev - 1e-9); prev = e.Damage; if (e.Stage > st) st = e.Stage; }
            Assert.AreEqual(SeizureStage.Seized, e.Stage, "full throttle lean for 10 minutes");
            Assert.AreEqual(0.0, e.FullThrottleTorque(5500), 1e-9);
        }
        [Test] public void Heat_LowOilAndTightPiston_LowerTheThreshold()
        {
            var a = BikePresets.S51Stock(); var b = BikePresets.S51Stock(); b.Engine.OilFraction = 0.01; var c = BikePresets.S51Stock(); c.Engine.PistonClearanceMm = 0.025;
            var ea = new TwoStrokeEngine(a.Engine, a.Carb); var eb = new TwoStrokeEngine(b.Engine, b.Carb); var ec = new TwoStrokeEngine(c.Engine, c.Carb);
            Assert.Less(eb.SeizureThresholdC, ea.SeizureThresholdC); Assert.Less(ec.SeizureThresholdC, ea.SeizureThresholdC);
        }
        [Test] public void Heat_IdlingInThePaddockWithDirtyFins_StaysCoolEnough_ButCoolsFasterWhenRiding()
        {
            var s = BikePresets.S51Stock(); s.Engine.FinDirt = 0.8; var e = new TwoStrokeEngine(s.Engine, s.Carb); e.StartInstantly(1500);
            for (int i = 0; i < 60000; i++) { e.NetTorque(0.0); e.UpdateThermal(0.01, 0.0); }
            double idleT = e.PistonTempC; Assert.Less(idleT, 140);
            for (int i = 0; i < 20000; i++) { e.NetTorque(0.0); e.UpdateThermal(0.01, 12.0); } Assert.Less(e.PistonTempC, idleT);
        }
        [Test] public void Determinism_SameInputsSameResult_DifferentNoiseDiffers()
        {
            Func<ulong, double[]> go = seed => { var track = new OvalTrack(); var bike = Simulation.NewOnTrack(BikePresets.S51Stock(), track, 8, 1); var p = new Autopilot { Noise = new Rng(seed) }; p.Rider.Bac = 0.6; var r = Simulation.RunLaps(bike, p, 2, 200); return new[] { bike.X, bike.Y, bike.U, bike.Lean, r.Total, bike.Engine.PistonTempC }; };
            var a = go(5); var b = go(5); var c = go(6);
            for (int i = 0; i < a.Length; i++) Assert.AreEqual(a[i], b[i], 0.0, "bitwise identical for the same seed, field " + i);
            Assert.AreNotEqual(a[0], c[0], "a different noise seed gives a different ride");
        }
        [Test] public void NothingGoesNaN_OverLongRunsOfEveryBike()
        {
            foreach (var spec in new[] { BikePresets.S51Stock(), BikePresets.Sr2Stock(), BikePresets.Sr2Race(), BikePresets.Rt125Stock() })
            { var track = new OvalTrack(); var bike = Simulation.NewOnTrack(spec, track, 8, 1); var p = new Autopilot(); Simulation.RunLaps(bike, p, 6, 300); AssertFinite(bike); }
        }
        [Test] public void TrackWear_IsBuiltUpByRiding_AndMakesTheLineGripMoreOrRoll()
        {
            var track = new OvalTrack(); var f = new TrackFrame { S = 60, T = 0.3, TurnWeight = 0, HalfWidth = 4.5, D = 1.35 }; double l0 = track.SurfaceAt(f).Loose;
            Run(BikePresets.S51Stock(), 5, null, track); Assert.Less(track.SurfaceAt(f).Loose, l0);
        }
        [Test] public void OverspeedIntoTheTurn_RunsWideOrCrashes_WhileSensibleSpeedDoesNot()
        {
            var sane = Run(BikePresets.S51Stock(), 2); Assert.IsFalse(sane.Crashed);
            var track = new OvalTrack(); var bike = Simulation.NewOnTrack(BikePresets.S51Stock(), track, 8, 3); var p = new Autopilot { Aggression = 2.5, TopSpeedCap = 99 };
            var r = Simulation.RunLaps(bike, p, 3, 200); Assert.IsTrue(r.Crashed || r.LapTimes.Count < 3 || r.Best < sane.Best * 0.97, "pushing 2.5x the grip limit must not be free");
        }
        [Test] public void SteeringStraightIntoTheWall_Crashes()
        {
            var track = new OvalTrack(); var bike = Simulation.NewOnTrack(BikePresets.S51Stock(), track, 10, 2); var p = new Autopilot();
            for (int i = 0; i < 2000 && !bike.Crashed; i++) { var inp = p.Control(bike, 0.01); inp.SteerCmd = -0.02; inp.Throttle = 1; bike.Step(0.01, inp); }
            Assert.IsTrue(bike.Crashed);
        }
        [Test] public void FootOut_SupportsALeanedBike()
        {
            Func<int, double> run = foot =>
            {
                var track = new OvalTrack(); var bike = Simulation.NewOnTrack(BikePresets.S51Stock(), track, 10, 2); bike.Lean = 0.55; bike.LeanRate = 0;
                for (int i = 0; i < 40; i++) bike.Step(0.01, new RiderInput { Throttle = 0.3, FootOut = foot, SteerCmd = 0.0 });
                return bike.Lean;
            };
            Assert.Less(run(1), run(0));
        }
    }
}
