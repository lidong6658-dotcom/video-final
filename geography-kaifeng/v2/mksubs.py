import json,re
R,T=json.load(open('chars.json'));cl=lambda x:re.sub(r'[^\u4e00-\u9fff0-9]','',x);pos=0;o=[]
for l in open('subs.txt'):
    z,e=l.rstrip('\n').split('|');k=cl(z);assert R[pos:pos+len(k)]==k,(z,R[pos:pos+len(k)]);o.append([T[pos],0,z,e,T[pos+len(k)-1]]);pos+=len(k)
assert pos==len(R),(pos,len(R))
for i,s in enumerate(o):
    nx=o[i+1][0] if i+1<len(o) else 357.;s[0]=max(0,s[0]-.06);s[1]=min(nx-.06,s[4]+.8)
for z in('河，是怎么跑到城市头顶上的','它是怎么把城埋掉的','那么，人为什么不搬走'):
    for s in o:
        if s[2]==z:s[2]+='？'
for s in o:
    if s[2].startswith('清明上河图'):s[2]='《清明上河图》里的那个世界'
    s[2]=s[2].replace('一一二八年','1128年').replace('一六四二年','1642年').replace('一八四一年','1841年').replace('一八五五年','1855年')
json.dump(o,open('subs.json','w'),ensure_ascii=False);print(len(o),max(len(s[2]) for s in o),max(len(s[3]) for s in o))
