using System;
using MtsNutha.Core.Engine;
using MtsNutha.Core.Drivetrain;
using MtsNutha.Core.Tyres;
namespace MtsNutha.Core.Dynamics
{
    public sealed class BikeSpec
    {
        public string Name = "bike";
        public double BikeMass = 84;            // wet, kg
        public double RiderMass = 75;
        public double Wheelbase = 1.209;
        public double CgBehindFront = 0.62;     // CG distance behind the front axle contact point (combined bike + rider)
        public double CgHeight = 0.62;
        public double RakeDeg = 28;
        public double CdA = 0.55;               // m2 incl. rider
        public double WheelInertiaFront = 0.20;
        public double RollGyrationK = 0.18;    // radius of gyration about the CG for roll (m)
        public double YawRadius = 0.42;         // radius of gyration for yaw (m)
        public double BrakeMaxFront = 110, BrakeMaxRear = 80;   // Nm at the wheel (drum brakes)
        public double LeanAssist = 0.0;         // 0..1 hybrid rider-balance assist (see plan)
        public double RiderLeanTorqueMax = 180; // Nm the rider can apply with the body
        public EngineSpec Engine = new EngineSpec();
        public CarbSpec Carb = new CarbSpec();
        public DrivetrainSpec Drive = new DrivetrainSpec();
        public TyreSpec TyreF = new TyreSpec { Radius = 0.2655 }, TyreR = new TyreSpec { Radius = 0.2655 };
        public double Mass { get { return BikeMass + RiderMass; } }
        public double CgAheadOfRear { get { return Wheelbase - CgBehindFront; } }
        public BikeSpec Clone()
        {
            var b = (BikeSpec)MemberwiseClone();
            b.Engine = Engine.Clone(); b.Carb = (CarbSpec)MemberwiseClone2(Carb); b.Drive = Drive2(Drive);
            b.TyreF = (TyreSpec)MemberwiseClone3(TyreF); b.TyreR = (TyreSpec)MemberwiseClone3(TyreR); return b;
        }
        static object MemberwiseClone2(CarbSpec c) { var n = new CarbSpec(); foreach (var f in typeof(CarbSpec).GetFields()) f.SetValue(n, f.GetValue(c)); return n; }
        static object MemberwiseClone3(TyreSpec c) { var n = new TyreSpec(); foreach (var f in typeof(TyreSpec).GetFields()) f.SetValue(n, f.GetValue(c)); return n; }
        static DrivetrainSpec Drive2(DrivetrainSpec c) { var n = new DrivetrainSpec(); foreach (var f in typeof(DrivetrainSpec).GetFields()) f.SetValue(n, f.GetValue(c)); n.GearRatios = (double[])c.GearRatios.Clone(); return n; }
    }

    public struct RiderInput
    {
        public double SteerCmd;      // bar angle rad, + = left
        public double Throttle;      // 0..1
        public double Clutch;        // 0 released .. 1 pulled
        public double BrakeFront, BrakeRear;   // 0..1
        public double BodyLean;      // -1 (right) .. +1 (left)
        public int FootOut;          // -1 right foot, 0 none, +1 left foot
    }
}
