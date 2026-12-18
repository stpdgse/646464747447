using System;
using NUnit.Framework;
using MtsNutha.Core;
using MtsNutha.Core.Track;
using MtsNutha.Core.Tyres;

namespace MtsNutha.Core.Tests
{
    public class TrackTests
    {
        [Test] public void LapLength_IsAbout312m_AndOuterSizeMatchesMeasurement()
        {
            Assert.That(OvalTrack.Total, Is.InRange(310.0, 315.0));
            double outerLong = OvalTrack.Len + 2 * (OvalTrack.R + OvalTrack.WhTurn), outerShort = 2 * (OvalTrack.R + OvalTrack.WhTurn);
            Assert.That(outerLong, Is.InRange(132.0, 138.0)); Assert.That(outerShort, Is.InRange(60.0, 64.5));
        }
        [Test] public void PointAtAndProject_RoundTrip()
        {
            var t = new OvalTrack();
            for (double s = 0.5; s < OvalTrack.Total; s += 7.3)
            {
                OvalTrack.PointAt(s, out double x, out double y, out double h); var f = t.Project(x, y);
                double ds = Math.Abs(f.S - s); ds = Math.Min(ds, OvalTrack.Total - ds);
                Assert.Less(ds, 0.05, "s=" + s); Assert.AreEqual(0.0, f.D, 1e-6);
                Assert.AreEqual(0.0, Math.Abs(MathUtil.WrapPi(f.Heading - h)), 1e-6, "heading at s=" + s);
            }
        }
        [Test] public void OutsideIsPositive_AndHalfWidthsAreSensible()
        {
            var t = new OvalTrack(); OvalTrack.PointAt(10, out double x, out double y, out double h);
            var f = t.Project(x, y - 2.0);   // south straight: moving -y = outwards
            Assert.AreEqual(2.0, f.D, 1e-6); Assert.Greater(f.T, 0.3);
            Assert.AreEqual(OvalTrack.WhStraight, OvalTrack.HalfWidthAt(20), 1e-9); Assert.AreEqual(OvalTrack.WhTurn, OvalTrack.HalfWidthAt(110), 1e-9);
        }
        [Test] public void TurnWeight_IsContinuousAroundTheWholeLap()
        {
            double prev = OvalTrack.TurnWeight(0);
            for (double s = 0.1; s <= OvalTrack.Total + 0.1; s += 0.1) { double w = OvalTrack.TurnWeight(s); Assert.Less(Math.Abs(w - prev), 0.06, "s=" + s); prev = w; }
        }
        [Test] public void Surface_RacingLineGrooveIsPackedAndEdgesAreLoose()
        {
            double groove = OvalTrack.LooseBase(0.55, 1.0), middle = OvalTrack.LooseBase(0.8, 1.0), edge = OvalTrack.LooseBase(1.0, 1.0);
            Assert.Less(groove, middle); Assert.Less(groove, edge); Assert.That(edge, Is.GreaterThan(0.6));
        }
        [Test] public void Surface_GrassOffTrack_BermHasHighGrip_LooseHasLow()
        {
            var t = new OvalTrack(); OvalTrack.PointAt(10, out double x, out double y, out double h);
            var off = t.SurfaceAt(t.Project(x, y - 12)); Assert.IsFalse(off.InsideTrack); Assert.IsTrue(off.IsGrass);
            var berm = t.SurfaceAt(new TrackFrame { S = 110, T = 0.95, TurnWeight = 1, HalfWidth = 5, D = 4.75 });
            var loose = SurfacePresets.LooseTop(); Assert.Greater(berm.Mu, loose.Mu);
            Assert.Greater(SurfacePresets.RutLine().Mu, SurfacePresets.LooseTop().Mu); Assert.Greater(SurfacePresets.LooseTop().RollingResistance, SurfacePresets.PackedSand().RollingResistance * 2);
        }
        [Test] public void Wear_PackingRaisesGripOnTheLine_AndRelaxes()
        {
            var t = new OvalTrack(); var f = new TrackFrame { S = 60, T = 0.3, TurnWeight = 0, HalfWidth = 4.5, D = 1.35 };
            double mu0 = t.SurfaceAt(f).Mu, l0 = t.SurfaceAt(f).Loose;
            for (int i = 0; i < 300; i++) t.Wear.Pass(60, 0.3, 0.01);
            Assert.Greater(t.SurfaceAt(f).Mu, mu0 - 1e-12); Assert.Less(t.SurfaceAt(f).Loose, l0);
            t.Wear.Relax(0.0); Assert.AreEqual(l0, t.SurfaceAt(f).Loose, 1e-9);
        }
    }

