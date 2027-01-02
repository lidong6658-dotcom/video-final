import sherpa_onnx,soundfile as sf,numpy as np,re,json,difflib
d='/home/claude/voice/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17/'
r=sherpa_onnx.OfflineRecognizer.from_sense_voice(model=d+'model.int8.onnx',tokens=d+'tokens.txt',num_threads=2,use_itn=False,language='zh')
x,sr=sf.read('v16.wav',dtype='float32');hop=160;e=np.array([np.sqrt(np.mean(x[i:i+hop]**2)) for i in range(0,len(x)-hop,hop)]);es=np.convolve(e,np.ones(15)/15,'same')
cuts=[0];n=len(es)
while cuts[-1]+2200<n:
    a=cuts[-1]+1200;b=cuts[-1]+2200;cuts.append(a+int(np.argmin(es[a:b])))
cuts.append(n);toks=[]
for a,b in zip(cuts,cuts[1:]):
    s=r.create_stream();s.accept_waveform(sr,x[a*hop:b*hop]);r.decode_stream(s)
    for t,ts in zip(s.result.tokens,s.result.timestamps):toks.append((t,a*hop/sr+ts))
clean=lambda s:re.sub(r'[^\u4e00-\u9fff0-9]','',s)
hyp=''.join(clean(t) for t,_ in toks);tm=[ts for t,ts in toks for c in clean(t)]
ref=open('/home/claude/开封_地理版文稿.txt').read()
for a,b in {'1128':'一一二八','1642':'一六四二','1841':'一八四一','1855':'一八五五'}.items():ref=ref.replace(a,b)
R=clean(ref);print(len(R),len(hyp));sm=difflib.SequenceMatcher(None,R,hyp,autojunk=False);print(sm.ratio());m={}
for o,i1,i2,j1,j2 in sm.get_opcodes():
    if o!='equal':print(f"{tm[min(j1,len(tm)-1)]:.1f}s {o} 稿[{R[max(0,i1-4):i1]}<{R[i1:i2]}>{R[i2:i2+3]}] 听[{hyp[j1:j2]}]")
    else:
        for k in range(i2-i1):m[i1+k]=tm[j1+k]
ks=sorted(m);T=np.interp(range(len(R)),ks,[m[k] for k in ks])
pos=0;out=[]
for c in re.findall(r'[^，。？：、\n《》]+[，。？：、》]*',ref):
    k=len(clean(c))
    if k:out.append((round(float(T[pos]),2),c.strip()));pos+=k
json.dump(out,open('cl.json','w'),ensure_ascii=False)
print('\n'.join(f'{a}\t{b}' for a,b in out))
