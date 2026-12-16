"""Shows which software and data jobs fit your skills.  Run:  streamlit run ui/app.py"""
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import streamlit as st  # noqa: E402

from engine import match, pdf, plan, resume  # noqa: E402
from engine.look import esc, footer, html, style  # noqa: E402

st.set_page_config(page_title="Career route", page_icon="🚉", layout="wide")
style("""
.sign{background:#ffcd00;border:5px solid #111;border-radius:.5rem;padding:clamp(1.3rem,4vw,2.6rem) clamp(1.1rem,4vw,2.8rem);margin-bottom:1.6rem} .sign h1{font-weight:900!important;font-size:clamp(2.3rem,6vw,4.4rem)!important;line-height:.98!important} .sign p{font-size:1.14rem;line-height:1.45;max-width:56ch;margin:.9rem 0 0}
h2{font-weight:800!important;margin-top:1.6rem!important}
.fit{list-style:none;margin:0;padding:0} .fit li{display:grid;grid-template-columns:minmax(8rem,15rem) 1fr 4.6rem;gap:.9rem;align-items:center;margin:0;padding:.42rem 0;font-size:1.05rem} .fit i{display:block;height:1.05rem;background:#111;min-width:3px} .fit li:first-child{font-weight:800} .fit li:first-child i{background:#ffcd00;box-shadow:inset 0 0 0 2px #111} .fit b{font-weight:inherit;text-align:right}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:1rem 1.8rem;margin:.4rem 0 1.4rem} .facts div{max-width:17rem} .facts b{display:block;font-size:1.75rem;font-weight:900;line-height:1.15}
.ask{list-style:none;margin:0;padding:0;columns:2;column-gap:2.6rem} .ask li{break-inside:avoid;display:flex;justify-content:space-between;gap:1rem;margin:0;padding:.5rem 0;border-bottom:1px solid #d9d9d9} .ask .y span:first-child::before{content:"✓ ";font-weight:900} .ask .n{font-weight:700} .ask .n span:first-child{background:#ffcd00;padding:0 .35rem}
.route{list-style:none;margin:.8rem 0 1.4rem;padding:0} .route li{position:relative;margin:0;padding:0 0 1.5rem 3rem} .route li::before{content:"";position:absolute;left:.78rem;top:.5rem;bottom:-.5rem;width:.44rem;background:#111} .route li:last-child::before{display:none} .route li::after{content:"";position:absolute;left:.2rem;top:.15rem;width:1.6rem;height:1.6rem;border-radius:50%;background:#fff;border:.36rem solid #111} .route .go::after{background:#ffcd00}
.route small{font-size:.95rem;opacity:.75;display:block} .route b{font-size:1.2rem;font-weight:800;line-height:1.3} .route a{color:#111;margin-right:1.1rem} .route p{margin:.2rem 0 0}
@media(max-width:640px){.ask{columns:1}.fit li{grid-template-columns:8.2rem 1fr 4.2rem;gap:.6rem;font-size:1rem}}
""", "980px")
state = st.session_state
state.setdefault("skills", [])
D = match.DATA


def read_cv():
    f = state.get("cv")
    if not f:
        return
    try:
        found = resume.skills_in(resume.text_of(f.name, f.getvalue()))
        state.skills = found
        state.note = ("ok", f"Found {len(found)} skills in your CV. Remove any that you cannot explain in an interview.") if found else ("bad", "No skills from the list were found in this CV. Pick them below.")
    except resume.ReadError as err:
        state.note = ("bad", str(err))


html('<div class="sign"><h1>Which job do your skills lead to?</h1>'
     f'<p>Pick your skills or add your CV. The answer comes from {D["source"]["ads"]:,} real software and data job ads in India.</p></div>')
a, b = st.columns([1.5, 1], gap="large")
with b:
    st.file_uploader("Add your CV to fill this in", type=resume.TYPES, key="cv", on_change=read_cv, help="It is read in memory and not saved.")
with a:
    st.multiselect("Your skills", match.SKILLS, key="skills", placeholder="Type Python, SQL, React…")
    if "note" in state:
        (st.success if state.note[0] == "ok" else st.warning)(state.note[1])
    if not state.skills:
        st.button("Try an example", on_click=lambda: state.update(skills=["Python", "SQL", "Excel", "Machine learning", "Git"]))
skills = state.skills
if len(skills) < 3:
    st.write("Pick at least three skills to see your jobs." if not skills else f"Add {3 - len(skills)} more to see your jobs.")
    footer("AI-Career-Recommendation-System", "Job ads from Naukri, 2023 and 2024")
    st.stop()

