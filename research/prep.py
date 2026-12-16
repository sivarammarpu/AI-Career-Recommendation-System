import json,re,collections,pickle,html
ROLES=[ # first match wins, checked on the lower-case title
('Data Engineer',r'\b(data engineer|big ?data (engineer|developer)|etl developer|pyspark|hadoop developer|data platform engineer|snowflake|databricks)'),
('ML / AI Engineer',r'\b(machine learning|ml ?ops|ml engineer|ai engineer|ai/ml|ai ?ml|ai developer|nlp engineer|computer vision|deep learning|generative ai|gen ?ai)'),
('Data Scientist',r'\bdata scien(tist|ce)'),
('Data Analyst',r'\b(data analyst|power ?bi|tableau|bi developer|bi analyst|mis (executive|analyst)|reporting analyst|business intelligence|analytics analyst)'),
('Business Analyst',r'\bbusiness analyst'),
('Test Engineer (QA)',r'\b(qa|test(er|ing)? (engineer|analyst|lead)|tester|sdet|automation (test|engineer)|quality (assurance|analyst|engineer))\b'),
('DevOps / Cloud Engineer',r'\b(dev ?sec ?ops|devops|site reliability|sre|cloud engineer|aws engineer|azure engineer|platform engineer|kubernetes)'),
('Salesforce Developer',r'\bsalesforce'),
('Android Developer',r'\bandroid'),('iOS Developer',r'\bios\b|\bswift developer'),
('Flutter / React Native Developer',r'\b(flutter|react[ -]native)'),
('Full Stack Developer',r'\b(full[ -]?stack|mern|mean stack)'),
('Front End Developer',r'\b(front[ -]?end|ui developer|angular|react(\.| )?js|react developer|vue)'),
('PHP / WordPress Developer',r'\b(php|wordpress|laravel|magento|shopify|drupal|codeigniter)'),
('Java Developer',r'\bjava\b(?!script)'),
('.NET Developer',r'(\.net|\bdot ?net|\bc# )'),
('Python Developer',r'\bpython|\bdjango'),
('Back End Developer',r'\b(back[ -]?end|node(\.| )?js|golang|go developer)'),
('UI / UX Designer',r'\b(ui ?/? ?ux|ux designer|ui designer|product designer)'),
('Network / Security Engineer',r'\b(cyber|network engineer|security (engineer|analyst)|soc analyst|penetration)'),
]
ROLES=[(n,re.compile(p)) for n,p in ROLES]
def role(t):
    t=html.unescape(t).lower()
    if re.search(r'\b(sales(?!force)|recruit|faculty|trainer|teacher|manager|director|content|marketing|architect)\b',t): return None
    for n,p in ROLES:
        if p.search(t): return n
if __name__=='__main__':
    seen=set(); out=[]
    for f in ('ds','se'):
        for l in open(f+'.jsonl'):
            r=json.loads(l)
            if r['jobId'] in seen: continue
            seen.add(r['jobId'])
            k=(r.get('companyName','').lower(),r['title'].lower(),(r.get('tagsAndSkills') or '').lower())
            if k in seen: continue
            seen.add(k); n=role(r['title'])
            if not n: continue
            out.append(dict(role=n,title=r['title'],co=k[0],tags=r.get('tagsAndSkills') or '',desc=re.sub('<[^>]+>',' ',r.get('jobDescription') or ''),exp=r.get('experience'),sal=r.get('salary'),loc=r.get('location'),date=r.get('createdDate')))
    pickle.dump(out,open('jobs.pkl','wb'))
    print(len(out),len({o['co'] for o in out})); print(collections.Counter(o['role'] for o in out).most_common())
    d=sorted(o['date'] or '' for o in out); print(d[len(d)//100],d[-1])
    print(collections.Counter(o['exp'] for o in out).most_common(25)); print(collections.Counter(o['sal'] for o in out).most_common(15))
    c=collections.Counter(t.strip().lower() for o in out for t in set(o['tags'].split(','))); print(len(c)); print([f'{a}:{b}' for a,b in c.most_common(420)])
