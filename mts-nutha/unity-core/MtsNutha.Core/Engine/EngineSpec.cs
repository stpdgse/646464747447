using System;
namespace MtsNutha.Core.Engine
{
    /// <summary>Everything that defines a two-stroke engine. Tuning = editing these fields; the model derives power band, heat and mixture from them.</summary>
    public sealed class EngineSpec
    {
        public string Name = "engine";
        // geometry
        public double Bore = 0.038, Stroke = 0.044, RodLength = 0.085;      // m
        public double GeometricCR = 9.5;
        // port timing (crank degrees, duration)
        public double InletDur = 122, TransferDur = 118, ExhaustDur = 148;
        public double RefInletDur = 122, RefTransferDur = 118, RefExhaustDur = 148;   // stock values the base curve was fitted to
        // base curve fit for the stock engine
        public double BmepBar = 6.3;          // net bmep at peak torque
        public double PeakTorqueRpm = 4800, PeakPowerRpm = 5500, IdleRpm = 1500, RedlineRpm = 8500;
        public double Inertia = 0.018;        // crank + flywheel + clutch drum, kg m2
        // ignition
        public double IgnitionAdvanceDeg = 15, OptimalAdvanceDeg = 15, RefEffectiveCR = 6.9;
        // exhaust
        public double PipeLengthMm = 0;       // tuned length; 0 = plain silencer (no resonance)
        public double PipeGain = 0.0, PipeWidth = 0.12;   // peak torque gain (fraction) and relative width of the resonance bump
        public double BackPressureLoss = 0.0; // 0..0.2 (clogged silencer)
        // mixture / lubrication
        public double OilFraction = 0.03;     // 1:33 = 0.03, 1:50 = 0.02, 1:25 = 0.04
        public double OilQuality = 1.0;       // modern 2T oil ~1.3
        // thermal
        public double PistonClearanceMm = 0.035;
        public double FinDirt = 0.0;          // 0..1 dust on the fins reduces cooling
        public double HeatCapacity = 500.0;   // J/K lumped piston/cylinder
        public double MaxHeatW = 1300.0;      // heat into the piston/barrel at WOT peak power rpm, lambda 0.9, stock ignition
        public double CompressionBarCranking = 10.0;

        public double Displacement { get { return Math.PI / 4.0 * Bore * Bore * Stroke; } }
        public double ExhaustPortHeight { get { return PistonGeometry.PortHeightForDuration(Stroke, RodLength, ExhaustDur); } }
        /// <summary>Compression ratio from the point where the exhaust port closes (what the mixture really sees).</summary>
        public double EffectiveCR
        {
            get
            {
                double sClose = Stroke - ExhaustPortHeight;                 // travel below TDC when the port closes
                return 1.0 + (GeometricCR - 1.0) * (sClose / Stroke);
            }
        }
        /// <summary>Power band shift in rpm caused by changed port timing relative to the fitted stock engine.</summary>
        public double PortRpmShift { get { return 90.0 * (ExhaustDur - RefExhaustDur) + 60.0 * (TransferDur - RefTransferDur) + 25.0 * (InletDur - RefInletDur); } }
        public EngineSpec Clone() { return (EngineSpec)MemberwiseClone(); }
    }

    public sealed class CarbSpec
    {
        public string Name = "BVF 16N1-11";
        public double BoreMm = 16, RefBoreMm = 16;
        public double MainJet = 72, RefMainJet = 72;         // 1/100 mm
        public double NeedleJet = 215, RefNeedleJet = 215;   // 1/100 mm
        public int NeedleClip = 3, RefNeedleClip = 3;        // 1 = top groove (lean) ... 5 (rich)
        public double IdleJet = 35, RefIdleJet = 35;         // 0 = no idle circuit (NKJ)
        public double IdleScrewTurns = 1.5;
        public double FloatLevel = 1.0;                      // 1 = nominal, >1 rich
        public double LambdaAtRef = 0.90;                    // mixture of the stock set-up at WOT
        public double RelaxCapacity = 1.0;
    }
}
