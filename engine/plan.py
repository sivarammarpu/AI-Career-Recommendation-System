"""A week by week plan for the missing skills."""
import urllib.parse

from .match import GROUP, IMPLIES

HOURS = {"Languages": 35, "Web": 20, "Data and AI": 20, "Databases": 8, "Cloud and DevOps": 15, "Mobile": 35, "Testing": 14, "Other tools and knowledge": 10}
ONE = {"SQL": 20, "HTML": 8, "CSS": 14, "Git": 5, "Agile / Scrum": 3, "Jira": 3, "REST APIs": 8, "jQuery": 6, "Bootstrap": 5, "Excel": 10, "Bash / shell": 8, "TypeScript": 10, "Redux": 8,
       "Data structures and algorithms": 50, "Machine learning": 45, "Deep learning": 35, "React": 30, "Angular": 35, "Spring Boot": 40, "ASP.NET": 35, "Django": 25, "Data warehousing": 12, "ETL": 12,
       "Statistics": 20, "Data analysis": 15, "Data visualization": 8, "Linux": 12, "Kubernetes": 25, "AWS": 25, "Azure": 25, "Google Cloud": 25, "OOP and design patterns": 12, "Unit testing": 6, "Salesforce / Apex": 40,
       "SAP": 40, "Servlets / JSP": 12, "C#": 25, "Dart": 10, "MySQL": 5, "PostgreSQL": 5, "SQL Server": 5, "Hibernate": 12, "Entity Framework": 8, "WordPress": 15, "SEO": 5, "SQLite": 4, "Requirement gathering": 12}
DOCS = {"Python": "https://docs.python.org/3/tutorial/", "Java": "https://dev.java/learn/", "JavaScript": "https://javascript.info/", "TypeScript": "https://www.typescriptlang.org/docs/handbook/intro.html", "C#": "https://learn.microsoft.com/en-us/dotnet/csharp/",
        "PHP": "https://www.php.net/manual/en/tutorial.php", "SQL": "https://sqlbolt.com/", "Kotlin": "https://kotlinlang.org/docs/getting-started.html", "Swift": "https://docs.swift.org/swift-book/", "Dart": "https://dart.dev/language", "Go": "https://go.dev/tour/",
        "HTML": "https://developer.mozilla.org/en-US/docs/Learn_web_development", "CSS": "https://web.dev/learn/css", "React": "https://react.dev/learn", "Angular": "https://angular.dev/tutorials", "Vue": "https://vuejs.org/guide/introduction.html", "Node.js": "https://nodejs.org/en/learn",
        "Redux": "https://redux.js.org/tutorials/essentials/part-1-overview-concepts", "jQuery": "https://learn.jquery.com/", "Bootstrap": "https://getbootstrap.com/docs/", "Django": "https://docs.djangoproject.com/en/stable/intro/tutorial01/", "Flask": "https://flask.palletsprojects.com/en/stable/tutorial/",
        "Spring Boot": "https://spring.io/guides", "ASP.NET": "https://learn.microsoft.com/en-us/aspnet/core/", "Entity Framework": "https://learn.microsoft.com/en-us/ef/core/", "Laravel": "https://laravel.com/docs", "WordPress": "https://learn.wordpress.org/", "Power BI": "https://learn.microsoft.com/en-us/training/powerplatform/power-bi",
        "Machine learning": "https://developers.google.com/machine-learning/crash-course", "Deep learning": "https://d2l.ai/", "pandas / NumPy": "https://pandas.pydata.org/docs/getting_started/index.html", "PyTorch": "https://pytorch.org/tutorials/", "TensorFlow / Keras": "https://www.tensorflow.org/tutorials",
        "NLP": "https://huggingface.co/learn", "Spark": "https://spark.apache.org/docs/latest/api/python/getting_started/index.html", "PostgreSQL": "https://www.postgresql.org/docs/current/tutorial.html", "MySQL": "https://www.mysqltutorial.org/", "MongoDB": "https://learn.mongodb.com/",
        "AWS": "https://skillbuilder.aws/", "Azure": "https://learn.microsoft.com/en-us/training/azure/", "Docker": "https://docs.docker.com/get-started/", "Kubernetes": "https://kubernetes.io/docs/tutorials/kubernetes-basics/", "Terraform": "https://developer.hashicorp.com/terraform/tutorials", "Git": "https://git-scm.com/book/en/v2",
        "Linux": "https://ubuntu.com/tutorials/command-line-for-beginners", "Android SDK": "https://developer.android.com/courses", "iOS SDK": "https://developer.apple.com/tutorials/app-dev-training", "Flutter": "https://docs.flutter.dev/get-started/learn-flutter", "React Native": "https://reactnative.dev/docs/getting-started", "Selenium": "https://www.selenium.dev/documentation/webdriver/",
        "API testing": "https://learning.postman.com/", "Salesforce / Apex": "https://trailhead.salesforce.com/", "Jenkins": "https://www.jenkins.io/doc/tutorials/", "CI/CD": "https://docs.github.com/en/actions/get-started/quickstart", "Agile / Scrum": "https://scrumguides.org/scrum-guide.html", "Jira": "https://www.atlassian.com/software/jira/guides"}
