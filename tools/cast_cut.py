"""把 ElevenLabs 一次念完的長音檔，依字時間表切成一句一檔，並更新 voice/cast.json
用法：python3 tools/cast_cut.py 角色 資料夾 音檔.mp3 狀態.json 台詞.txt（一行一句，須與投影頁字幕完全相同、順序同音檔）"""
import sys,json,subprocess,os,numpy as np
who,d,f,js,txt=sys.argv[1:6]
L=[l.strip() for l in open(txt,encoding='utf-8') if l.strip()]
W=json.load(open(js))['media'][0]['words'];end=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
P=json.load(open(js))['media'][0]['prompt'];strip=lambda s:''.join(c for c in s if not c.isspace())
ch=[];inb=False   # 依提示稿的段落（空行）分句，略過 [語氣標記]
for w in W:
    for c in w['text']:
        if c=='[':inb=True
        if not inb and not c.isspace():ch.append((c,w['start'],w['end']))
        if c==']':inb=False
import re
paras=[strip(re.sub(r'\[[^\]]*\]','',p)) for p in P.split('\n\n')];assert len(paras)==len(L),(len(paras),len(L))
seg=[];i=0
for p in paras:
    assert ''.join(c for c,_,_ in ch[i:i+len(p)])==p,p
    seg.append((ch[i][1],ch[i+len(p)-1][1]));i+=len(p)
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
def quiet(a,b):
    s=x[int(a*16000):int(b*16000)];n=640
    if len(s)<n*2:return (a+b)/2
    e=[(s[k:k+n]**2).mean() for k in range(0,len(s)-n,80)];m=min(e);z=[k for k,v in enumerate(e) if v<=m*3+1e-9];return a+(z[len(z)//2]*80+n/2)/16000
cut=[0]+[quiet(seg[k][1]+.12,seg[k+1][0]+.05) for k in range(len(seg)-1)]+[end]
I=[l for l in subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr.split('\n') if l.strip().startswith('I:')][-1]
g=-16-float(I.split()[1]);root=os.path.join(os.path.dirname(__file__),'..','voice');os.makedirs(f'{root}/{d}',exist_ok=True);man={}
for k,t in enumerate(L):
    a,b=cut[k],cut[k+1];D=b-a
    y=x[int(a*16000):int(b*16000)];n=160;e=np.array([np.sqrt((y[q:q+n]**2).mean()) for q in range(0,len(y)-n,n)]);on=np.where(e>e.max()*.02)[0]
    a2=a+max(0,on[0]/100-.06);b2=min(b,a+on[-1]/100+.16);D=b2-a2
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{a2:.3f}','-t',f'{D:.3f}','-i',f,'-af',f'afade=t=in:d=0.02,afade=t=out:st={D-.06:.3f}:d=0.06,volume={g:.2f}dB,alimiter=limit=0.89:level=false','-ac','1','-ar','44100','-b:a','96k',f'{root}/{d}/{k+1:02d}.mp3'],check=True)
    man[t]=f'{d}/{k+1:02d}.mp3?v=1'
j=json.load(open(f'{root}/cast.json',encoding='utf-8'));j[who]=man
O=['阿嬤','阿誠','麗玲','小寶','妞妞','春嬌'];json.dump({k:j[k] for k in sorted(j,key=lambda k:O.index(k) if k in O else 99)},open(f'{root}/cast.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
