import re,json
s,T=json.load(open('../voice/chars.json'))
D={'1984年':'一九八四年','1128年':'一一二八年','1642年':'一六四二年','1662年':'一六六二年','1841年':'一八四一年','2021年':'二零二一年','1049年':'一零四九年','公元前225年':'公元前二二五年'}
cl=lambda x:re.sub(r'[^\u4e00-\u9fff0-9]','',x)
ref=open('../开封城摞城_文稿.txt').read()
def n(x):
    for a,b in sorted(D.items(),key=lambda k:-len(k[0])): x=x.replace(a,b)
    return cl(x)
R=n(ref);pos=0;out=[]
for l in open('subs.txt'):
    z,e=l.rstrip('\n').split('|');k=n(z);assert R[pos:pos+len(k)]==k,(z,R[pos:pos+len(k)])
    out.append([T[pos],0,z,e,T[pos+len(k)-1]]);pos+=len(k)
assert pos==len(R),(pos,len(R))
for i,o in enumerate(out):
    nx=out[i+1][0] if i+1<len(out) else 383.0
    o[0]=max(0,o[0]-.08);o[1]=min(nx-.08,o[4]+.9)
json.dump(out,open('subs.json','w'),ensure_ascii=False);print(len(out),max(len(o[2]) for o in out),min(o[1]-o[0] for o in out))
