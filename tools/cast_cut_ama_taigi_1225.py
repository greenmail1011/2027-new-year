import sys,json;sys.path.insert(0,'/tmp')
from asr import *
V='/home/claude/2027-new-year/voice/';f='/mnt/user-data/uploads/新春團拜/音樂/角色配音_阿嬤_1222/原檔_台語五句_1225.mp3'
x=pcm(f);print('長度',round(len(x)/16000,2))
def cut(a,b):   # 兩句之間最靜的點
    n=320;s=x[int(a*16000):int(b*16000)];e=[(s[k:k+n]**2).mean() for k in range(0,len(s)-n,80)];m=min(e);z=[k for k,v in enumerate(e) if v<=m*3+1e-9];return a+(z[len(z)//2]*80+n/2)/16000
C=[0]+[cut(a,b) for a,b in((3.95,5.25),(7.8,8.5),(12.4,13.2),(18.0,18.9),(24.2,25.0))]+[len(x)/16000]
print('切點',[round(c,2) for c in C])
def lufs(p):return float([l for l in subprocess.run(['ffmpeg','-hide_banner','-i',p,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr.split('\n') if l.strip().startswith('I:')][-1].split()[1])
old={o:lufs(V+f'ama/{o}.mp3') for o in('02','05','07','11','31')};print('舊音量',old)
g=-16-lufs(f)
for i,o in enumerate(('02','05','07','11','31','07b')):
    p,b=C[i],C[i+1];y=x[int(p*16000):int(b*16000)];n=160;e=np.array([np.sqrt((y[q:q+n]**2).mean()) for q in range(0,len(y)-n,n)]);on=np.where(e>e.max()*.02)[0]
    a2=p+max(0,on[0]/100-.06);b2=min(b,p+on[-1]/100+.16);D=b2-a2;t=V+f'ama/{o}.mp3'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{a2:.3f}','-t',f'{D:.3f}','-i',f,'-af',f'afade=t=in:d=0.02,afade=t=out:st={D-.06:.3f}:d=0.06,volume={g:.2f}dB,alimiter=limit=0.89:level=false','-ac','1','-ar','44100','-b:a','96k',t],check=True)
    print(o,round(D,2),lufs(t),rec(pcm(t)).text)
p=V+'cast.json';s=open(p,encoding='utf-8').read()
for o in old:
    assert s.count(f'ama/{o}.mp3?v=1')==1;s=s.replace(f'ama/{o}.mp3?v=1',f'ama/{o}.mp3?v=2')
json.loads(s);open(p,'w',encoding='utf-8').write(s)
