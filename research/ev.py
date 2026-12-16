import pickle,collections,html,re,numpy as np
from skills import *
J=pickle.load(open('jobs.pkl','rb'))
print(sorted(collections.Counter((j['date'] or '')[:4] for j in J).items()))
for j in J: j['s']=frozenset().union(*[tag(t) for t in {html.unescape(x).strip().lower() for x in re.split('[,;]',j['tags'])} if t] or [frozenset()])
n=np.array([len(j['s']) for j in J]); print('skills per ad',np.bincount(n)[:12])
miss=collections.Counter()
for j in J:
    for t in set(x.strip().lower() for x in j['tags'].split(',')):
        if not tag(t): miss[t]+=1
print([f'{a}:{b}' for a,b in miss.most_common(160)])
for y in ('2023','2024'): print(y,sum((j['date'] or '')>=y for j in J), collections.Counter(j['role'] for j in J if (j['date'] or '')>=y).most_common())
pickle.dump(J,open('j2.pkl','wb'))
