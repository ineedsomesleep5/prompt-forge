// The shape of a lightning bolt, from a seed. Plain math, no scene objects.
// Adapted from VFX Forge's buildBolt (effects/lightning.js), MIT, (c) 2026 Kevin Ngo. See LICENSE.
using System.Collections.Generic;
using UnityEngine;

namespace Forge.Lightning
{
    public struct BoltSegment
    {
        public Vector3 a, b;
        public float radiusA, radiusB, bright;
        public float arcA, arcB;   // metres travelled from the cloud, side branches included
        public int level;          // 0 is the main channel
    }

    [System.Serializable]
    public class BoltOptions
    {
        [Tooltip("Thickness of the main channel in metres.")] public float radius = 0.35f;
        [Range(0.05f, 0.4f)] public float roughness = 0.22f;
        [Tooltip("Rough number of side branches off the main channel.")] public int branches = 9;
        [Range(0, 3)] public int branchLevels = 2;
        [Tooltip("Hard limit, so one strike can never flood the frame.")] public int maxSegments = 1500;
    }

    public static class BoltShape
    {
        static readonly float[] Bright = { 1f, 0.11f, 0.04f, 0.02f };
        static readonly float[] Thick = { 1f, 0.45f, 0.3f, 0.2f };

        struct Rng   // mulberry32: the same numbers on every machine
        {
            uint a;
            public Rng(uint seed) { a = seed; }
            public float Next()
            {
                unchecked
                {
                    a += 0x6D2B79F5u;
                    uint t = a;
                    t = (t ^ (t >> 15)) * (t | 1u);
                    t ^= t + (t ^ (t >> 7)) * (t | 61u);
                    return ((t ^ (t >> 14)) >> 8) / 16777216f;
                }
            }
            public Vector3 Direction()
            {
                float z = Next() * 2 - 1, turn = Next() * Mathf.PI * 2, s = Mathf.Sqrt(1 - z * z);
                return new Vector3(s * Mathf.Cos(turn), z, s * Mathf.Sin(turn));
            }
            public Vector3 Across(Vector3 along)
            {
                for (int i = 0; i < 8; i++)
                {
                    var side = Vector3.ProjectOnPlane(Direction(), along);
                    if (side.sqrMagnitude > 0.01f) return side.normalized;
                }
                return Vector3.Cross(along, Mathf.Abs(along.y) < 0.9f ? Vector3.up : Vector3.right).normalized;
            }
        }

        struct Limb { public List<Vector3> points; public List<float> arcs; public int level; public float length; }

        /// <summary>Same seed and end points, same bolt. The last main-channel point is exactly <paramref name="to"/>.</summary>
        public static List<BoltSegment> Build(uint seed, Vector3 from, Vector3 to, BoltOptions o = null)
        {
            o ??= new BoltOptions();
            var segments = new List<BoltSegment>();
            float height = Vector3.Distance(from, to);
            if (height < 0.01f) return segments;
            var rng = new Rng(seed);
            float shortest = height / 90f;

            // A few wide bends first, then finer and finer splitting between them.
            var bends = new List<Vector3> { from };
            var along = (to - from) / height;
            for (int i = 1; i < 5; i++)
                bends.Add(Vector3.Lerp(from, to, (i + (rng.Next() - 0.5f) * 0.5f) / 5f) + rng.Across(along) * (height * 0.07f * rng.Next()));
            bends.Add(to);

            var trunk = new Limb { points = Path(ref rng, bends, o.roughness, shortest), level = 0, length = height };
            trunk.arcs = Arcs(trunk.points, 0);
            Add(segments, trunk, o, ref rng);

            var queue = new Queue<Limb>();
            queue.Enqueue(trunk);
            while (queue.Count > 0 && segments.Count < o.maxSegments)
            {
                var limb = queue.Dequeue();
                if (limb.level >= o.branchLevels) continue;
                float gap = limb.level == 0 ? height / Mathf.Max(1, o.branches) : Mathf.Max(limb.length / 4f, shortest * 3);
                float since = rng.Next() * gap;
                for (int i = 2; i < limb.points.Count - 2 && segments.Count < o.maxSegments; i++)
                {
                    since += limb.arcs[i] - limb.arcs[i - 1];
                    if (since < gap) continue;
                    since = rng.Next() * gap * 0.5f;
                    float r = rng.Next();
                    float reach = limb.level == 0 ? height * (0.07f + 0.26f * r * r) : limb.length * (0.18f + 0.32f * r);
                    // Keep branches above the ground the bolt strikes.
                    reach = Mathf.Min(reach, Mathf.Max(0, limb.points[i].y - to.y) * 0.8f);
                    if (reach < shortest * 2) continue;
                    var ahead = (limb.points[i + 2] - limb.points[i - 2]).normalized;
                    float angle = 0.3f + 0.5f * rng.Next();
                    var way = (ahead * Mathf.Cos(angle) + rng.Across(ahead) * Mathf.Sin(angle)).normalized;
                    var end = limb.points[i] + way * reach;
                    var middle = Vector3.Lerp(limb.points[i], end, 0.5f) + rng.Direction() * (reach * 0.12f);
                    var branch = new Limb
                    {
                        points = Path(ref rng, new List<Vector3> { limb.points[i], middle, end }, o.roughness, Mathf.Max(shortest, reach / 40f)),
                        level = limb.level + 1, length = reach
                    };
                    branch.arcs = Arcs(branch.points, limb.arcs[i]);
                    Add(segments, branch, o, ref rng);
                    queue.Enqueue(branch);
                }
            }
            return segments;
        }

