import io

import pytest
from streamlit.testing.v1 import AppTest

from engine import match, pdf, plan, resume
from engine.skills import tag

CASES = [(["Java", "Spring Boot", "Hibernate", "SQL"], "Java Developer"), (["HTML", "CSS", "JavaScript", "React"], "Front End Developer"), (["Python", "SQL", "Power BI", "Excel", "Data analysis"], "Data Analyst"),
         (["Docker", "Kubernetes", "AWS", "Linux", "Terraform"], "DevOps / Cloud Engineer"), (["Selenium", "Manual testing", "Java"], "Test Engineer (QA)"), (["PHP", "MySQL", "WordPress"], "PHP / WordPress Developer"), (["Spark", "Python", "SQL", "Databricks"], "Data Engineer"),
         (["Swift", "iOS SDK", "Git"], "iOS Developer")]


@pytest.mark.parametrize("skills,job", CASES)
def test_clear_cases(skills, job):
    assert match.rank(skills)[0][0] == job


def test_shares_add_up():
    assert abs(sum(p for _, p in match.rank(["Python", "SQL", "Git"])) - 1) < 1e-6


def test_knowing_mysql_means_knowing_sql():
    have, missing = match.gap("Python Developer", ["MySQL", "Django"])
    assert {"SQL", "Python", "MySQL", "Django"} <= {s for s, _ in have} and not {"SQL", "Python"} & {s for s, _ in missing}


@pytest.mark.parametrize("role", list(match.ROLES))
@pytest.mark.parametrize("per_week", [5, 10, 30])
def test_plan(role, per_week):
    _, missing = match.gap(role, [])
    weeks, later = plan.make(role, missing, per_week)
    assert 4 <= weeks[-1]["last"] <= 12 and all(b["first"] - a["last"] in (0, 1) for a, b in zip(weeks, weeks[1:])) and [w["kind"] for w in weeks[-3:]] == ["build", "build", "apply"]
    taught = list(dict.fromkeys(s for w in weeks for s in w["skills"]))
    assert sorted(taught + later) == sorted(s for s, _ in missing)
    for s in taught:
        assert all(b not in taught or taught.index(b) < taught.index(s) for b in match.IMPLIES.get(s, []))
    assert pdf.make(role, [], missing, weeks, later, per_week)[:4] == b"%PDF"


def test_cv():
    text = "Jane Doe. Languages: Python, C, R, SQL\nTools: Git, Power BI, Excel. Built REST APIs with FastAPI, deployed on AWS. Machine Learning with scikit-learn."
    assert {"Python", "C", "R", "SQL", "Git", "Power BI", "Excel", "REST APIs", "FastAPI", "AWS", "Machine learning"} <= set(resume.skills_in(text))


def test_cv_does_not_invent_skills():
    text = "I excel at going the extra mile. In spring I took a rest and let my team go. I sketch, react quickly, use less sugar and love C++ and C#. R&D intern. Express delivery."
    assert not {"Excel", "Spring Boot", "Go", "REST APIs", "Figma / Adobe XD", "CSS", "R", "C", "Node.js"} & set(resume.skills_in(text))
    assert {"C++", "C#"} <= set(resume.skills_in(text))


def test_cv_files():
    import docx
    d = docx.Document()
    d.add_paragraph("Skills: Java, Spring Boot, MySQL, Hibernate and some more words here")
    buf = io.BytesIO()
    d.save(buf)
    assert "Java" in resume.skills_in(resume.text_of("cv.docx", buf.getvalue()))
    for name, data in (("cv.pdf", b"not a pdf"), ("cv.txt", b"")):
        with pytest.raises(resume.ReadError):
            resume.text_of(name, data)


def test_ad_tags():
    assert tag("core java") == {"Java"} and "SQL" in tag("mysql") and not tag("healthcare")


def test_app():
    app = AppTest.from_file("../ui/app.py", default_timeout=60).run()
    assert not app.exception and "at least three" in " ".join(m.value for m in app.markdown)
    app.button[0].click().run()
    assert not app.exception and "Closest jobs" in [h.value for h in app.header]
    app.selectbox[0].select("Java Developer").run()
    assert not app.exception and "Java Developer" in [h.value for h in app.header]
