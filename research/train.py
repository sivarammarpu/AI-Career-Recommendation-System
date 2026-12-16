import pickle,collections,re,json,numpy as np,warnings; warnings.filterwarnings('ignore')
from skills import *
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import BernoulliNB,MultinomialNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupShuffleSplit
J=[j for j in pickle.load(open('j2.pkl','rb')) if (j['date'] or '')>='2023' and j['role'] not in('UI / UX Designer','Network / Security Engineer')]
ROLES=sorted({j['role'] for j in J}); K=[j for j in J if len(j['s'])>=3]
print(len(J),'ads',len({j['co'] for j in J}),'companies; with 3+ skills',len(K))
ix={n:i for i,n in enumerate(NAMES)}
X=np.zeros((len(K),len(NAMES)),np.float32)
for a,j in enumerate(K): X[a,[ix[s] for s in j['s']]]=1
y=np.array([ROLES.index(j['role']) for j in K]); co=np.array([j['co'] for j in K])
tr,rest=next(GroupShuffleSplit(1,test_size=.3,random_state=1).split(X,y,co)); va,te=next(GroupShuffleSplit(1,test_size=.5,random_state=2).split(X[rest],y[rest],co[rest])); va,te=rest[va],rest[te]
def score(P,t): o=(-P).argsort(1); return [(o[:,:k]==t[:,None]).any(1).mean().round(3) for k in(1,3)]+[np.mean([(o[t==c,0]==c).mean() for c in range(len(ROLES))]).round(3)]
for n,m in [('logistic .1',LogisticRegression(C=.1,max_iter=600,class_weight='balanced')),('logistic .5',LogisticRegression(C=.5,max_iter=600,class_weight='balanced')),('naive bayes',BernoulliNB(fit_prior=False)),('forest',RandomForestClassifier(200,min_samples_leaf=3,n_jobs=2,class_weight='balanced'))]:
    m.fit(X[tr],y[tr]); print(n,'val top1 top3 avg-recall',score(m.predict_proba(X[va]),y[va]))
m=LogisticRegression(C=.5,max_iter=600,class_weight='balanced').fit(X[tr],y[tr]); P=m.predict_proba(X[te]); s=score(P,y[te]); print('TEST',len(te),s,'guess biggest',np.bincount(y[te]).max()/len(te))
o=P.argmax(1)
for c,r in enumerate(ROLES):
    q=y[te]==c; w=collections.Counter(ROLES[z] for z in o[q]).most_common(3); print(f'{r:34s}{q.sum():5d} {(o[q]==c).mean():.2f}',w)
conf=P.max(1); print('calibration',[(f'{a:.1f}',round((o==y[te])[(conf>=a)&(conf<a+.2)].mean(),2)) for a in(0.2,.4,.6,.8)])
exp=lambda j:[int(v) for v in re.findall(r'\d+',j['exp'] or '')]
for r in ROLES:
    R=[j for j in J if j['role']==r]; e=[exp(j) for j in R]; f=[j for j,x in zip(R,e) if x and x[0]<=1]
    sal=[[float(v) for v in re.findall(r'[\d.]+',j['sal'])] for j in f if 'Lac' in (j['sal'] or '')]; allsal=[1 for j in R if 'Lac' in (j['sal'] or '')]
    print(f'{r:34s}{len(R):6d} min exp 0: {sum(x[0]==0 for x in e if x)/len(R):.0%} <=1: {len(f)/len(R):.0%} entry salaries {len(sal)} med {np.median([np.mean(v) for v in sal]) if sal else None} all {len(allsal)}')
c=collections.Counter(re.sub(r'\(.*?\)','',l).strip() for j in J for l in (j['loc'] or '').split(',')); print(c.most_common(25))
# ---- export, trained on everything outside the test companies
keep=np.ones(len(K),bool); keep[te]=False
m=LogisticRegression(C=.5,max_iter=800,class_weight='balanced').fit(X[keep],y[keep])
out=dict(skills=[[n,GROUP[n]] for n in NAMES],weights=m.coef_.round(3).tolist(),bias=m.intercept_.round(3).tolist(),roles=[],
 tested=dict(ads=len(te),companies=len(set(co[te])),first=round(float(s[0]),3),top3=round(float(s[1]),3),guess=round(float(np.bincount(y[te]).max()/len(te)),3)),source=dict(ads=len(J),companies=len({j['co'] for j in J})))
base=X.mean(0)
for c,r in enumerate(ROLES):
    R=[j for j in J if j['role']==r]; e=[exp(j) for j in R]; f=[j for j,x in zip(R,e) if x and x[0]<=1]
    sal=[np.mean([float(v) for v in re.findall(r'[\d.]+',j['sal'])]) for j in f if 'Lac' in (j['sal'] or '')]
    sh=X[y==c].mean(0); top=sorted(range(len(NAMES)),key=lambda i:-sh[i]); top=[i for i in top if sh[i]>base[i]*.9 and sh[i]>=.04][:14]
    ct=collections.Counter(); 
    for j in R:
        for l in {re.sub(r'\(.*?\)|^Hybrid - ','',l).strip() for l in (j['loc'] or '').split(',')}: ct[l]+=1
    out['roles'].append(dict(name=r,ads=len(R),early=round(len(f)/len(R),3),pay=round(float(np.median(sal)),1) if len(sal)>=10 else None,pay_ads=len(sal),cities=[[a,round(b/len(R),3)] for a,b in ct.most_common(12) if a and a!='Remote'][:4],asks=[[NAMES[i],round(float(sh[i]),3)] for i in top]))
    print(r,[(NAMES[i],round(float(sh[i]),2)) for i in top])
json.dump(out,open('jobs.json','w'),separators=(',',':')); import os; print(os.path.getsize('jobs.json'))