        static List<Vector3> Path(ref Rng rng, List<Vector3> bends, float rough, float shortest)
        {
            var points = new List<Vector3> { bends[0] };
            for (int i = 1; i < bends.Count; i++) Split(ref rng, bends[i - 1], bends[i], rough, shortest, points, 0);
            return points;
        }

        static void Split(ref Rng rng, Vector3 a, Vector3 b, float rough, float shortest, List<Vector3> points, int depth)
        {
            float length = Vector3.Distance(a, b);
            if (length < shortest || depth > 8) { points.Add(b); return; }
            float q = rng.Next();   // squared, so most bends are small and a few are sharp
            var middle = Vector3.Lerp(a, b, 0.5f + (rng.Next() - 0.5f) * 0.46f)
                       + rng.Across((b - a) / length) * (length * rough * (0.14f + 1.1f * q * q + 0.3f * rng.Next()));
            Split(ref rng, a, middle, rough, shortest, points, depth + 1);
            Split(ref rng, middle, b, rough, shortest, points, depth + 1);
        }

        static List<float> Arcs(List<Vector3> points, float start)
        {
            var arcs = new List<float> { start };
            for (int i = 1; i < points.Count; i++) arcs.Add(arcs[i - 1] + Vector3.Distance(points[i - 1], points[i]));
            return arcs;
        }

        static void Add(List<BoltSegment> segments, Limb limb, BoltOptions o, ref Rng rng)
        {
            int n = limb.points.Count - 1, level = Mathf.Min(limb.level, 3);
            float Taper(float u) => level == 0 ? 1 : 0.15f + 0.85f * Mathf.Pow(1 - u, 0.8f);
            for (int i = 0; i < n && segments.Count < o.maxSegments; i++)
                segments.Add(new BoltSegment
                {
                    a = limb.points[i], b = limb.points[i + 1], level = limb.level,
                    arcA = limb.arcs[i], arcB = limb.arcs[i + 1],
                    radiusA = o.radius * Thick[level] * Taper(i / (float)n),
                    radiusB = o.radius * Thick[level] * Taper((i + 1) / (float)n),
                    bright = Bright[level] * Taper(i / (float)n) * (0.75f + 0.5f * rng.Next())
                });
        }
    }

    /// <summary>How bright a strike is at each moment. Drive the bolt, cloud glow and lights from this one curve.</summary>
    public static class StrikeCurve
    {
        public const float Leader = 10f / 60f;     // the faint channel creeping down first
        public const float End = Leader + 36f / 60f;

        // Brightness for each 1/60 s after the main stroke: a flash, two more strokes, then dark.
        static readonly float[] Main =
        {
            1f, .55f, .24f, .12f, .12f, .12f, .12f, .12f, .8f, .36f, .085f, .085f, .085f, .085f, .045f, .045f, .045f, .045f,
            0, 0, 0, 0, 0, 0, 0, .75f, .3f, .032f, .032f, .032f, .032f, .032f, .032f, .032f, .032f, .032f
        };
        static readonly float[] Side = { 1f, .7f, .48f, .33f, .24f, .19f, .13f, .08f };

        static float At(float[] table, float t)
        {
            int frame = Mathf.FloorToInt((t - Leader) * 60f + 1e-3f);
            return frame >= 0 && frame < table.Length ? table[frame] : 0;
        }

        /// <summary>0 to 1. With <paramref name="gentle"/> on there is one soft glow and no flicker, for players sensitive to flashes.</summary>
        public static float Channel(float t, bool gentle = false)
        {
            if (!gentle) return At(Main, t);
            float u = (t - Leader) / (End - Leader);
            return u <= 0 || u >= 1 ? 0 : 0.35f * Mathf.Sin(u * Mathf.PI);
        }
        public static float Branches(float t, bool gentle = false) => gentle ? Channel(t, true) : At(Side, t);
        /// <summary>How far down the leader has reached, 0 to 1.</summary>
        public static float Front(float t) => Mathf.Clamp01(t / Leader);
    }
}
