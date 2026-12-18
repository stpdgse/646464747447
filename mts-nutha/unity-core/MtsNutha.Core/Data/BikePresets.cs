using System;
using MtsNutha.Core.Engine;
using MtsNutha.Core.Drivetrain;
using MtsNutha.Core.Tyres;
using MtsNutha.Core.Dynamics;
namespace MtsNutha.Core.Data
{
    /// <summary>Stock and race set-ups. Values marked [est] are estimates (see research/physics-research.md and unity-core/README.md).</summary>
    public static class BikePresets
    {
        public static BikeSpec S51Stock()
        {
            var e = new EngineSpec { Name = "M541 38x44", Bore = 0.038, Stroke = 0.044, RodLength = 0.085, GeometricCR = 9.5,
                InletDur = 122, TransferDur = 118, ExhaustDur = 148, RefInletDur = 122, RefTransferDur = 118, RefExhaustDur = 148,
                BmepBar = 6.3, PeakTorqueRpm = 4800, PeakPowerRpm = 5500, IdleRpm = 1500, RedlineRpm = 8000, Inertia = 0.018,
                IgnitionAdvanceDeg = 15, OptimalAdvanceDeg = 15, OilFraction = 0.03, PistonClearanceMm = 0.035 };
            e.RefEffectiveCR = e.EffectiveCR;
            return new BikeSpec
            {
                Name = "Simson S51 (stock)", BikeMass = 84, RiderMass = 75, Wheelbase = 1.209, CgBehindFront = 0.64, CgHeight = 0.62,
                Engine = e, Carb = new CarbSpec(),    // BVF 16N1-11 with its reference jets
                Drive = new DrivetrainSpec { Primary = 3.47, GearRatios = new[] { 3.385, 2.5, 1.895, 1.545 }, FrontSprocket = 15, RearSprocket = 34 },
                TyreF = new TyreSpec { Radius = 0.2655, PressureBar = 1.5 }, TyreR = new TyreSpec { Radius = 0.2655, PressureBar = 2.0 }
            };
        }

        /// <summary>Stock SR2 RH50 II: 2-speed hand shift (the rider uses the clutch lever and a hand lever), 1.5 PS @ 5000.</summary>
        public static BikeSpec Sr2Stock()
        {
            var e = new EngineSpec { Name = "RH50 II 38x42", Bore = 0.038, Stroke = 0.042, RodLength = 0.080, GeometricCR = 7.0,
                InletDur = 120, TransferDur = 115, ExhaustDur = 145, RefInletDur = 120, RefTransferDur = 115, RefExhaustDur = 145,   // [est]
                BmepBar = 3.0, PeakTorqueRpm = 4200, PeakPowerRpm = 5000, IdleRpm = 1400, RedlineRpm = 6800, Inertia = 0.015,
                IgnitionAdvanceDeg = 13, OptimalAdvanceDeg = 13, OilFraction = 0.04, PistonClearanceMm = 0.035 };
            e.RefEffectiveCR = e.EffectiveCR;
            var c = new CarbSpec { Name = "BVF NKJ 122-4", BoreMm = 12, RefBoreMm = 12, MainJet = 55, RefMainJet = 55, NeedleJet = 210, RefNeedleJet = 210, IdleJet = 0, RefIdleJet = 0 };
            return new BikeSpec
            {
                Name = "Simson SR2 (stock)", BikeMass = 55, RiderMass = 75, Wheelbase = 1.15, CgBehindFront = 0.60, CgHeight = 0.62,   // wheelbase [est]
                Engine = e, Carb = c,
                Drive = new DrivetrainSpec { Primary = 3.307, GearRatios = new[] { 3.5, 2.0 }, FrontSprocket = 15, RearSprocket = 34 },
                TyreF = new TyreSpec { Radius = 0.30, PressureBar = 1.4 }, TyreR = new TyreSpec { Radius = 0.30, PressureBar = 1.6 },    // radius [est]
                BrakeMaxFront = 70, BrakeMaxRear = 50
            };
        }

        /// <summary>Rennate-style SR2 copy: 11T front / 36T rear, 14 mm NKJ, ZT sport pipe (mild resonance), 1:25 oil, longer exhaust duration.</summary>
        public static BikeSpec Sr2Race()
        {
            var b = Sr2Stock(); b.Name = "Simson SR2 (Nutha race copy)";
            var e = b.Engine; e.Name = "RH50 II race"; e.ExhaustDur = 158; e.TransferDur = 120; e.InletDur = 124; e.GeometricCR = 9.0; e.OptimalAdvanceDeg = 15; e.IgnitionAdvanceDeg = 15;
            e.PipeLengthMm = 640; e.PipeGain = 0.07; e.PipeWidth = 0.14; e.RedlineRpm = 9500; e.OilFraction = 0.04; e.OilQuality = 1.3; e.BmepBar = 3.6;
            b.Carb.BoreMm = 14; b.Carb.RefBoreMm = 12; b.Carb.MainJet = 70; b.Carb.RefMainJet = 55; b.Carb.NeedleJet = 215; b.Carb.NeedleClip = 4;   // jetted up for the 14 mm bore
            b.Drive.FrontSprocket = 11; b.Drive.RearSprocket = 36;
            b.TyreR.PressureBar = 1.0; b.TyreF.PressureBar = 1.0; b.TyreR.GripScale = 1.05; b.TyreF.GripScale = 1.05;   // knobbly tyres on sand
            return b;
        }

        /// <summary>Classic MZ RT 125/2: 123 cc, 6.3 PS @ 5200, 3-speed foot shift. Gear ratios are [est].</summary>
        public static BikeSpec Rt125Stock()
        {
            var e = new EngineSpec { Name = "RT 125/2 52x58", Bore = 0.052, Stroke = 0.058, RodLength = 0.110, GeometricCR = 6.8,
                InletDur = 125, TransferDur = 120, ExhaustDur = 152, RefInletDur = 125, RefTransferDur = 120, RefExhaustDur = 152,
                BmepBar = 4.6, PeakTorqueRpm = 4300, PeakPowerRpm = 5200, IdleRpm = 1300, RedlineRpm = 6500, Inertia = 0.032,
                IgnitionAdvanceDeg = 17, OptimalAdvanceDeg = 17, OilFraction = 0.04, PistonClearanceMm = 0.04 };
            e.RefEffectiveCR = e.EffectiveCR;
            var c = new CarbSpec { Name = "BVF 24N1", BoreMm = 24, RefBoreMm = 24, MainJet = 105, RefMainJet = 105, NeedleJet = 270, RefNeedleJet = 270, IdleJet = 40, RefIdleJet = 40, FloatLevel = 1.0 };
            return new BikeSpec
            {
                Name = "MZ RT 125/2 (stock)", BikeMass = 95, RiderMass = 75, Wheelbase = 1.212, CgBehindFront = 0.66, CgHeight = 0.64,
                Engine = e, Carb = c,
                Drive = new DrivetrainSpec { Primary = 2.8, GearRatios = new[] { 2.38, 1.45, 1.0 }, FrontSprocket = 15, RearSprocket = 36 },
                TyreF = new TyreSpec { Radius = 0.30, PressureBar = 1.5 }, TyreR = new TyreSpec { Radius = 0.30, PressureBar = 1.8 }, BrakeMaxFront = 130, BrakeMaxRear = 100
            };
        }
    }
}