BUILD = {".NET Developer": "a leave-request site with login, roles and a SQL Server database", "Android Developer": "an expense tracker that works without internet, and publish the APK", "Back End Developer": "an order API with login, tests and a database, live on a free host",
         "Business Analyst": "a requirement document, process map and user stories for a real shop near you", "Data Analyst": "a dashboard on an open Indian dataset (data.gov.in) that answers three clear questions", "Data Engineer": "a daily pipeline that collects public data, cleans it and fills a small warehouse",
         "Data Scientist": "a prediction on an open dataset, with an honest test on data the model never saw", "DevOps / Cloud Engineer": "a small app that builds, tests and deploys itself on every Git push", "Flutter / React Native Developer": "one app that runs on Android and iOS and saves data online",
         "Front End Developer": "a fast shop page that works on phones and with a keyboard, live on a free host", "Full Stack Developer": "a booking site with login, database and admin page, live on a free host", "Java Developer": "a library system with Spring Boot, a database and tests",
         "ML / AI Engineer": "a model behind a small web app, with its test results on the page", "PHP / WordPress Developer": "a custom theme or plugin for a local business site", "Python Developer": "a Django or Flask site with login and a database, live on a free host",
         "Salesforce Developer": "a small app in a free Salesforce Developer org, with Apex tests", "Test Engineer (QA)": "a Selenium test suite for a public demo shop, with a bug report", "iOS Developer": "a habit tracker in Swift that saves data on the phone"}


AFTER = {"NLP": ["Deep learning"], "Computer vision": ["Deep learning"], "Django": ["SQL"], "Spark": ["SQL"], "Spring Boot": ["SQL"]}


def video(skill, language):
    return "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(f"{skill.split(' / ')[0]} full course {language} beginners")


def hours(skill):
    return ONE.get(skill, HOURS[GROUP[skill]])


def ordered(missing):
    """Most asked first, but a basis always before what stands on it (HTML before React)."""
    names, out = [m[0] for m in missing], []

    def add(s):
        if s in out:
            return
        for base in IMPLIES.get(s, []) + AFTER.get(s, []):
            if base in names:
                add(base)
        out.append(s)
    for n in names:
        add(n)
    return out


def make(role, missing, per_week, weeks=12):
    """Returns (weeks, skills that did not fit). The last quarter is for the project and for applying."""
    study = weeks - max(3, weeks // 4)
    out, later, used = [[] for _ in range(study)], [], 0.0
    for s in ordered(missing):
        need = hours(s)
        if used + need > study * per_week + per_week * .25:
            later.append(s)
            continue
        first = int(used // per_week)
        last = min(study - 1, int((used + need - .01) // per_week))
        for w in range(first, last + 1):
            out[w].append((s, w > first))
        used += need
    plan = []
    for n, w in enumerate([w for w in out if w], 1):
        names = [s for s, _ in w]
        if plan and plan[-1]["skills"] == names:  # the same skill again: one longer stop
            plan[-1]["last"] = n
        else:
            plan.append(dict(first=n, last=n, skills=names, kind="learn", title=", ".join(names[:-1]) + (" and " if names[1:] else "") + names[-1]))
    for kind, title, text in (("build", "Start your project", f"Build {BUILD[role]}."),
                              ("build", "Finish it and put it on GitHub", "Write a README with a picture, how to run it, and what you would do better."),
                              ("apply", "Apply and practise", "Apply to five jobs a day and explain your project aloud until you can do it in two minutes.")):
        n = plan[-1]["last"] + 1 if plan else 1
        plan.append(dict(first=n, last=n, skills=[], kind=kind, title=title, text=text))
    return plan, later


def when(stop):
    return f"Week {stop['first']}" if stop["first"] == stop["last"] else f"Weeks {stop['first']} to {stop['last']}"
