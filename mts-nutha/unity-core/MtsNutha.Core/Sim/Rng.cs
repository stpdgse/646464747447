using System;
namespace MtsNutha.Core.Sim
{
    /// <summary>Small deterministic PRNG (xorshift64*). Same seed -> same sequence on every platform.</summary>
    public sealed class Rng
    {
        private ulong _s;
        public Rng(ulong seed) { _s = seed == 0 ? 0x9E3779B97F4A7C15UL : seed; }
        public ulong NextU64() { _s ^= _s >> 12; _s ^= _s << 25; _s ^= _s >> 27; return _s * 0x2545F4914F6CDD1DUL; }
        /// <summary>uniform in [0,1)</summary>
        public double Next() { return (NextU64() >> 11) * (1.0 / 9007199254740992.0); }
        public double Range(double a, double b) { return a + (b - a) * Next(); }
        /// <summary>approx. standard normal (sum of 12 uniforms)</summary>
        public double Gauss() { double s = 0; for (int i = 0; i < 12; i++) s += Next(); return s - 6.0; }
    }
}
