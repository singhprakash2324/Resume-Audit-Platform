import os
import re
import subprocess
from typing import Dict, List, Any

COMMON_TYPOS = {
    "teh": "the",
    "recieve": "receive",
    "seperate": "separate",
    "occured": "occurred",
    "managment": "management",
    "experiance": "experience",
    "responsiblity": "responsibility",
    "enviroment": "environment",
    "developement": "development",
    "succesful": "successful",
    "refered": "referred",
    "definately": "definitely",
    "untill": "until",
    "acheive": "achieve",
    "performace": "performance",
    "programing": "programming",
    "microsft": "Microsoft",
    "javscript": "JavaScript",
}

WEAK_PHRASES = [
    ("responsible for", "Replace passive phrasing 'responsible for' with a direct action verb (e.g., 'Led', 'Managed', 'Built')."),
    ("duties included", "Replace 'duties included' with impact-oriented bullet points."),
    ("helped with", "Replace 'helped with' with a stronger verb such as 'Collaborated on' or 'Contributed to'."),
    ("worked on", "Replace 'worked on' with 'Engineered', 'Developed', or 'Delivered'."),
]


def _has_working_java() -> bool:
    try:
        res = subprocess.run(
            ["/usr/bin/java", "-version"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=2,
            check=False,
        )
        return res.returncode == 0
    except Exception:
        return False


class GrammarAuditor:
    """
    Checks for grammar, spelling, and phrasing issues in the resume text.
    Uses LanguageTool only when Java is installed and ENABLE_LANGUAGETOOL=true;
    otherwise runs fast in-process deterministic checks so requests never hang.
    """

    _tool_initialized = False
    _shared_tool = None

    def __init__(self):
        if not GrammarAuditor._tool_initialized:
            GrammarAuditor._tool_initialized = True
            enable_lt = os.getenv("ENABLE_LANGUAGETOOL", "false").lower() == "true"
            if enable_lt and _has_working_java():
                try:
                    import language_tool_python

                    GrammarAuditor._shared_tool = language_tool_python.LanguageTool("en-US")
                except Exception:
                    GrammarAuditor._shared_tool = None
        self.tool = GrammarAuditor._shared_tool

    def _heuristic_audit(self, text: str) -> Dict[str, Any]:
        findings: List[Dict[str, Any]] = []

        # 1. Repeated adjacent words (e.g., "the the")
        for match in re.finditer(r"\b([a-zA-Z]{2,})\s+\1\b", text, re.IGNORECASE):
            word = match.group(1)
            findings.append({
                "type": "grammar",
                "message": f"Repeated word '{word}' detected.",
                "context": text[max(0, match.start() - 20):min(len(text), match.end() + 20)],
                "replacements": [word],
            })

        # 2. Common spelling typos
        for typo, correction in COMMON_TYPOS.items():
            for match in re.finditer(r"\b" + re.escape(typo) + r"\b", text, re.IGNORECASE):
                findings.append({
                    "type": "spelling",
                    "message": f"Possible spelling mistake: '{match.group(0)}'.",
                    "context": text[max(0, match.start() - 20):min(len(text), match.end() + 20)],
                    "replacements": [correction],
                })

        # 3. Weak/passive resume phrasing
        for phrase, advice in WEAK_PHRASES:
            for match in re.finditer(r"\b" + re.escape(phrase) + r"\b", text, re.IGNORECASE):
                findings.append({
                    "type": "style",
                    "message": advice,
                    "context": text[max(0, match.start() - 20):min(len(text), match.end() + 20)],
                    "replacements": [],
                })

        # 4. First-person pronouns in resume copy
        first_person = list(re.finditer(r"\b(I|my|myself)\b", text))
        if first_person:
            sample = first_person[0]
            findings.append({
                "type": "style",
                "message": f"Avoid first-person pronouns (found {len(first_person)} occurrence(s) like '{sample.group(0)}') in resume bullets.",
                "context": text[max(0, sample.start() - 20):min(len(text), sample.end() + 20)],
                "replacements": [],
            })

        summary = (
            "No major grammar, spelling, or phrasing issues found."
            if not findings
            else f"Found {len(findings)} potential grammar, spelling, or style improvements."
        )

        return {
            "analyzer": "Grammar & Writing Quality",
            "findings": findings[:15],
            "summary": summary,
        }

    def audit(self, text: str) -> Dict[str, Any]:
        """
        Audits the text for grammar and spelling mistakes.
        """
        if not text or not text.strip():
            return {
                "analyzer": "Grammar & Spelling",
                "findings": [],
                "summary": "No text provided to audit.",
            }

        if not self.tool:
            return self._heuristic_audit(text)

        matches = self.tool.check(text)

        findings = []
        for match in matches:
            findings.append({
                "type": "grammar",
                "message": match.message,
                "context": match.context,
                "replacements": match.replacements,
            })

        summary = f"Found {len(findings)} potential grammar or spelling issues."
        if len(findings) == 0:
            summary = "No major grammar or spelling issues found."

        return {
            "analyzer": "Grammar & Spelling",
            "findings": findings,
            "summary": summary,
        }
