import json, numpy as np, subprocess, sys, os
S = 44100; A = '/home/claude/wartable-web/assets/sfx/'; dur = [float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'/tmp/film_{k}.mp4'],capture_output=True,text=True).stdout) for k in 'abc']; T = sum(dur); out = np.zeros((int(T*S)+S*3, 2), np.float32); cache = {}
def load(n):
    if n not in cache: b = subprocess.run(['ffmpeg','-v','error','-i',A+n+'.mp3','-f','f32le','-ac','1','-ar',str(S),'-'],capture_output=True).stdout; cache[n] = np.frombuffer(b, np.float32)
    return cache[n]
g = np.random.default_rng(3); n = int(S*.11); grit = g.uniform(-1, 1, n)*np.exp(-np.arange(n)/n*5); k = np.ones(18)/18; grit = np.convolve(grit, k, 'same')-np.convolve(grit, np.ones(90)/90, 'same'); th = np.sin(2*np.pi*np.cumsum(np.linspace(105, 46, n))/S)*np.exp(-np.arange(n)/S/.03); foot = np.float32(grit*.5+th*.35)
for i, p in enumerate('abc'):
    off = sum(dur[:i])
    for t, name, gain, pan, rate in json.load(open(f'/tmp/film_log_{p}.json')):
        if t > dur[i]: continue
        w = foot if name == 'foot' else load(name)
        if rate and abs(rate-1) > .01: w = np.interp(np.arange(0, len(w)-1, rate), np.arange(len(w)), w).astype(np.float32)
        a = int((t+off)*S); w = w[:max(0, len(out)-a)]; g_ = gain*(.55 if name == 'foot' else .8); L = np.cos((pan+1)*np.pi/4)*1.414; R = np.sin((pan+1)*np.pi/4)*1.414; out[a:a+len(w), 0] += w*g_*L; out[a:a+len(w), 1] += w*g_*R
b = subprocess.run(['ffmpeg','-v','error','-i',A+'music.mp3','-f','f32le','-ac','2','-ar',str(S),'-'],capture_output=True).stdout; m = np.frombuffer(b, np.float32).reshape(-1, 2); m = np.tile(m, (int(np.ceil(len(out)/len(m))), 1))[:len(out)]; out += m*.30; out = out[:int(T*S)]; f = np.ones(len(out)); q = int(S*.6); f[-q:] = np.linspace(1, 0, q); out *= f[:, None]; out = np.tanh(out*1.15)*.9
import wave; w = wave.open('/tmp/film.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(S); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close(); open('/tmp/fl.txt','w').write("file '/tmp/film_a.mp4'\nfile '/tmp/film_b.mp4'\nfile '/tmp/film_c.mp4'\n")
subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i','/tmp/fl.txt','-i','/tmp/film.wav','-c:v','libx264','-b:v','4200k','-maxrate','6500k','-bufsize','9000k','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','-shortest','/tmp/wartable_first_person.mp4'], check=True); print(T, os.path.getsize('/tmp/wartable_first_person.mp4')/1e6, 'MB', 'peak', float(np.abs(out).max()))
