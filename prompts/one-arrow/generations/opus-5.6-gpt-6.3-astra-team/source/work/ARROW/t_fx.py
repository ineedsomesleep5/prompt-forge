"""runs core/film.py with my draft work/ARROW/arrow_fx_new.py instead of the live core/arrow_fx.py"""
import sys, os, runpy, importlib.util
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(R, 'work', 'ARROW')); sys.path.insert(0, os.path.join(R, 'core')); os.chdir(R)
sp = importlib.util.spec_from_file_location('arrow_fx', os.path.join(R, 'work', 'ARROW', 'arrow_fx_new.py')); m = importlib.util.module_from_spec(sp); sys.modules['arrow_fx'] = m; sp.loader.exec_module(m)
runpy.run_path(os.path.join(R, 'core', 'film.py'), run_name='__main__')
