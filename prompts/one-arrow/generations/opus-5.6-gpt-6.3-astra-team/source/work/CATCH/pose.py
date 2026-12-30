"""A_CATCH: body poses of A for B7/B8 (pure data + maths).  samurai.POSES gets A_CATCH, A_READY.  Owner: CATCH"""
import sys, os, json, math, copy; sys.path.insert(0, 'core')
import samurai as S; from mathutils import Vector, Matrix
ROOT = S.ROOT; G = json.load(open(os.path.join(ROOT, 'work/CATCH/catch_grip.json')))
_g = S.grip
def grip():
    g = _g(); g['R'] = dict(p=G['wrist'], d=G['forearm_dir']); return g
class mygrip:
    """with mygrip(): the solver uses the catching hand for R"""
    def __enter__(s): S.grip = grip
    def __exit__(s, *a): S.grip = _g
CORNEA = Vector((.034, -.1395, 1.6355))      # front of the left eye, rest space
EYE = Vector((79.90, 0, 1.60))
FIST = 79.735                                # front edge of the index finger at f776
ELB = Vector((0, .42, -.91)).normalized()    # world direction fist -> elbow
A = dict(place=(80.05, .03, 180, 0), pelvis=(0, 0, .845), pelvis_r=(15, 6, 0), spine=(5, 1, 0), chest=(8, 1, 0), head=(-1, 1, 0),
    footR=(.34, -.17, -8, 0), footL=(-.33, .22, 40, 0), kneeR=(1, -.28, 0), kneeL=(.8, .55, 0), hands="grip",
    sword=dict(p=(.26, .33, .74), d=(.60, .22, -.77), e=(.77, .1, .62)), elbowR=(-.3, -.5, -1), elbowL=(-.5, .7, -.6), clav=24)
def shaft_hold(pose, x=FIST, y=0., z=1.60, elb=ELB, pitch=0.):
    """grip frame of the right hand (4x4, pose space) round a shaft that points to +X in the world"""
    Z = Vector((math.cos(pitch), 0, math.sin(pitch))); X = (elb - Z * elb.dot(Z)).normalized(); Y = Z.cross(X)
    W = Matrix.Translation((x, y, z)) @ Matrix((X, Y, Z)).transposed().to_4x4(); return S.place_matrix(pose).inverted() @ W
def cornea(pose, D=None):
    with mygrip(): D = D or S.solve(dict(pose, holdR=Matrix.Identity(4)))
    return S.place_matrix(pose) @ D['head'] @ CORNEA
def fit_eye(pose):
    """move the man so that the left eye is exactly at EYE; ground height comes out as place z"""
    p = copy.deepcopy(pose); c = cornea(p); x, y, h, z = p['place']; d = EYE - c; p['place'] = (x + d.x, y + d.y, h, z + d.z); return p
CATCH = fit_eye(A); CATCH['holdR'] = shaft_hold(CATCH)
S.POSES['A_CATCH'] = CATCH
