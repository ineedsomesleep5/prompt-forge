using System; using System.IO; using System.Linq; using System.Text;
using UnityEditor; using UnityEditor.Rendering; using UnityEngine; using UnityEngine.Rendering; using UnityEngine.Rendering.Universal;
using Forge.Lightning;

// Run: Unity -batchmode -projectPath <project> -executeMethod LightningCheck.Run -logFile -   (don't pass -nographics or -quit)
public static class LightningCheck
{
    static readonly StringBuilder log = new StringBuilder(); static int failed;
    static void Is(bool ok, string what) { log.AppendLine((ok ? "ok    " : "FAIL  ") + what); if (!ok) failed++; }

    public static void Run()
    {
        try { Shape(); Draw(); } catch (Exception e) { failed++; log.AppendLine("FAIL  " + e); }
        Directory.CreateDirectory("Proof"); File.WriteAllText("Proof/result.txt", log.ToString()); Debug.Log(log);
        EditorApplication.Exit(failed == 0 ? 0 : 1);
    }

    static void Shape()
    {
        Vector3 from = new Vector3(8, 120, 60), to = new Vector3(0, 0, 40);
        string Key(uint s) => string.Join(";", BoltShape.Build(s, from, to).Select(x => x.a.ToString("R") + x.b.ToString("R") + x.radiusA));
        Is(Key(7) == Key(7), "same seed, same bolt");
        Is(Key(7) != Key(8), "another seed, another bolt");
        int most = 0, branched = 0, below = 0, open = 0, bad = 0;
        for (uint s = 0; s < 500; s++)
        {
            var b = BoltShape.Build(s, from, to);
            most = Mathf.Max(most, b.Count);
            var trunk = b.Where(x => x.level == 0).ToList();
            if (trunk[0].a != from || trunk[trunk.Count - 1].b != to) open++;
            for (int i = 1; i < trunk.Count; i++) if (trunk[i].a != trunk[i - 1].b) open++;
            if (b.Any(x => x.level > 0)) branched++;
            if (b.Any(x => x.b.y < to.y - 1f)) below++;
            if (b.Any(x => float.IsNaN(x.a.x + x.b.x + x.radiusA) || x.radiusA < 0)) bad++;
        }
        Is(open == 0, "500 seeds: the main channel is unbroken and ends on the target");
        Is(branched == 500, "500 seeds: every bolt has side branches (" + branched + ")");
        Is(below == 0, "500 seeds: nothing goes below the target (" + below + " did)");
        Is(bad == 0, "500 seeds: no broken numbers");
        Is(most <= 1500, "500 seeds: at most 1,500 segments (most was " + most + ")");
        Is(BoltShape.Build(1, to, to).Count == 0, "a zero-length strike draws nothing");
        BoltShape.Build(1, to, to + Vector3.right * 30); Is(true, "a sideways strike does not hang");
        var clock = System.Diagnostics.Stopwatch.StartNew();
        for (uint s = 0; s < 200; s++) BoltShape.Build(s, from, to);
        log.AppendLine("      " + (clock.Elapsed.TotalMilliseconds / 200).ToString("0.00") + " ms to build one bolt in the Editor");
        Is(StrikeCurve.Channel(0.05f) == 0 && StrikeCurve.Channel(StrikeCurve.Leader) == 1 && StrikeCurve.Channel(2) == 0, "dark, then full, then dark");
        int rises = 0; float last = 0; bool up = false;
        for (float t = 0; t < 1; t += 1 / 240f) { float v = StrikeCurve.Channel(t, true); if (v > last + 1e-6f && !up) { rises++; up = true; } if (v < last - 1e-6f) up = false; last = v; }
        Is(rises == 1, "gentle mode rises once and never flickers");
    }

