// Draws one strike at a time. Put it on an empty object, give it the material, and call Strike.
using UnityEngine;
using UnityEngine.Rendering;

namespace Forge.Lightning
{
    [RequireComponent(typeof(MeshFilter), typeof(MeshRenderer))]
    public class LightningStrike : MonoBehaviour
    {
        public BoltOptions shape = new BoltOptions();
        [ColorUsage(false, true)] public Color color = new Color(0.62f, 0.7f, 1f) * 14f;
        [Tooltip("Optional. Its intensity is set to flashIntensity times the strike's brightness.")] public Light flash;
        public float flashIntensity = 6f;
        [Tooltip("Optional. Played late, by the distance to the listener.")] public AudioSource thunder;
        [Tooltip("One soft glow in place of flicker. Offer this in the game's settings.")] public bool gentleFlashes;

        /// <summary>0 to 1 right now. Read it to light clouds, rain or the HUD in step with the bolt.</summary>
        public float Level { get; private set; }
        public bool Playing { get; private set; }

        static readonly int ColorId = Shader.PropertyToID("_BoltColor"), StateId = Shader.PropertyToID("_BoltState");
        Mesh mesh;
        MeshRenderer view;
        MaterialPropertyBlock block;
        float age, longest;

        void Prepare()
        {
            if (mesh != null) return;
            mesh = new Mesh { name = "Lightning", indexFormat = IndexFormat.UInt16 };
            mesh.MarkDynamic();
            GetComponent<MeshFilter>().sharedMesh = mesh;
            view = GetComponent<MeshRenderer>();
            view.shadowCastingMode = ShadowCastingMode.Off;
            view.receiveShadows = false;
            block = new MaterialPropertyBlock();
        }

        void OnDestroy() { if (mesh != null) { if (Application.isPlaying) Destroy(mesh); else DestroyImmediate(mesh); } }

        /// <param name="seed">Send this with the event, or work it out from the round's seed and the strike number.</param>
        /// <param name="late">Seconds since the strike began, for a message that arrived late.</param>
        public void Strike(uint seed, Vector3 from, Vector3 to, float late = 0)
        {
            Prepare();
            // The mesh is in world space, whatever this object's transform.
            transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity);
            transform.localScale = Vector3.one;
            var bolt = BoltShape.Build(seed, from, to, shape);
            int n = Mathf.Min(bolt.Count, 16000);   // 4 corners each must fit 16-bit indices
            var self = new Vector3[n * 4];
            var other = new Vector3[n * 4];
            var corner = new Vector4[n * 4];
            var index = new int[n * 6];
            longest = 0.01f;
            for (int i = 0; i < n; i++) longest = Mathf.Max(longest, bolt[i].arcB);
            for (int i = 0; i < n; i++)
            {
                var s = bolt[i];
                for (int k = 0; k < 4; k++)
                {
                    bool end = k > 1;
                    self[i * 4 + k] = end ? s.b : s.a;
                    other[i * 4 + k] = end ? s.a : s.b;
                    corner[i * 4 + k] = new Vector4((k & 1) == 0 ? -1 : 1, (end ? s.radiusB : s.radiusA) * (end ? -1 : 1),
                        s.level == 0 ? s.bright : -s.bright, (end ? s.arcB : s.arcA) / longest);
                }
                int v = i * 4, t = i * 6;
                index[t] = v; index[t + 1] = v + 2; index[t + 2] = v + 1;
                index[t + 3] = v + 1; index[t + 4] = v + 2; index[t + 5] = v + 3;
            }
            mesh.Clear();
            mesh.vertices = self;
            mesh.SetUVs(0, corner);
            mesh.SetUVs(1, other);
            mesh.SetIndices(index, MeshTopology.Triangles, 0, false);
            var bounds = new Bounds(from, Vector3.zero);
            bounds.Encapsulate(to);
            bounds.Expand(Vector3.Distance(from, to));
            mesh.bounds = bounds;
            if (flash != null && flash.type != LightType.Directional) flash.transform.position = Vector3.Lerp(to, from, 0.15f);
            var listener = Camera.main;
            if (thunder != null && listener != null && thunder.clip != null)
            {
                thunder.transform.position = to;
                float wait = StrikeCurve.Leader + Vector3.Distance(listener.transform.position, to) / 343f - late;
                thunder.PlayDelayed(Mathf.Max(0, wait));
            }
            Playing = true;
            Show(late);
        }

        void Update() { if (Playing) Show(age + Time.deltaTime); }

        /// <summary>Shows the strike at an exact moment. Tests and replays call this directly.</summary>
        public void Show(float t)
        {
            Prepare();
            age = t;
            Playing = t < StrikeCurve.End;
            Level = StrikeCurve.Channel(t, gentleFlashes);
            float branches = StrikeCurve.Branches(t, gentleFlashes);
            float front = StrikeCurve.Front(t);
            bool leader = t < StrikeCurve.Leader && !gentleFlashes;
            block.SetColor(ColorId, color);
            block.SetVector(StateId, new Vector4(leader ? 0.02f : Level, leader ? 0.05f : branches * 3f, front, 0));
            view.SetPropertyBlock(block);
            view.enabled = Playing && (leader || Level > 0.001f || branches > 0.001f);
            if (flash != null) { flash.intensity = Level * flashIntensity; flash.enabled = Level > 0.001f; }
        }
    }
}
