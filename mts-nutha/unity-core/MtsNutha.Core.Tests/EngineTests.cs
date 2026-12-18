using System;
using NUnit.Framework;
using MtsNutha.Core;
using MtsNutha.Core.Engine;
using MtsNutha.Core.Data;
using MtsNutha.Core.Drivetrain;

namespace MtsNutha.Core.Tests
{
    public class EngineTests
    {
        [Test] public void PistonTravel_MatchesHandValues()
        {
            Assert.AreEqual(0.0, PistonGeometry.PistonTravel(0.044, 0.085, 0), 1e-12);
            Assert.AreEqual(0.044, PistonGeometry.PistonTravel(0.044, 0.085, 180), 1e-9);
            // 90 deg: r + l - sqrt(l^2 - r^2) = 0.022 + 0.085 - sqrt(0.085^2 - 0.022^2) -> but formula is r(1-cos)+l(1-sqrt(1-(r/l)^2))
            double expect = 0.022 + 0.085 * (1 - Math.Sqrt(1 - Math.Pow(0.022 / 0.085, 2)));
            Assert.AreEqual(expect, PistonGeometry.PistonTravel(0.044, 0.085, 90), 1e-9);
        }
        [Test] public void ExhaustPortDuration_S51_Is148()
        {
            // port top measured 13.294 mm above the crown at BDC (original DDR barrel) -> 148 deg duration, 106 deg ATDC
            Assert.AreEqual(148.0, PistonGeometry.PortDuration(0.044, 0.085, 0.013294), 1.0);
            Assert.AreEqual(106.0, PistonGeometry.PortOpeningAngle(0.044, 0.085, 0.013294), 0.6);
        }
        [Test] public void PortHeightForDuration_RoundTrips()
        {
            foreach (double d in new[] { 118.0, 148.0, 175.0 })
            { double h = PistonGeometry.PortHeightForDuration(0.044, 0.085, d); Assert.AreEqual(d, PistonGeometry.PortDuration(0.044, 0.085, h), 1e-6); }
        }
        [Test] public void TunedLength_GrahamBell()
        {
            Assert.AreEqual(758.0, ExhaustTuning.TunedLengthMm(196, 11000), 1.0);
            Assert.AreEqual(900.0, ExhaustTuning.TunedLengthMm(148, 7000), 15.0);
            Assert.AreEqual(7000.0, ExhaustTuning.ResonanceRpm(148, ExhaustTuning.TunedLengthMm(148, 7000)), 1e-6);
        }
        [Test] public void IgnitionAdvance_Sr2_25mm_IsAbout15Deg()
        {
            double d = PistonGeometry.AdvanceDegFromMm(0.042, 0.080, 2.5); Assert.That(d, Is.InRange(18.0, 26.0));
        }
        [Test] public void Gearing_S51_RoadSpeeds()
        {
            var b = BikePresets.S51Stock();
            Assert.AreEqual(45.3, MathUtil.Kmh(b.Drive.RoadSpeed(4, 5500, b.TyreR.Radius)), 0.8);
            Assert.AreEqual(2.267, b.Drive.FinalRatio, 0.001);
            // gears are monotone: higher gear = lower ratio
            for (int g = 1; g < b.Drive.MaxGear; g++) Assert.Greater(b.Drive.TotalRatio(g), b.Drive.TotalRatio(g + 1));
        }
        [Test] public void Gearing_Sr2_OverallRatios_MatchManual()
        {
            var b = BikePresets.Sr2Stock();
            Assert.AreEqual(26.2, b.Drive.TotalRatio(1), 0.15); Assert.AreEqual(15.0, b.Drive.TotalRatio(2), 0.1);
            var r = BikePresets.Sr2Race(); Assert.AreEqual(3.27, r.Drive.FinalRatio, 0.01);
        }
        [Test] public void PeakPower_MatchesDataSheets()
        {
            var s51 = new TwoStrokeEngine(BikePresets.S51Stock().Engine, BikePresets.S51Stock().Carb); s51.StartInstantly(5500);
            double ps = s51.PowerW(5500) / 735.5; Assert.That(ps, Is.InRange(3.2, 4.0), "S51 3.3-3.7 PS");
            var sr2 = BikePresets.Sr2Stock(); var e2 = new TwoStrokeEngine(sr2.Engine, sr2.Carb); e2.StartInstantly(5000);
            double ps2 = e2.PowerW(5000) / 735.5; Assert.That(ps2, Is.InRange(1.2, 1.9), "SR2 1.5 PS");
            var rt = BikePresets.Rt125Stock(); var e3 = new TwoStrokeEngine(rt.Engine, rt.Carb); e3.StartInstantly(5200);
            double ps3 = e3.PowerW(5200) / 735.5; Assert.That(ps3, Is.InRange(5.5, 7.2), "RT 6.3 PS");
        }
        [Test] public void PowerPeaks_NearStatedRpm()
        {
            var b = BikePresets.S51Stock(); var e = new TwoStrokeEngine(b.Engine, b.Carb); e.StartInstantly(5000);
            double best = 0, rpmBest = 0; for (double r = 2000; r <= 8000; r += 50) { double p = e.PowerW(r); if (p > best) { best = p; rpmBest = r; } }
            Assert.That(rpmBest, Is.InRange(5200, 5800));
        }
        [Test] public void Torque_PeaksBelowPowerPeak_AndFallsOffAboveIt()
        {
            var b = BikePresets.S51Stock(); var e = new TwoStrokeEngine(b.Engine, b.Carb); e.StartInstantly(3000);
            double bestT = 0, rT = 0; for (double r = 2000; r <= 8000; r += 50) { double t = e.FullThrottleTorque(r); if (t > bestT) { bestT = t; rT = r; } }
            Assert.That(rT, Is.InRange(4400, 5200)); Assert.That(bestT, Is.InRange(4.3, 5.7));
            Assert.Less(e.FullThrottleTorque(7500), 0.6 * bestT);
        }
        [Test] public void LongerExhaustDuration_RaisesPeakPowerAndMovesBandUp()
        {
            var a = BikePresets.S51Stock(); var b = BikePresets.S51Stock(); b.Engine.ExhaustDur = 165; b.Engine.TransferDur = 124;
            var ea = new TwoStrokeEngine(a.Engine, a.Carb); var eb = new TwoStrokeEngine(b.Engine, b.Carb);
            double pa = 0, ra = 0, pb = 0, rb = 0;
            for (double r = 2000; r <= 10000; r += 50) { double x = ea.PowerW(r), y = eb.PowerW(r); if (x > pa) { pa = x; ra = r; } if (y > pb) { pb = y; rb = r; } }
            Assert.Greater(rb, ra + 500); Assert.Greater(pb, pa);
            Assert.Less(eb.FullThrottleTorque(2500), ea.FullThrottleTorque(2500) * 1.02, "ported engine is not stronger at low rpm");
        }
        [Test] public void TunedPipe_AddsPowerInsideItsWindowOnly()
        {
            var b = BikePresets.S51Stock(); var e0 = new TwoStrokeEngine(b.Engine, b.Carb);
            var c = BikePresets.S51Stock(); c.Engine.PipeLengthMm = ExhaustTuning.TunedLengthMm(148, 6500); c.Engine.PipeGain = 0.1; var e1 = new TwoStrokeEngine(c.Engine, c.Carb);
            Assert.Greater(e1.PowerW(6500), e0.PowerW(6500) * 1.08); Assert.AreEqual(e0.PowerW(3000), e1.PowerW(3000), e0.PowerW(3000) * 0.01);
        }
        [Test] public void Carb_MainJetMonotone_BiggerJetRicher()
        {
            var b = BikePresets.S51Stock(); var carb = new Carburettor(b.Carb); double prev = 9;
            foreach (double j in new[] { 60.0, 66, 72, 78, 85 }) { b.Carb.MainJet = j; double lam = new Carburettor(b.Carb).Lambda(1.0); Assert.Less(lam, prev); prev = lam; }
            b.Carb.MainJet = 72; Assert.AreEqual(0.90, new Carburettor(b.Carb).Lambda(1.0), 0.001);
        }
        [Test] public void Carb_MainJetOnlyChangesHighThrottle()
        {
            var b = BikePresets.S51Stock(); double lowStock = new Carburettor(b.Carb).Lambda(0.3), hiStock = new Carburettor(b.Carb).Lambda(1.0);
            b.Carb.MainJet = 62; var c = new Carburettor(b.Carb);
            Assert.AreEqual(lowStock, c.Lambda(0.3), 0.02); Assert.Greater(c.Lambda(1.0), hiStock + 0.1);
        }
        [Test] public void Carb_BiggerBore_NeverReducesWotAirflow_AndLeansTheMixture()
        {
            var b = BikePresets.Sr2Stock(); var e12 = new TwoStrokeEngine(b.Engine, b.Carb);
            var c = BikePresets.Sr2Stock(); c.Carb.BoreMm = 14; var e14 = new TwoStrokeEngine(c.Engine, c.Carb);
            for (double r = 1500; r <= 9000; r += 500) Assert.GreaterOrEqual(e14.AirLimit(r), e12.AirLimit(r) - 1e-9);
            Assert.Greater(e14.Carb.Lambda(1.0), e12.Carb.Lambda(1.0));
        }
        [Test] public void Carb_NkjHasNoIdleCircuit_NeedleCoversIdle()
        {
            var b = BikePresets.Sr2Stock(); Assert.AreEqual(0, b.Carb.IdleJet); var c = new Carburettor(b.Carb);
            Assert.AreEqual(0.90, c.Lambda(0.05), 0.001);
        }
        [Test] public void Carb_TicklerFloodsAfterSixSeconds()
        {
            var c = new Carburettor(BikePresets.S51Stock().Carb); for (int i = 0; i < 200; i++) c.PressTickler(0.01);
            Assert.IsTrue(c.Primed); Assert.AreEqual(0, c.FloodLevel, 1e-9);
            for (int i = 0; i < 800; i++) c.PressTickler(0.01); Assert.Greater(c.FloodLevel, 0.3); Assert.Less(c.Lambda(0.5), 0.5, "flooded engine runs absurdly rich");
        }
        [Test] public void Ignition_TooMuchAdvance_LosesPowerAndHeats()
        {
            var a = BikePresets.S51Stock(); var b = BikePresets.S51Stock(); b.Engine.IgnitionAdvanceDeg = 24;
            var ea = new TwoStrokeEngine(a.Engine, a.Carb); var eb = new TwoStrokeEngine(b.Engine, b.Carb); ea.StartInstantly(5500); eb.StartInstantly(5500);
            Assert.Less(eb.PowerW(5500), ea.PowerW(5500)); ea.NetTorque(1); eb.NetTorque(1);
            Assert.Greater(eb.HeatInputW(1, 5500), ea.HeatInputW(1, 5500));
        }
        [Test] public void EffectiveCompression_BelowGeometric_AndRisesWithGeometric()
        {
            var b = BikePresets.S51Stock().Engine; Assert.Less(b.EffectiveCR, b.GeometricCR); Assert.That(b.EffectiveCR, Is.InRange(6.3, 8.0));
            double e1 = b.EffectiveCR; b.GeometricCR = 10.5; Assert.Greater(b.EffectiveCR, e1);
        }
    }
}
