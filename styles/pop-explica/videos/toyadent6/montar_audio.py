"""Junta audio_src/1_intro + 2_radio + 3_body em narracao.mp3 e grava partes.json (inícios em s)."""
import os, json, av, numpy as np
V = os.path.dirname(os.path.abspath(__file__)); SR = 48000
GAPS = {"2_body": 0.12}      # o grito corta a fala quase sem pausa

CUT = {"1_intro": 2.52}       # o intro tem respiro no fim: corta logo depois do "dente?"

def trim(x, th=0.02, pad=0.04):
    """Tira o silêncio das pontas (fica `pad` s de folga)."""
    a = np.abs(x).max(0); i = np.nonzero(a > th * a.max())[0]
    return x[:, max(0, i[0] - int(pad * SR)):i[-1] + int(pad * SR)]

def load(p):
    c = av.open(p); rs = av.AudioResampler(format="fltp", layout="stereo", rate=SR)
    a = [o.to_ndarray() for f in c.decode(audio=0) for o in rs.resample(f)] + [o.to_ndarray() for o in rs.resample(None)]
    c.close(); return np.concatenate(a, 1)

parts, out, t = {}, [], 0.0
for name in ("1_intro", "2_body"):
    x = trim(load(os.path.join(V, "audio_src", name + ".mp3")))
    if name in CUT: x = x[:, :int(CUT[name] * SR)]
    g = np.zeros((2, int(GAPS.get(name, 0) * SR)), np.float32); out += [g, x]
    t += g.shape[1] / SR; parts[name[2:]] = round(t, 3); t += x.shape[1] / SR
parts["fim"] = round(t, 3)
y = np.concatenate(out, 1).astype(np.float32)
c = av.open(os.path.join(V, "narracao.mp3"), "w"); s = c.add_stream("mp3", rate=SR); s.layout = "stereo"
for i in range(0, y.shape[1], 1152 * 50):
    f = av.AudioFrame.from_ndarray(np.ascontiguousarray(y[:, i:i + 1152 * 50]), format="fltp", layout="stereo"); f.sample_rate = SR
    for p in s.encode(f): c.mux(p)
for p in s.encode(None): c.mux(p)
c.close(); json.dump(parts, open(os.path.join(V, "partes.json"), "w"), indent=1); print(parts)