ranked = match.rank(skills)
st.header("Closest jobs")
html('<ul class="fit">' + "".join(f'<li><span>{esc(r)}</span><i style="width:{p / ranked[0][1]:.0%}"></i><b>{f'{p:.0%}' if p >= .005 else 'under 1%'}</b></li>' for r, p in ranked[:5]) + "</ul>")
t = D["tested"]
st.caption(f"Of 100 job ads with your mix of skills, about this many would be for each job. On {t['ads']:,} ads from companies it had never seen, the first job was right {t['first']:.0%} of the time and the top three had it {t['top3']:.0%} of the time.")

names = [r for r, _ in ranked]
x, y, z = st.columns([2, 1, 1])
role = x.selectbox("Plan for", names, key="role" + names[0])
per_week = y.selectbox("Hours a week", [5, 10, 15, 20, 30], index=1)
language = z.selectbox("Videos in", ["Telugu", "Hindi", "Tamil", "Kannada", "Malayalam", "English"])
info = match.ROLES[role]
have, missing = match.gap(role, skills)
st.header(role)
pay = f'<div><b>₹{info["pay"]:g} lakh</b>middle yearly pay in the {info["pay_ads"]} ads for 0 to 1 year that showed it</div>' if info["pay"] else f'<div><b>Pay unknown</b>only {info["pay_ads"]} ads for 0 to 1 year showed it</div>'
html(f'<div class="facts"><div><b>{len(have)} of {len(have) + len(missing)}</b>most asked skills that you know</div><div><b>{info["early"]:.0%}</b>of ads accept 0 to 1 year of experience</div>{pay}<div><b>{esc(info["cities"][0][0])}</b>has the most ads, then {esc(info["cities"][1][0])} and {esc(info["cities"][2][0])}</div></div>')
if info["early"] < .1:
    st.info("Few of these ads take freshers. Look at internships and trainee posts too, or start in a close job from the list above.")
st.subheader("What the ads ask for")
mine = {s for s, _ in have}
html('<ul class="ask">' + "".join(f'<li class="{"y" if s in mine else "n"}"><span>{esc(s)}</span><span>{p:.0%} of ads</span></li>' for s, p in info["asks"]) + "</ul>")
st.caption("Yellow means you have not picked it yet.")

weeks, later = plan.make(role, missing, per_week)
st.subheader(f"Your route, {weeks[-1]["last"]} weeks")
rows = []
for w in weeks:
    if w["kind"] == "learn":
        links = "".join((f'<a href="{plan.DOCS[s]}" target="_blank" rel="noopener">{esc(s)} guide</a>' if s in plan.DOCS else "") + f'<a href="{esc(plan.video(s, language))}" target="_blank" rel="noopener">{esc(s)} videos</a>' for s in w["skills"])
        rows.append(f'<li><small>{plan.when(w)}</small><b>{esc(w["title"])}</b><p>{links}</p></li>')
    else:
        rows.append(f'<li class="go"><small>{plan.when(w)}</small><b>{esc(w["title"])}</b><p>{esc(w["text"])}</p></li>')
html('<ol class="route">' + "".join(rows) + "</ol>")
if later:
    st.write("Did not fit in 12 weeks: " + ", ".join(later) + ". Add hours, or learn them later.")
q = urllib.parse.quote
with st.container(horizontal=True):
    st.download_button("Download this plan", lambda: pdf.make(role, have, missing, weeks, later, per_week), f"{role.split(' ')[0].strip('.').lower()}-plan.pdf", "application/pdf", type="primary", icon=":material/download:", on_click="ignore")
    term = role.split(" / ")[0] if role != "Test Engineer (QA)" else "QA Engineer"
    term = {"PHP": "PHP Developer", "DevOps": "DevOps Engineer", "ML": "Machine Learning Engineer", "Flutter": "Flutter Developer"}.get(term, term)
    st.link_button("Fresher jobs on Naukri", f"https://www.naukri.com/{term.lower().replace('.net', 'dot-net').replace(' ', '-')}-jobs?experience=0", icon=":material/open_in_new:")
    st.link_button("Entry jobs on LinkedIn", f"https://www.linkedin.com/jobs/search/?keywords={q(term)}&location=India&f_E=2", icon=":material/open_in_new:")
st.caption("The hours for each skill are my estimates for a beginner. Pay and demand change, so check current ads.")
footer("AI-Career-Recommendation-System", "Job ads from Naukri, 2023 and 2024")
