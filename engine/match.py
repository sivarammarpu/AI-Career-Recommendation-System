"""Which jobs fit a set of skills. The numbers in jobs.json come from real job ads (see research/)."""
import json
from pathlib import Path

import numpy as np

DATA = json.loads((Path(__file__).parent / "jobs.json").read_text(encoding="utf-8"))
SKILLS = [n for n, _ in DATA["skills"]]
GROUP = dict(DATA["skills"])
ROLES = {r["name"]: r for r in DATA["roles"]}
_W, _B = np.array(DATA["weights"]), np.array(DATA["bias"])
for _r in ROLES.values():  # "C" in the ads is mostly a cut-off "C#", so it is not advised
    _r["asks"] = [a for a in _r["asks"] if a[0] != "C"][:10]

# Knowing the first means knowing the basics of the second.
IMPLIES = {"MySQL": ["SQL"], "PostgreSQL": ["SQL"], "SQL Server": ["SQL"], "Oracle DB": ["SQL"], "SQLite": ["SQL"], "React": ["JavaScript", "HTML"],
           "Angular": ["TypeScript", "JavaScript", "HTML"], "Vue": ["JavaScript", "HTML"], "Next.js": ["React", "JavaScript"], "Redux": ["React", "JavaScript"],
           "Node.js": ["JavaScript"], "jQuery": ["JavaScript", "HTML"], "TypeScript": ["JavaScript"], "React Native": ["JavaScript"], "Bootstrap": ["HTML", "CSS"],
           "Tailwind CSS": ["CSS", "HTML"], "Django": ["Python"], "Flask": ["Python"], "FastAPI": ["Python", "REST APIs"], "pandas / NumPy": ["Python", "Data analysis"],
           "Spring Boot": ["Java"], "Hibernate": ["Java"], "Servlets / JSP": ["Java"], "Laravel": ["PHP"], "CodeIgniter": ["PHP"], "Magento": ["PHP"],
           "ASP.NET": ["C#"], "Entity Framework": ["C#", "ASP.NET"], "Deep learning": ["Machine learning"], "TensorFlow / Keras": ["Deep learning", "Machine learning"],
           "PyTorch": ["Deep learning", "Machine learning"], "NLP": ["Machine learning"], "Computer vision": ["Machine learning"], "Power BI": ["Data visualization"],
           "Tableau": ["Data visualization"], "Kubernetes": ["Docker"], "Jenkins": ["CI/CD"], "Flutter": ["Dart"], "Selenium": ["Automation testing"]}


def known(skills):
    out, todo = set(), list(skills)
    while todo:
        s = todo.pop()
        if s not in out:
            out.add(s)
            todo += IMPLIES.get(s, [])
    return out


def rank(skills):
    """Every role with its share, best first. 100 real ads with this skill mix would split between the roles about like this."""
    x = np.array([s in skills for s in SKILLS], float)
    z = _W @ x + _B
    p = np.exp(z - z.max())
    p /= p.sum()
    return [(DATA["roles"][i]["name"], float(p[i])) for i in (-p).argsort()]


def gap(role, skills):
    """The ten skills that ads for this role ask for most, split into known and missing."""
    k = known(skills)
    asks = ROLES[role]["asks"]
    return [a for a in asks if a[0] in k], [a for a in asks if a[0] not in k]
