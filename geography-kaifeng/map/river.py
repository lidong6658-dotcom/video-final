import json,numpy as np
d=json.load(open('/home/claude/map/riv.json'));S=[]
for f in d['features']:
    if f['properties']['name']=='Huang' and f['geometry']:
        for c in f['geometry']['coordinates']:S.append([tuple(x[:2]) for x in c])
S=[s for s in S if max(x[0] for x in s)>96 and 32<s[0][1]<42]
for s in S:print(len(s),[round(v,2) for v in s[0]+s[-1]])
