import sys,json,os;sys.path.insert(0,'/tmp')
from asr import *
V='/home/claude/2027-new-year/voice'
U='/mnt/user-data/uploads/新春團拜/音樂/角色配音_%s_1222/原檔_A.mp3'
def low(x,a,b):
    n=320;s=x[int(a*16000):int(b*16000)];e=[(s[k:k+n]**2).mean() for k in range(0,len(s)-n,80)];m=min(e);z=[k for k,v in enumerate(e) if v<=m*3+1e-9];return a+(z[len(z)//2]*80+n/2)/16000
Y='過年囉！';Q='切小塊一點！'
T={
'麗玲':('ling',[('好啦，蘿蔔腿先生，來，盒子排好。媽這是在結善緣。',5.6),('明叔公一盒、佛堂一大盒……咦？',10.25),('媽，春嬌姐今年怎麼沒來拿？',13.1),('護腕？手扭到了？',15.2),('好，我拿提袋。阿誠，蒸籠你搬。',18.4),('春嬌姐！',19.5),('手怎麼了？',20.6),('好！',(20.95,21.9)),('春嬌姐，妳的手今天只准做一件事——動嘴巴，負責教。',27.2),('長輩的年菜，我跟媽來煮。',29.55),('六個便當，送六戶，你負責。',32.3),('春嬌姐，姐夫知道妳手受傷嗎？',35.45),('傳個訊息給他吧，照實講就好。',38.25),('回了？',39.15),(Y,None)]),
'春嬌':('chun',[('來了來了——壇主？怎麼全家都來了！',2.8),('哎呀，歹勢歹勢……',4.53),('沒事沒事，搬回收閃到一下而已。',7.35),('巷子裡的長輩。明叔、阿桃姨……孩子都在外地。',12.4),('除夕前，我想幫他們一人準備一份年菜。',15.8),('本來都算好了。結果手扭到，菜刀都拿不穩。',20.55),('我先生年前跑貨運，天天半夜才回來，婆婆又交代年夜飯要十二道菜……',26.65),('我也不是要誰謝謝我……只是有時候覺得，我做這些，好像都沒有人看見。',32.75),('這種小事……你們都記得。',35.3),('他那麼累，我不想讓他煩。',37.7),('「老婆，妳手受傷怎麼沒跟我說？',40.43),('今晚回去，我們一起想辦法。媽那邊我來說。」',43.85),('明年換我手好了，我去你們家幫忙做蘿蔔糕。',47.13),('多謝壇主！',(47.9,48.7)),(Y,None)]),
'小寶':('bao',[('阿嬤～蘿蔔糕還要蒸多久？我的肚子在打鼓了！',4.92),('「吹」粿不能講話……妹！阿嬤說要用「吹」的！',8.68),('呼～呼～呼～',10.82),('阿嬤，那妳可不可以……切小塊一點給道親嗎？',14.92),('這樣邊邊就比較多啊！',16.69),('像護膝，可是綁在手上。',18.85),('阿嬤，那盒寫什麼？',20.58),('阿姨還幫我撿過滾到水溝邊的球！',23.21),('那我們呢？',24.05),('那我……負責貼！',25.78),('這樣邊邊才會比較多！',27.62),(Q,29.25),(Y,None)]),
'妞妞':('niu',[('真的喔？那我也來！',1.85),('呼～呼～呼～',4.4),('為什麼？',5.45),('我昨天有看到春嬌阿姨！',7.43),('她在巷口掃地，手上綁著一個黑黑的東西。',11.2),('阿嬤，那誰幫明叔公送便當？',14.6),('阿姨，這些便當要給誰？',17.3),('阿姨每天早上，都在巷口掃落葉。',20.62),('我寫！',21.48),(Q,23.1),(Y,None)])}
cast=json.load(open(V+'/cast.json',encoding='utf-8'));ex={Q:[],Y:[]}
for w,(d,R_) in T.items():
    f=U%w;x=pcm(f);os.makedirs(f'{V}/{d}',exist_ok=True)
    I=[l for l in subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr.split('\n') if l.strip().startswith('I:')][-1]
    g=-16-float(I.split()[1]);p=0;man={}
    for k,(t,c) in enumerate(R_):
        if isinstance(c,tuple):c=low(x,*c);print(w,t,'切點',round(c,2))
        b=c or len(x)/16000;y=x[int(p*16000):int(b*16000)];n=160;e=np.array([np.sqrt((y[q:q+n]**2).mean()) for q in range(0,len(y)-n,n)]);on=np.where(e>e.max()*.02)[0]
        a2=p+max(0,on[0]/100-.06);b2=min(b,p+on[-1]/100+.16);D=b2-a2
        o=f'/tmp/x_{d}_{len(ex[t])}{"q" if t==Q else "y"}.wav' if t in ex else f'{V}/{d}/{k+1:02d}.mp3'
        subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{a2:.3f}','-t',f'{D:.3f}','-i',f,'-af',f'afade=t=in:d=0.02,afade=t=out:st={D-.06:.3f}:d=0.06,volume={g:.2f}dB,alimiter=limit=0.89:level=false','-ac','1','-ar','44100']+(['-b:a','96k'] if o.endswith('3') else [])+[o],check=True)
        if t in ex:ex[t].append(o)
        else:man[t]=f'{d}/{k+1:02d}.mp3?v=1'
        p=b
    cast[w]=man
print({k:[(o,round(len(pcm(o))/16000,2)) for o in v] for k,v in ex.items()})
os.makedirs(V+'/all',exist_ok=True)
for t,who,o in ((Q,'小寶、妞妞','qie'),(Y,'全體','guonian')):
    v=ex[t];subprocess.run(['ffmpeg','-v','error','-y']+sum([['-i',i] for i in v],[])+['-filter_complex',''.join(f'[{i}]adelay={i*35}[a{i}];' for i in range(len(v)))+''.join(f'[a{i}]' for i in range(len(v)))+f'amix=inputs={len(v)}:normalize=0,volume={-3 if len(v)<3 else -5}dB,alimiter=limit=0.89:level=false','-ac','1','-ar','44100','-b:a','96k',f'{V}/all/{o}.mp3'],check=True)
    cast[who]={t:f'all/{o}.mp3?v=1'}
O=['阿嬤','阿誠','麗玲','小寶','妞妞','春嬌','小寶、妞妞','全體']
json.dump({k:cast[k] for k in O},open(V+'/cast.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
