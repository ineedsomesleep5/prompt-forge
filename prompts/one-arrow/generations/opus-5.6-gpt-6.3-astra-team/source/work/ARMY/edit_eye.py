p='work/ARMY/parts.py'; s=open(p,encoding='utf8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
i=s.index("    from scipy.interpolate import LinearNDInterpolator\n"); j=s.index("Re = .0121;",i)
s=s[:i]+'''    tr_ = BV[BT]; tr_ = tr_[(tr_[..., 1].max(1) < -.085) & (np.abs(tr_[..., 2] - EZ).min(1) < .05)]; A0, B0, C0 = tr_[:, 0], tr_[:, 1], tr_[:, 2]; den = (B0[:, 2] - C0[:, 2]) * (A0[:, 0] - C0[:, 0]) + (C0[:, 0] - B0[:, 0]) * (A0[:, 2] - C0[:, 2]); den = np.where(np.abs(den) < 1e-12, 1e-12, den)
    def fy(x, z):
        """front surface of the face (smallest y)"""
        x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); out = np.full(x.shape, np.nan)
        for q_ in np.ndindex(x.shape): u_ = ((B0[:, 2] - C0[:, 2]) * (x[q_] - C0[:, 0]) + (C0[:, 0] - B0[:, 0]) * (z[q_] - C0[:, 2])) / den; v_ = ((C0[:, 2] - A0[:, 2]) * (x[q_] - C0[:, 0]) + (A0[:, 0] - C0[:, 0]) * (z[q_] - C0[:, 2])) / den; h_ = (u_ >= -1e-6) & (v_ >= -1e-6) & (u_ + v_ <= 1 + 1e-6); out[q_] = (u_ * A0[:, 1] + v_ * B0[:, 1] + (1 - u_ - v_) * C0[:, 1])[h_].min() if h_.any() else np.nan
        return out
    '''+s[j:]
open(p,'w',encoding='utf8').write(s)
p='work/ARMY/soldier.py'; s=open(p,encoding='utf8').read()
rep('o["flap"] = u() < .72;','o["flap"] = u() < (.25 if seed % 5 in (3, 4) else .50);')
open(p,'w',encoding='utf8').write(s)
p='work/ARMY/props.py'; s=open(p,encoding='utf8').read()
rep("u_ = .030 + a * (1 + tri) * amp; w_ = (Y / W - .5) * .085 * amp","u_ = .030 + a * (1 + tri) * amp * 1.7; w_ = (Y / W - .5) * (.16 if W > .35 else .09) * amp")
rep("[[.034 * k * q_ * math.cos(b), .020 * k + .052 * k * q_ * math.sin(b),","[[.030 * k * q_ * math.cos(b), .030 * k + .040 * k * q_ * math.sin(b),")
open(p,'w',encoding='utf8').write(s)
