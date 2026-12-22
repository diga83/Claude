"""narrate.py <film dir> <voice> : Kokoro narration (local, free) -> data/narration.wav, data/lines.json, data/words.json"""
import sys, json, re, os, numpy as np
from scipy.io import wavfile; from kokoro_onnx import Kokoro
P, voice = sys.argv[1], sys.argv[2]; V = os.environ['KOKORO_DIR']; S = json.load(open(P+'/script.json')); SR = 24000
K = Kokoro(V+'/kokoro-v1.0.onnx', V+'/voices-v1.0.bin'); out = [np.zeros(int(S['lead']*SR))]; t = S['lead']; L = []
for i, l in enumerate(S['lines']):
    s = l['text']
    for a, b in S['say'].items(): s = s.replace(a, b)
    x = np.asarray(K.create(s, voice=voice, speed=S['speed'], lang='en-gb' if voice[0] == 'b' else 'en-us')[0], float)
    q = np.where(abs(x) > .008)[0]; x = x[max(0, q[0]-240):q[-1]+900]; d = len(x)/SR
    L.append(dict(i=i, text=l['text'], start=round(t, 3), end=round(t+d, 3))); g = np.zeros(int(l['gap']*SR)); out += [x, g]; t += d + len(g)/SR
y = np.concatenate(out + [np.zeros(int(S['outro']*SR))]); y *= .9/abs(y).max(); tag = '' if len(sys.argv) < 4 else '_'+voice
wavfile.write(f'{P}/data/narration{tag}.wav', SR, (y*32767).astype(np.int16)); json.dump(dict(duration=len(y)/SR, lines=L), open(f'{P}/data/lines{tag}.json', 'w'), indent=1); print(voice, round(len(y)/SR, 2))
if not tag:
    from faster_whisper import WhisperModel; from difflib import SequenceMatcher; import subprocess
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', P+'/data/narration.wav', '-ar', '16000', '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout
    H = [(w.word, w.start, w.end) for s in WhisperModel('small.en', device='cpu', compute_type='int8').transcribe(np.frombuffer(raw, np.float32), word_timestamps=True)[0] for w in s.words]
    n = lambda w: re.sub('[^a-z]', '', w.lower()); W = []
    print(' '.join(h[0].strip() for h in H))
    for l in L:
        ws = l['text'].split(); h = [x for x in H if l['start']-.15 < (x[1]+x[2])/2 < l['end']+.15]; T = [None]*len(ws)
        for b in SequenceMatcher(None, [n(w) for w in ws], [n(x[0]) for x in h], autojunk=False).get_matching_blocks():
            for k in range(b.size): T[b.a+k] = [h[b.b+k][1], h[b.b+k][2]]
        j = 0
        while j < len(ws):
            if T[j]: j += 1; continue
            e = j
            while e < len(ws) and not T[e]: e += 1
            a = T[j-1][1] if j else l['start']; z = T[e][0] if e < len(ws) else l['end']; c = [len(ws[q])+2 for q in range(j, e)]
            for q in range(j, e): d = max(.05, z-a)*c[q-j]/sum(c); T[q] = [a, a+d]; a += d
            j = e
        W += [dict(w=w, line=l['i'], s=round(max(l['start'], a), 3), e=round(b, 3)) for w, (a, b) in zip(ws, T)]
    json.dump(W, open(P+'/data/words.json', 'w'), indent=0); [print(x) for x in L]
