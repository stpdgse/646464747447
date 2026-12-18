using System;
using NUnit.Framework;
using MtsNutha.Core;
using MtsNutha.Core.Data;
using MtsNutha.Core.Dynamics;
using MtsNutha.Core.Engine;
using MtsNutha.Core.Sim;
using MtsNutha.Core.Track;

namespace MtsNutha.Core.Tests
{
    public class DrivetrainTests
    {
        static SingleTrackBike Standing(BikeSpec s, int gear)
        {
            var bike = new SingleTrackBike(s, new OvalTrack()); OvalTrack.PointAt(OvalTrack.StartS - 5, out double x, out double y, out double h); bike.Place(x, y, h, 0.0, gear);
            bike.Engine.Omega = MathUtil.RpmToRad(s.Engine.IdleRpm * 2.6); return bike;
        }
        [Test] public void ClutchLocked_EngineFollowsTheWheel()
        {
            var b = Standing(BikePresets.S51Stock(), 2); b.Place(b.X, b.Y, b.Yaw, 7.0, 2);
            for (int i = 0; i < 200; i++) b.Step(0.01, new RiderInput { Throttle = 0.6 });
            Assert.IsTrue(b.Power.Locked); double ratio = b.Spec.Drive.TotalRatio(2); Assert.AreEqual(ratio * b.OmegaR, b.Engine.Omega, 1.0);
            Assert.AreEqual(b.U / b.Spec.TyreR.Radius, b.OmegaR, 2.5);
        }
        [Test] public void ClutchPulled_NoDriveReachesTheWheel_RollsAndSlows()
        {
            var b = Standing(BikePresets.S51Stock(), 2); b.Place(b.X, b.Y, b.Yaw, 9.0, 2); double u0 = b.U;
            for (int i = 0; i < 100; i++) b.Step(0.01, new RiderInput { Throttle = 1.0, Clutch = 1.0 });
            Assert.Less(b.U, u0); Assert.IsFalse(b.Power.Locked);
        }
        [Test] public void Neutral_EngineRevsFreely_BikeDoesNotAccelerate()
        {
            var b = Standing(BikePresets.S51Stock(), 0); double x0 = b.X;
            for (int i = 0; i < 300; i++) b.Step(0.01, new RiderInput { Throttle = 0.8 });
            Assert.Greater(b.Rpm, 3500); Assert.Less(Math.Abs(b.U), 0.2);
        }
        [Test] public void LaunchFromStandstill_SlippingTheClutch_Accelerates_WithoutStalling()
        {
            var b = Standing(BikePresets.S51Stock(), 1); double ratioClutch = 0;
            for (int i = 0; i < 800; i++) { double lever = Math.Max(0.15, 0.62 - i * 0.0006); b.Step(0.01, new RiderInput { Throttle = 0.6, Clutch = lever }); if (!b.Engine.Running) break; ratioClutch = lever; }
            Assert.IsTrue(b.Engine.Running, "stalled at lever " + ratioClutch); Assert.Greater(b.SpeedKmh, 12); Assert.Greater(b.Power.ClutchSlipEnergyJ, 100);
        }
        [Test] public void DumpingTheClutchAtIdle_InFirst_StallsTheEngine()
        {
            var b = Standing(BikePresets.S51Stock(), 1); b.Engine.Omega = MathUtil.RpmToRad(1500);
            for (int i = 0; i < 300; i++) b.Step(0.01, new RiderInput { Throttle = 0.0, Clutch = 0.0 });
            Assert.IsFalse(b.Engine.Running);
        }
        [Test] public void ShiftingWithoutTheClutch_GrindsTheGears()
        {
            var b = Standing(BikePresets.S51Stock(), 1); b.Power.ClutchLever = 0.0; b.Power.Shift(+1); Assert.AreEqual(1, b.Power.GrindEvents);
            b.Power.ClutchLever = 1.0; b.Power.Shift(+1); Assert.AreEqual(1, b.Power.GrindEvents); Assert.AreEqual(3, b.Power.Gear);
            for (int i = 0; i < 10; i++) b.Power.Shift(+1); Assert.AreEqual(4, b.Power.Gear); for (int i = 0; i < 10; i++) b.Power.Shift(-1); Assert.AreEqual(0, b.Power.Gear);
        }
        [Test] public void SeizedEngine_LocksTheRearWheel_UnlessTheClutchIsPulled()
        {
            Func<double, double> run = lever =>
            {
                var s = BikePresets.S51Stock(); var b = Standing(s, 3); b.Place(b.X, b.Y, b.Yaw, 9.0, 3); b.Engine.Damage = 1.5;
                for (int i = 0; i < 150; i++) b.Step(0.01, new RiderInput { Throttle = 0, Clutch = lever });
                return b.U;
            };
            Assert.Less(run(0.0), run(1.0) - 1.0);
        }
        [Test] public void EngineBraking_SlowsTheBikeWhenTheThrottleIsClosed()
        {
            var b = Standing(BikePresets.S51Stock(), 3); b.Place(b.X, b.Y, b.Yaw, 9.0, 3); double u0 = b.U;
            for (int i = 0; i < 200; i++) b.Step(0.01, new RiderInput { Throttle = 0.0 }); Assert.Less(b.U, u0 - 0.5);
        }
        [Test] public void TopSpeed_OnTheStraight_IsPlausible()
        {
            foreach (var (spec, lo, hi) in new[] { (BikePresets.S51Stock(), 36.0, 52.0), (BikePresets.Rt125Stock(), 38.0, 62.0), (BikePresets.Sr2Stock(), 28.0, 46.0) })
            {
                var b = Standing(spec, 1); b.Place(b.X, b.Y, b.Yaw, 6.0, 1); var p = new Autopilot(); double top = 0;
                for (int i = 0; i < 1000; i++) { var inp = p.Control(b, 0.01); inp.SteerCmd = 0; inp.Throttle = 1; if (b.Frame.S > 70 && b.Frame.S < 150) { } b.Step(0.01, inp); top = Math.Max(top, b.SpeedKmh); if (b.Crashed || b.Frame.S > 68 && b.Frame.S < 100) break; }
                Assert.That(top, Is.InRange(lo - 8, hi), spec.Name);
            }
        }
    }