    static void Draw()
    {
        var pipe = UniversalRenderPipelineAsset.Create(ScriptableObject.CreateInstance<UniversalRendererData>());
        AssetDatabase.CreateAsset(pipe, "Assets/Pipe.asset");
        pipe.supportsHDR = true; GraphicsSettings.defaultRenderPipeline = pipe; QualitySettings.renderPipeline = pipe;
        var shader = Shader.Find("Forge/Bolt");
        Is(shader != null && !ShaderUtil.ShaderHasError(shader), "the shader compiles in the Editor");
        var pass = ShaderUtil.GetShaderData(shader).GetSubshader(0).GetPass(0);
        foreach (var platform in new[] { ShaderCompilerPlatform.GLES3x, ShaderCompilerPlatform.WebGPU })
            foreach (var stage in new[] { ShaderType.Vertex, ShaderType.Fragment })
            {
                var r = pass.CompileVariant(stage, new string[0], platform, BuildTarget.WebGL);
                Is(r.Success, platform + " " + stage + " compiles for the web" + (r.Success ? "" : ": " + string.Join(" ", r.Messages.Select(m => m.message))));
            }
        var cam = new GameObject("Camera") { tag = "MainCamera" }.AddComponent<Camera>();
        cam.transform.position = new Vector3(0, 6, -70); cam.transform.LookAt(new Vector3(0, 45, 40)); cam.clearFlags = CameraClearFlags.SolidColor;
        cam.backgroundColor = new Color(0.015f, 0.02f, 0.045f); cam.fieldOfView = 60; cam.farClipPlane = 1000; cam.allowHDR = true;
        var ground = GameObject.CreatePrimitive(PrimitiveType.Plane); ground.transform.localScale = Vector3.one * 60;
        ground.GetComponent<Renderer>().sharedMaterial = new Material(Shader.Find("Universal Render Pipeline/Lit")) { color = new Color(0.1f, 0.12f, 0.1f) };
        for (int i = 0; i < 14; i++) { var c = GameObject.CreatePrimitive(PrimitiveType.Cube); c.transform.position = new Vector3(i * 11 - 72, 3, 20 + i * 37 % 60); c.transform.localScale = new Vector3(3, 6 + i % 4 * 2, 3); c.GetComponent<Renderer>().sharedMaterial = ground.GetComponent<Renderer>().sharedMaterial; }
        RenderSettings.ambientMode = AmbientMode.Flat; RenderSettings.ambientLight = new Color(0.05f, 0.06f, 0.1f);
        var lamp = new GameObject("Flash").AddComponent<Light>(); lamp.type = LightType.Point; lamp.range = 260;
        var strike = new GameObject("Strike").AddComponent<LightningStrike>();
        strike.GetComponent<MeshRenderer>().sharedMaterial = new Material(shader); strike.flash = lamp; strike.flashIntensity = 9000;
        float[] at = { 0.08f, 0.17f, 0.21f, 0.305f, 0.5f, 0.9f };
        int w = 640, h = 360; var sheet = new Texture2D(w * 3, h * 2, TextureFormat.RGB24, false); var peak = new float[6]; byte[] first = null;
        strike.Strike(7, new Vector3(8, 120, 60), new Vector3(0, 0, 40));
        Shot(cam, w, h);
        for (int i = 0; i < at.Length; i++)
        {
            strike.Show(at[i]); var tex = Shot(cam, w, h); var px = tex.GetPixels();
            peak[i] = px.Average(p => p.maxColorComponent); sheet.SetPixels(i % 3 * w, (1 - i / 3) * h, w, h, px);
            if (i == 1) first = tex.GetRawTextureData();
        }
        Directory.CreateDirectory("Proof"); File.WriteAllBytes("Proof/sheet.png", sheet.EncodeToPNG());
        log.AppendLine("      mean brightness: " + string.Join(", ", peak.Select(p => p.ToString("0.000"))));
        Is(peak[1] > peak[5] * 1.3f && peak[1] > peak[2], "the main stroke is the brightest picture");
        Is(peak[3] > peak[4], "the second stroke shows");
        strike.Strike(7, new Vector3(8, 120, 60), new Vector3(0, 0, 40)); strike.Show(at[1]);
        Is(Shot(cam, w, h).GetRawTextureData().SequenceEqual(first), "the same strike draws the same picture");
        strike.Strike(7, new Vector3(8, 120, 60), new Vector3(0, 0, 40), 5); Is(!strike.Playing && strike.Level == 0, "a strike heard about too late is skipped");
    }
    static Texture2D Shot(Camera cam, int w, int h)
    {
        var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB); var req = new UniversalRenderPipeline.SingleCameraRequest { destination = rt };
        RenderPipeline.SubmitRenderRequest(cam, req);
        RenderTexture.active = rt; var t = new Texture2D(w, h, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, w, h), 0, 0); t.Apply(); RenderTexture.active = null; return t;
    }
}
