# AI Career Recommendation System

Pick your skills or add your CV, see which software and data jobs they lead to, and get a week by week plan for what is missing.

**Live app: https://career-ai-system.streamlit.app**

![Screenshot](docs/screenshot.png)

- **Closest jobs** out of 18 software and data roles, learned from 36,413 job ads in India.
- **What the ads ask for**: the ten skills that each role asks for most, which of them you know, the share of ads open to 0 to 1 year, the middle pay in entry ads that showed it, and the top cities.
- **A plan of up to 12 weeks** that fits your hours. Basics come first (HTML before React), then a project, then applying. Each skill links to a guide and to videos in Telugu, Hindi, Tamil, Kannada, Malayalam or English. Download it as a PDF.
- **CV reading** for PDF, Word and text files. The file is read in memory and not saved.

## Does it work?

The model was tested on 3,218 ads from companies that it had never seen. Given only the skills in an ad:

| | Right role |
|---|---|
| First answer | 64% |
| In the top three | 87% |
| Always guessing the most common role | 11% |

Full stack (21%), back end (40%) and ML engineer (46%) are the hardest, because their ads share skills with neighbouring roles. These numbers are about ads, not about how a person's career turned out.

## How it works

`research/` holds the steps: clean the ads and sort them into roles by title (`prep.py`), turn 10,000 spellings of tags into a list of skills (`engine/skills.py`, `ev.py`), then train a logistic regression and count what each role asks for (`train.py`). The app only needs the result, `engine/jobs.json` (55 KB), so it starts without training.

The first version learned from made-up students and made-up ads, showed a fixed "$120k" salary and asked for a CGPA that it did not use. All of that is gone.

## Run it

```bash
git clone https://github.com/sivarammarpu/AI-Career-Recommendation-System
cd AI-Career-Recommendation-System
pip install -r requirements.txt
streamlit run ui/app.py
```

`python -m pytest` runs the tests.

## Limits

- The ads are from 2023 and 2024. Demand and pay move, and newer tools such as LLM frameworks are asked for more now than the numbers show.
- Few entry ads show pay (10 to 44 per role where a figure is given), so read it as a hint.
- The hours for each skill are estimates.
- The ads were collected with software and data searches, so jobs outside that field are not covered.

Built by [Sivaram Marpu](https://github.com/sivarammarpu). Job ads: [Naukri jobs dataset](https://huggingface.co/datasets/muhammetakkurt/naukri-jobs-dataset) by Muhammet Akkurt, CC BY-NC 4.0, so this project is for non-commercial use. Only counts and model weights are kept here, not the ads.