    public class StartingAndCarbTests
    {
        [Test] public void KickStart_ColdWithoutChoke_FailsMoreOftenThanWithChoke_AndPrimingMatters()
        {
            Func<bool, bool, int> trials = (choke, prime) =>
            {
                var b = BikePresets.S51Stock(); int ok = 0; var rng = new Rng(11);
                for (int i = 0; i < 400; i++) { var e = new TwoStrokeEngine(b.Engine, b.Carb); e.PistonTempC = 15; e.Carb.Choke = choke ? 1 : 0; if (prime) e.Carb.TicklerHeld = 2.0; if (e.TryKickStart(0.9, rng.Next())) ok++; }
                return ok;
            };
            int cold = trials(false, true), chokedPrimed = trials(true, true), chokedUnprimed = trials(true, false);
            Assert.Greater(chokedPrimed, cold * 1.8); Assert.Greater(chokedPrimed, chokedUnprimed * 3); Assert.Greater(chokedPrimed, 250);
        }
        [Test] public void KickStart_FloodedEngine_AlmostNeverStarts_UntilItDrains()
        {
            var b = BikePresets.S51Stock(); var e = new TwoStrokeEngine(b.Engine, b.Carb); e.Carb.TicklerHeld = 2.0; e.Carb.FloodLevel = 1.0; var rng = new Rng(3); int ok = 0;
            for (int i = 0; i < 100; i++) if (e.TryKickStart(1.0, rng.Next())) ok++;
            Assert.Less(ok, 12);
        }
        [Test] public void KickStart_WeakKickDoesNotStart_AndIsDeterministic()
        {
            var b = BikePresets.S51Stock(); var e = new TwoStrokeEngine(b.Engine, b.Carb); e.Carb.TicklerHeld = 2; e.PistonTempC = 60;
            Assert.IsFalse(e.TryKickStart(0.1, 0.0));
            var e2 = new TwoStrokeEngine(b.Engine, b.Carb); e2.Carb.TicklerHeld = 2; e2.PistonTempC = 60; Assert.IsTrue(e2.TryKickStart(1.0, 0.01)); Assert.IsTrue(e2.Running);
        }
        [Test] public void Rider_ReactionMultiplier_MonotoneInBac_AndNoEffectBelowThreshold()
        {
            Assert.AreEqual(1.0, RiderModel.ReactionMultiplier(0.0, 0), 1e-12); Assert.AreEqual(1.0, RiderModel.ReactionMultiplier(0.2, 0), 1e-12);
            double prev = 1.0; for (double bac = 0.0; bac <= 1.5; bac += 0.05) { double m = RiderModel.ReactionMultiplier(bac, 0); Assert.GreaterOrEqual(m, prev - 1e-12); prev = m; }
            Assert.AreEqual(1.15, RiderModel.ReactionMultiplier(0.5, 0), 0.01); Assert.AreEqual(1.3, RiderModel.ReactionMultiplier(0.8, 0), 0.01);
            Assert.Greater(RiderModel.ReactionMultiplier(0.0, 1.0), RiderModel.ReactionMultiplier(0.0, 0.0));
            Assert.AreEqual(0.35, RiderModel.Metabolise(0.5, 1.0), 1e-9); Assert.AreEqual(0.0, RiderModel.Metabolise(0.1, 5), 1e-9);
            Assert.Greater(RiderModel.Confidence(0.8, 0), 1.0); Assert.Less(RiderModel.Confidence(0.0, 1.0), 1.0);
        }
        [Test] public void Rider_DrunkRidersAreNotFasterOrMoreConsistentThanSober()
        {
            Func<double, double[]> run = bac =>
            { var track = new OvalTrack(); var bike = Simulation.NewOnTrack(BikePresets.S51Stock(), track, 8, 1); var p = new Autopilot { Noise = new Rng(21) }; p.Rider.Bac = bac; var r = Simulation.RunLaps(bike, p, 5, 300); return new[] { r.Crashed ? 1.0 : 0.0, r.LapTimes.Count > 1 ? r.LapTimes[1] : 99, MathUtil.Deg(r.MaxLean) }; };
            var sober = run(0.0); var tipsy = run(0.1); var drunk = run(0.9);
            Assert.AreEqual(sober[1], tipsy[1], 0.4, "0.01 % has no meaningful effect"); Assert.IsTrue(drunk[0] == 1.0 || drunk[1] >= sober[1] - 1.0 || drunk[2] > sober[2]);
        }
        [Test] public void Presets_AreInternallyConsistent()
        {
            foreach (var b in new[] { BikePresets.S51Stock(), BikePresets.Sr2Stock(), BikePresets.Sr2Race(), BikePresets.Rt125Stock() })
            {
                Assert.Greater(b.Engine.Displacement, 40e-6, b.Name); Assert.Less(b.Engine.Displacement, 130e-6);
                Assert.That(b.Mass, Is.InRange(100, 200)); Assert.That(b.CgBehindFront, Is.InRange(0.4 * b.Wheelbase, 0.6 * b.Wheelbase + 0.1));
                var e = new TwoStrokeEngine(b.Engine, b.Carb); Assert.Greater(e.PeakTorqueNm(), 1.5, b.Name);
                Assert.AreEqual(b.Carb.LambdaAtRef, new Carburettor(b.Carb).Lambda(1.0), 0.25, b.Name + " set-up is not wildly off");
            }
            Assert.AreEqual(47.6, BikePresets.Sr2Stock().Engine.Displacement * 1e6, 1.0); Assert.AreEqual(49.8, BikePresets.S51Stock().Engine.Displacement * 1e6, 0.6); Assert.AreEqual(123.2, BikePresets.Rt125Stock().Engine.Displacement * 1e6, 1.0);
        }
        [Test] public void Clone_IsIndependent()
        {
            var a = BikePresets.S51Stock(); var b = a.Clone(); b.Engine.ExhaustDur = 170; b.Carb.MainJet = 90; b.Drive.GearRatios[0] = 9; b.TyreR.PressureBar = 0.5;
            Assert.AreEqual(148, a.Engine.ExhaustDur); Assert.AreEqual(72, a.Carb.MainJet); Assert.AreEqual(3.385, a.Drive.GearRatios[0], 1e-9); Assert.AreEqual(2.0, a.TyreR.PressureBar, 1e-9);
        }
    }
}
