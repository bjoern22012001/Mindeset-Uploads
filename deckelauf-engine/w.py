from faster_whisper import WhisperModel
import json,glob,subprocess,numpy as np
def A(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32)
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2); W={}
for f in sorted(glob.glob('*.mp3')):
    s,i=m.transcribe(A(f),language='de',word_timestamps=True,beam_size=3,initial_prompt="Zapfpistole, Klack, Sprit, Membran, Venturi, Aktivkohlefilter, Richard Corson.")
    w=[(round(x.start,2),round(x.end,2),x.word.strip()) for g in s for x in g.words]; W[f[:2]]=w
    # Ausgabe satzweise
    out=[];cur=[];
    for a,b,t in w:
        cur.append((a,b,t))
        if t[-1] in '.?!:': out.append(f"{cur[0][0]:.1f} {' '.join(c[2] for c in cur)}");cur=[]
    if cur: out.append(f"{cur[0][0]:.1f} {' '.join(c[2] for c in cur)}")
    print('##',f,round(i.duration,1));print('\n'.join(out),flush=True)
json.dump(W,open('../words.json','w'),ensure_ascii=False)
