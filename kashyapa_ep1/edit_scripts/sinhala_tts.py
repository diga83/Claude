import json, numpy as np, onnxruntime as ort, wave, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sinh_romanizer import sinhala_to_roman
M="/tmp/claude-0/s/469972092056/scratchpad/voices/models/"
_s={}
def sess(v):
    if v not in _s:
        c=json.load(open(M+v+".json"))["characters"]
        vocab=[c["pad"]]+list(c["punctuations"])+list(c["characters"])+[c["blank"]]
        _s[v]=(ort.InferenceSession(M+v+".onnx"), {ch:i for i,ch in enumerate(vocab)}, len(vocab)-1)
    return _s[v]
def tts(v, text, length=1.0, noise=0.667, noise_dp=0.8, seed=1):
    s,c2i,blank=sess(v)
    rom=sinhala_to_roman(text).lower().replace("…"," ").strip()
    ids=[c2i[ch] for ch in rom if ch in c2i]
    x=[blank]
    for i in ids: x+=[i,blank]
    x=np.array([x],dtype=np.int64); rng=np.random.default_rng(seed)
    for frames in (x.shape[1]*12, x.shape[1]*40):
        try:
            w=s.run(None,{"x":x,"x_lengths":np.array([x.shape[1]],dtype=np.int64),
                "sdp_noise":rng.standard_normal((1,2,x.shape[1])).astype(np.float32),
                "z_noise":rng.standard_normal((1,192,frames)).astype(np.float32),
                "noise_scale":np.array(noise,dtype=np.float32),"noise_scale_dp":np.array(noise_dp,dtype=np.float32),"length_scale":np.array(length,dtype=np.float32)})[0]
            return rom, w.reshape(-1)
        except Exception as e: err=e
    raise err
def save(path,w,sr=22050):
    f=wave.open(path,"wb"); f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr)
    f.writeframes((np.clip(w,-1,1)*32767).astype(np.int16).tobytes()); f.close()