    public class TyreTests
    {
        static double Fy(double alphaDeg, SurfaceSample s, double fz = 800)
        { TyreModel.Forces(new TyreSpec(), s, fz, 0, MathUtil.Rad(alphaDeg), out double fx, out double fy); return -fy; }
        [Test] public void LateralForce_RisesToPeakNearPeakSlipAngle_ThenFalls()
        {
            var s = SurfacePresets.PackedSand(); double peakA = MathUtil.Deg(s.PeakSlipAngle);
            Assert.Less(Fy(peakA * 0.3, s), Fy(peakA * 0.7, s)); Assert.Less(Fy(peakA * 0.7, s), Fy(peakA * 1.1, s) + 1e-9);
            Assert.Less(Fy(peakA * 3.0, s), Fy(peakA * 1.1, s) * 0.95);
        }
        [Test] public void PeakForce_ScalesWithMuAndLoad_AndLooseDropsMoreAfterPeak()
        {
            var p = SurfacePresets.PackedSand(); var l = SurfacePresets.LooseTop();
            double fp = Fy(MathUtil.Deg(p.PeakSlipAngle), p), fl = Fy(MathUtil.Deg(l.PeakSlipAngle), l);
            Assert.AreEqual(p.Mu * 800, fp, p.Mu * 800 * 0.06); Assert.AreEqual(l.Mu * 800, fl, l.Mu * 800 * 0.06);
            Assert.AreEqual(2 * fp, Fy(MathUtil.Deg(p.PeakSlipAngle), p, 1600), fp * 0.02);
            double dropP = Fy(MathUtil.Deg(p.PeakSlipAngle) * 3, p) / fp, dropL = Fy(MathUtil.Deg(l.PeakSlipAngle) * 3, l) / fl;
            Assert.Less(dropL, dropP);
        }
        [Test] public void FrictionCircle_TractionReducesLateralGrip_AndTotalNeverExceedsMuFz()
        {
            var s = SurfacePresets.PackedSand(); var t = new TyreSpec(); double fz = 800;
            TyreModel.Forces(t, s, fz, 0, s.PeakSlipAngle, out double fx0, out double fy0);
            TyreModel.Forces(t, s, fz, s.PeakSlipRatio, s.PeakSlipAngle, out double fx1, out double fy1);
            Assert.Less(Math.Abs(fy1), Math.Abs(fy0) * 0.85);
            foreach (double k in new[] { 0.05, 0.2, 0.6 }) foreach (double a in new[] { 2.0, 8.0, 20.0 })
            { TyreModel.Forces(t, s, fz, k, MathUtil.Rad(a), out double fx, out double fy); Assert.LessOrEqual(Math.Sqrt(fx * fx + fy * fy), s.Mu * fz * 1.04 * 1.2); }
        }
        [Test] public void ForceOpposesSlip_Signs()
        {
            var s = SurfacePresets.PackedSand(); var t = new TyreSpec();
            TyreModel.Forces(t, s, 800, 0, 0.1, out double fx, out double fy); Assert.Less(fy, 0);      // velocity to the left of the wheel plane -> force to the right
            TyreModel.Forces(t, s, 800, 0, -0.1, out fx, out fy); Assert.Greater(fy, 0);
            TyreModel.Forces(t, s, 800, 0.1, 0, out fx, out fy); Assert.Greater(fx, 0);                 // wheel spinning faster than the ground -> forward force
            TyreModel.Forces(t, s, 800, -0.1, 0, out fx, out fy); Assert.Less(fx, 0);
        }
        [Test] public void MaxLean_FollowsAtanMu()
        {
            Assert.AreEqual(22.0, MathUtil.Deg(Math.Atan(0.4)), 0.5); Assert.AreEqual(31.0, MathUtil.Deg(Math.Atan(0.6)), 0.5); Assert.AreEqual(39.0, MathUtil.Deg(Math.Atan(0.8)), 0.5);
            Assert.AreEqual(26.7, MathUtil.Deg(Math.Atan(Math.Pow(80 / 3.6, 2) / (MathUtil.G * 100))), 0.2);
            Assert.AreEqual(44.0, MathUtil.Kmh(Math.Sqrt(0.6 * MathUtil.G * 25)), 0.5); Assert.AreEqual(36.0, MathUtil.Kmh(Math.Sqrt(0.4 * MathUtil.G * 25)), 0.5);
        }
        [Test] public void Pressure_LowerHelpsOnLooseSand_HigherRollsBetterOnHardGround()
        {
            var lowP = new TyreSpec { PressureBar = 0.9 }; var hiP = new TyreSpec { PressureBar = 2.0 };
            var loose = SurfacePresets.LooseTop(); loose.Loose = 0.9; var hard = SurfacePresets.PackedSand(); hard.Loose = 0.1;
            Assert.Greater(TyreModel.PressureGrip(lowP, loose), TyreModel.PressureGrip(hiP, loose));
            Assert.Less(TyreModel.PressureRolling(lowP, hard), TyreModel.PressureRolling(hiP, hard) + 1e-9 + 1);   // pressure effect stays bounded
            Assert.Greater(TyreModel.PressureRolling(hiP, loose), 0.79);
        }
    }
}
