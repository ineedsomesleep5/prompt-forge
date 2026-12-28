r"""LILIES world (4), frames 931-1200, plates 901-930 -> worlds\lilies\lilies.blend (build.py, from pub\) or lilies_dev.blend (build_dev.py). Run through the queue.
The scene itself is ll_scene.py. The dev build runs it statement by statement and goes on after an error, so one turn shows every mistake; the published build stops at the first."""
import ast, os, sys, traceback
HERE_ = os.path.dirname(os.path.abspath(__file__)); LL_PUB = os.path.basename(__file__) == "build.py"; SRC = os.path.join(HERE_, "pub", "ll_scene.py") if LL_PUB else os.path.join(HERE_, "ll_scene.py")
G_ = {"__file__": os.path.abspath(__file__), "__name__": "ll_scene", "LL_PUB": LL_PUB}; bad = 0
for st in ast.parse(open(SRC, encoding="utf-8").read()).body:
    try: exec(compile(ast.Module([st], []), SRC, "exec"), G_)
    except Exception:
        bad += 1; print("LL ERROR in statement at line %d" % st.lineno); traceback.print_exc(); sys.stderr.flush(); sys.stdout.flush()
        if LL_PUB: raise SystemExit(1)
print("LL statements failed: %d" % bad, flush=True)
