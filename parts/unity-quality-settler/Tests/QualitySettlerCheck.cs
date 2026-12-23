using System;
using Forge;

static class QualitySettlerCheck
{
    static int failed;
    static void Is(bool ok, string what) { Console.WriteLine((ok ? "ok    " : "FAIL  ") + what); if (!ok) failed++; }
    static QualitySettler Run(int start, int levels, Func<int, (float frame, float gpu)> machine, int frames = 600)
    {
        var s = new QualitySettler(start, levels);
        for (int i = 0; i < frames; i++) { var m = machine(s.Level); s.Add(m.frame, true, m.gpu); }
        return s;
    }
    static int Main()
    {
        var a = Run(3, 4, l => (l >= 2 ? 40 : 16.7f, 0));
        Is(a.Level == 1 && a.Settled, "a slow machine comes down and settles");
        var b = Run(1, 4, l => (16.7f, 0));
        Is(b.Level == 1 && b.Settled, "without GPU time it never climbs");
        var c = Run(1, 4, l => (16.7f, 2 + l));
        Is(c.Level == 3 && c.Settled, "a fast card climbs to the top");
        var d = Run(0, 4, l => (16.7f, l >= 2 ? 14 : 4));
        Is(d.Level == 1 && d.Settled, "it climbs, finds a level too dear, returns and stays");
        var e = new QualitySettler(2, 3);
        for (int i = 0; i < 30; i++) e.Add(i % 10 == 0 ? 60 : 16.7f, true);
        Is(e.Level == 2, "single hitches do not lower the level");
        var f = new QualitySettler(2, 3);
        for (int i = 0; i < 300; i++) f.Add(100, false);
        Is(f.Level == 2 && !f.Settled, "a hidden window is ignored");
        Is(Run(0, 1, l => (90, 0)).Settled, "the lowest level is accepted, however slow");
        return failed;
    }
}
