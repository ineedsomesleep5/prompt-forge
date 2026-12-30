"""core/film.py with ARMY's next modules instead of the live ones (same arguments). Always run it as:  tools/q.py scene -- --python work/ARMY/f.py -- ...   (same slots as film.py)"""
import sys; sys.path[:0] = ['core']; import film; from common import P
film.FILE["army"] = P("work/ARMY/army_next.py"); film.FILE["B3"] = P("work/ARMY/B3_next.py")
if __name__ == "__main__": film.main()
