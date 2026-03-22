import json
import os
from typing import List, Dict
from urllib import error, request

from dotenv import load_dotenv


BASE_DIR = os.path.dirname(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
GEMINI_TIMEOUT_SECONDS = float(os.getenv("GEMINI_TIMEOUT_SECONDS", "20"))


def _format_skill_name(skill: str) -> str:
    acronyms = {"aws", "gcp", "sql", "api", "bi", "hris", "vba", "jwt", "ml"}
    words = []
    for word in str(skill).strip().split():
        words.append(word.upper() if word.lower() in acronyms else word.capitalize())
    return " ".join(words)


def _fallback_suggestions(
    missing_skills: List[str],
    partially_covered_skills: List[Dict[str, object]] | None = None,
) -> List[Dict[str, str]]:
    if not missing_skills and not partially_covered_skills:
        return [
            {
                "skill": "Project impact",
                "reason": "Add measurable outcomes, tools used, and role-specific achievements to improve ranking signals.",
                "priority": "medium",
            }
        ]

    suggestions = [
        {
            "skill": _format_skill_name(skill),
            "reason": f"Make {skill} easier to verify by adding a project, internship bullet, certification, or measurable result that shows hands-on use.",
            "priority": "high" if index < 3 else "medium",
        }
        for index, skill in enumerate(missing_skills[:4])
    ]

    for partial in (partially_covered_skills or [])[: max(0, 6 - len(suggestions))]:
        evidence = ", ".join(partial.get("evidence", []))
        suggestions.append(
            {
                "skill": _format_skill_name(str(partial.get("skill", "Related skill"))),
                "reason": f"You already show nearby evidence through {evidence}. Mention that connection more explicitly in your resume so the match is easier to trust.",
                "priority": "medium",
            }
        )

    return suggestions[:6]


def _extract_text(response_json: dict) -> str:
    candidates = response_json.get("candidates") or []
    if not candidates:
        return ""

    parts = candidates[0].get("content", {}).get("parts", [])
    text_parts = [part.get("text", "") for part in parts if isinstance(part, dict)]
    return "\n".join(part for part in text_parts if part).strip()


def _clean_json_text(text: str) -> str:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[1] if "\n" in cleaned else cleaned
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
    return cleaned.strip()


def generate_resume_suggestions(
    jd_text: str,
    resume_text: str,
    missing_skills: List[str],
    partially_covered_skills: List[Dict[str, object]] | None,
    match_level: str,
) -> List[Dict[str, str]]:
    if not GEMINI_API_KEY:
        return _fallback_suggestions(missing_skills, partially_covered_skills)

    partial_skill_names = [
        str(item.get("skill", "")).strip()
        for item in (partially_covered_skills or [])
        if isinstance(item, dict) and str(item.get("skill", "")).strip()
    ]

    prompt = f"""
You are helping a student improve a resume for a job application.

Return only valid JSON in this exact shape:
{{
  "suggestions": [
    {{
      "skill": "string",
      "reason": "string",
      "priority": "high|medium|low"
    }}
  ]
}}

Rules:
- Suggest at most 6 items.
- Prioritize truly missing skills first.
- Use partially covered skills only when the candidate already shows related evidence but should make that evidence more explicit.
- Keep each reason practical and resume-focused.
- Do not invent unrelated skills.
- Do not include markdown or explanation outside JSON.

Current match level: {match_level}
Missing skills detected: {", ".join(missing_skills) if missing_skills else "None"}
Partially covered skills: {", ".join(partial_skill_names) if partial_skill_names else "None"}

Job description:
{jd_text[:4000]}

Resume:
{resume_text[:4000]}
""".strip()

    payload = {
        "systemInstruction": {
            "parts": [
                {
                    "text": "You generate concise JSON-only resume improvement suggestions for skill-based job matching."
                }
            ]
        },
        "contents": [
            {
                "role": "user",
                "parts": [{"text": prompt}],
            }
        ],
        "generationConfig": {
            "temperature": 0.3,
            "responseMimeType": "application/json",
        },
    }

    api_url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
    req = request.Request(
        api_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with request.urlopen(req, timeout=GEMINI_TIMEOUT_SECONDS) as response:
            response_json = json.loads(response.read().decode("utf-8"))
    except (error.URLError, error.HTTPError, TimeoutError, json.JSONDecodeError, ValueError):
        return _fallback_suggestions(missing_skills, partially_covered_skills)

    raw_text = _extract_text(response_json)
    if not raw_text:
        return _fallback_suggestions(missing_skills, partially_covered_skills)

    try:
        parsed = json.loads(_clean_json_text(raw_text))
    except json.JSONDecodeError:
        return _fallback_suggestions(missing_skills, partially_covered_skills)

    suggestions = parsed.get("suggestions")
    if not isinstance(suggestions, list):
        return _fallback_suggestions(missing_skills, partially_covered_skills)

    normalized = []
    for item in suggestions[:6]:
        if not isinstance(item, dict):
            continue
        skill = str(item.get("skill", "")).strip()
        reason = str(item.get("reason", "")).strip()
        priority = str(item.get("priority", "medium")).strip().lower()
        if not skill or not reason:
            continue
        if priority not in {"high", "medium", "low"}:
            priority = "medium"
        normalized.append(
            {
                "skill": skill,
                "reason": reason,
                "priority": priority,
            }
        )

    return normalized or _fallback_suggestions(missing_skills, partially_covered_skills)
