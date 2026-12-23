// Finds a graphics level this machine can hold, before a round, then leaves it alone.
// The rules follow Too Close (src/views/pace.ts), MIT-0, by Spawnite. No Unity types here, so it tests anywhere.
using System;

namespace Forge
{
    public sealed class QualitySettler
    {
        const int Skip = 8, Take = 12, Sure = 3;
        readonly int top;
        readonly float budget;
        readonly float[] times = new float[Take];
        int skip = Skip, count, slow;
        bool cameDown;

        public int Level { get; private set; }
        public bool Settled { get; private set; }

        /// <param name="start">Level to try first. 0 is the lowest. Start phones at 0.</param>
        /// <param name="frameMs">The frame time to hold: 16.7 for 60 a second, 33.3 for 30.</param>
        public QualitySettler(int start, int levels, float frameMs = 16.7f)
        {
            if (levels < 1) throw new ArgumentOutOfRangeException(nameof(levels));
            top = levels - 1;
            budget = frameMs;
            Level = Math.Clamp(start, 0, top);
        }

        /// <summary>Call once a frame on the menu or start screen. Returns true when Level has just changed.</summary>
        /// <param name="frameMs">Time since the last frame.</param>
        /// <param name="gpuMs">Time the graphics card worked, or 0 if unknown. Without it the level can only go down,
        /// because the screen's refresh rate hides how much room is left.</param>
        public bool Add(float frameMs, bool focused, float gpuMs = 0)
        {
            if (Settled) return false;
            if (!focused || frameMs > 250) { Restart(); return false; }
            if (skip > 0) { skip--; return false; }
            bool known = gpuMs > 0;
            times[count++] = known ? gpuMs : frameMs;
            if (count < Take) return false;
            count = 0;
            Array.Sort(times);
            float cost = times[Take / 4];   // other programs only ever add time, so trust the quicker frames
            float limit = known ? budget * 0.6f : budget * 1.2f;
            if (cost > limit)
            {
                if (Level == 0) { Settled = true; return false; }
                if (++slow < Sure) return false;
                cameDown = true;
                return Go(Level - 1);
            }
            slow = 0;
            if (known && !cameDown && Level < top && cost < limit / 1.35f) return Go(Level + 1);
            Settled = true;
            return false;
        }

        /// <summary>Call when a round starts. What was timed so far is dropped and the level stays.</summary>
        public void Rest() => Restart();

        bool Go(int level) { Level = level; slow = 0; Restart(); return true; }
        void Restart() { skip = Skip; count = 0; }
    }
}
