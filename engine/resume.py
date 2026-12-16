"""Finds skills in a CV. The text is read in memory and not kept."""
import io
import re

from .skills import ALIAS

TYPES = ["pdf", "docx", "txt"]
# Short names that are also English words or letters: only counted in their usual spelling.
STRICT = {"C": r"(?<![\w.+#-])C(?![\w+#'’.-]|\s*\+\+)(?=\s*(?:[,/|;•)]|$|programming|and\b))", "R": r"(?<![\w.&-])R(?![\w&'’.-])(?=\s*(?:[,/|;•)]|$|programming|and\b|language))",
          "Go": r"\bGo(?=\s*(?:[,/|;•)]|$))|\b[Gg]olang\b", "REST APIs": r"\bREST(?:ful)?\b|\b(?i:rest|web) ?apis?\b|\bAPIs?\b", "Node.js": r"\bNode(?:\.?js| JS)?\b|\bExpress(?:\.?js)\b",
          "Spring Boot": r"\bSpring\b", "Excel": r"\b(?:MS |Microsoft |Advanced )?Excel\b", "CSS": r"\bCSS3?\b|\bS[AC]SS\b|\bTailwind\b", "SAS": r"\bSAS\b", "SAP": r"\bSAP\b",
          "Networking": r"\bCCNA\b|\bTCP/?IP\b|\b[Cc]omputer [Nn]etwork(?:s|ing)\b|\bDNS\b", "Generative AI / LLMs": r"(?i:\bgenerative ai\b|\bgen ?ai\b|\bllms?\b|\blangchain\b|\blanggraph\b|large language model|prompt engineering)|\bRAG\b",
          "Monitoring tools": r"(?i:\bprometheus\b|\bgrafana\b|\bsplunk\b|\bnagios\b|\bdatadog\b)", "Ansible": r"(?i:\bansible\b)", "Dart": r"\bDart\b", "Swift": r"\bSwift(?:UI)?\b", "Figma / Adobe XD": r"(?i:\bfigma\b|\badobe xd\b|\bwirefram)",
          "Machine learning": r"(?i:\bmachine learning\b|\bscikit-?learn\b|\bsklearn\b|\bxgboost\b)|\bML\b", "Salesforce / Apex": r"(?i:\bsalesforce\b|\bvisualforce\b|\bsoql\b)", "Data analysis": r"(?i:\bdata (?:analysis|analytics)\b|\bexploratory\b)", "AWS": r"\bAWS\b|\bEC2\b|(?i:amazon web services)"}
FIND = {n: re.compile(STRICT[n], re.M) if n in STRICT else re.compile(rf"(?<![\w.]){'(?:' + p + ')'}(?![\w+#])", re.I) for n, p in ALIAS.items()}


class ReadError(Exception):
    """A problem worth showing to the user."""


def text_of(name, data):
    kind = name.rsplit(".", 1)[-1].lower()
    try:
        if kind == "pdf":
            from pypdf import PdfReader
            pdf = PdfReader(io.BytesIO(data))
            if pdf.is_encrypted and not pdf.decrypt(""):
                raise ReadError("This PDF has a password. Remove it and try again.")
            text = "\n".join(p.extract_text() or "" for p in pdf.pages[:10])
        elif kind == "docx":
            import docx
            d = docx.Document(io.BytesIO(data))
            text = "\n".join([p.text for p in d.paragraphs] + [c.text for t in d.tables for r in t.rows for c in r.cells])
        else:
            text = data.decode("utf-8", "replace")
    except ReadError:
        raise
    except Exception as err:
        raise ReadError("This file could not be opened. Try saving it as a new PDF.") from err
    if len(text.strip()) < 40:
        raise ReadError("No text was found. A scanned picture of a CV cannot be read. Export the CV as a PDF from Word or Docs.")
    return text[:60000]


def skills_in(text):
    return [n for n, r in FIND.items() if r.search(text)]
