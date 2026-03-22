import json
import os
import re

from sklearn.metrics.pairwise import cosine_similarity


GENERIC_SKILL_TERMS = {
    "analytical skills",
    "attention to detail",
    "communication",
    "communication skills",
    "collaboration",
    "teamwork",
    "teams",
    "leadership",
    "problem solving",
    "problem-solving",
    "time management",
    "adaptability",
    "interpersonal skills",
    "customer service",
    "initiative",
    "integrity",
    "flexibility",
    "professionalism",
    "motivation",
    "relationship building",
    "organizational skills",
    "positive attitude",
    "independence",
    "self-motivation",
    "self-starter",
    "remote work",
    "hybrid work management",
    "ability to work under pressure",
}

REQUIRED_SECTION_MARKERS = [
    "required skills",
    "requirements",
    "must have",
    "must-have",
    "required qualifications",
    "minimum qualifications",
    "essential skills",
    "mandatory skills",
    "qualifications",
    "skills and experience",
    "what you will bring",
]

PREFERRED_SECTION_MARKERS = [
    "preferred skills",
    "preferred qualifications",
    "preferred experience",
    "nice to have",
    "nice-to-have",
    "good to have",
    "bonus skills",
    "optional but valuable",
    "desirable skills",
]

SECTION_END_MARKERS = [
    "responsibilities",
    "job responsibilities",
    "what you will do",
    "about the role",
    "about the company",
    "why join us",
    "benefits",
    "work environment",
    "key metrics for success",
    "core competencies",
]

INLINE_SECTION_SPLIT_RE = re.compile(
    r"(required skills|requirements|must have|minimum qualifications|preferred skills|preferred qualifications|nice to have|good to have|bonus skills)\s*:",
    re.IGNORECASE,
)

SKILL_FAMILIES = {
    "data visualization": ["tableau", "power bi", "matplotlib", "seaborn", "plotly", "dashboarding", "reporting", "google data studio", "looker"],
    "advanced excel": ["excel", "pivot tables", "vba", "macros", "dashboarding", "reporting"],
    "business intelligence": ["power bi", "tableau", "looker", "google data studio", "dashboarding", "reporting"],
    "statistics": ["hypothesis testing", "a b testing", "regression analysis", "probability", "data analysis"],
    "google data studio": ["looker", "data visualization", "dashboarding", "reporting"],
    "looker": ["google data studio", "data visualization", "dashboarding", "reporting"],
    "machine learning": ["scikit-learn", "tensorflow", "pytorch", "xgboost", "lightgbm"],
    "aws": ["cloudformation", "lambda", "ec2", "s3", "rds", "serverless"],
    "azure": ["azure devops", "azure active directory", "databricks"],
    "gcp": ["bigquery", "google data studio", "looker"],
    "spark": ["pyspark", "databricks", "hadoop"],
    "hadoop": ["spark", "hive", "databricks"],
    "dashboarding": ["tableau", "power bi", "google data studio", "looker", "reporting"],
    "reporting": ["dashboarding", "tableau", "power bi", "excel", "google data studio"],
    "rest api": ["json", "xml", "graphql"],
}

FAMILY_PARTIAL_WEIGHTS = {
    "advanced excel": 0.75,
    "data visualization": 0.85,
    "business intelligence": 0.85,
    "google data studio": 0.55,
    "looker": 0.55,
    "statistics": 0.65,
    "aws": 0.55,
    "azure": 0.55,
    "gcp": 0.55,
    "spark": 0.6,
    "hadoop": 0.6,
    "machine learning": 0.8,
    "dashboarding": 0.85,
    "reporting": 0.8,
    "rest api": 0.7,
}


def cosine_sim(vec1, vec2):
    return float(cosine_similarity([vec1], [vec2])[0][0])


def normalize_text(text: str) -> str:
    text = text.lower().replace("&", " and ")
    text = text.replace("\u2022", " ")
    text = text.replace("\uf0b7", " ")
    text = text.replace("•", " ")
    text = text.replace("–", " ")
    text = text.replace("—", " ")
    text = re.sub(r"[_|]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def prepare_structured_lines(text: str):
    normalized = text.replace("\r", "\n")
    normalized = INLINE_SECTION_SPLIT_RE.sub(r"\n\1:", normalized)
    normalized = normalized.replace("\u2022", "\n- ")
    normalized = normalized.replace("\uf0b7", "\n- ")
    normalized = normalized.replace("•", "\n- ")
    normalized = normalized.replace("–", "-")
    normalized = normalized.replace("—", "-")
    normalized = re.sub(r"\n{3,}", "\n\n", normalized)
    lines = []
    for raw_line in normalized.splitlines():
        line = normalize_text(raw_line)
        if line:
            lines.append(line)
    return lines


def line_starts_with_marker(line: str, markers):
    for marker in markers:
        if line == marker or line.startswith(marker + ":") or line.startswith(marker + " -") or line.startswith(marker + " "):
            return marker
    return None


def extract_jd_focus_text(text: str) -> str:
    lines = prepare_structured_lines(text)
    if not lines:
        return text

    section_starts = REQUIRED_SECTION_MARKERS + [
        "technical skills",
        "programming",
        "data visualization",
        "data tools",
        "tools and technologies",
    ]
    section_ends = PREFERRED_SECTION_MARKERS + SECTION_END_MARKERS

    start_index = next(
        (index for index, line in enumerate(lines) if line_starts_with_marker(line, section_starts)),
        None,
    )
    if start_index is None:
        return text

    end_index = next(
        (
            index
            for index, line in enumerate(lines[start_index + 1:], start=start_index + 1)
            if line_starts_with_marker(line, section_ends)
        ),
        len(lines),
    )
    return "\n".join(lines[start_index:end_index])


def extract_section_slice(text: str, markers, stop_markers):
    lines = prepare_structured_lines(text)
    if not lines:
        return ""

    start_index = next(
        (index for index, line in enumerate(lines) if line_starts_with_marker(line, markers)),
        None,
    )
    if start_index is None:
        return ""

    collected = []
    for index, line in enumerate(lines[start_index:], start=start_index):
        if index > start_index and line_starts_with_marker(line, stop_markers):
            break
        collected.append(line)

    return "\n".join(collected)


def is_meaningful_skill(skill: str) -> bool:
    skill = normalize_text(skill)
    if not skill:
        return False

    if skill in GENERIC_SKILL_TERMS:
        return False

    if len(skill) < 2:
        return False

    if len(skill.split()) > 4:
        return False

    blocked_fragments = (
        "bachelor",
        "degree",
        "depending on company policy",
        "company policy",
        "work environment",
        "preferred experience",
        "key metrics",
        "success",
        "satisfaction",
        "experience working",
        "experience with",
        "ability to",
        "knowledge of",
    )
    if any(fragment in skill for fragment in blocked_fragments):
        return False

    return True


def load_skills_list(skills_list):
    deduped = []
    seen = set()
    for raw_skill in skills_list:
        skill = normalize_text(raw_skill)
        if skill in seen or not is_meaningful_skill(skill):
            continue
        seen.add(skill)
        deduped.append(skill)
    return deduped


def load_skill_aliases(path):
    if not os.path.exists(path):
        return {}

    with open(path, "r", encoding="utf-8") as file:
        raw_aliases = json.load(file)

    aliases = {}
    for canonical, raw_variants in raw_aliases.items():
        canonical_skill = normalize_text(canonical)
        if not is_meaningful_skill(canonical_skill):
            continue

        aliases[canonical_skill] = canonical_skill
        for variant in raw_variants:
            alias = normalize_text(variant)
            if alias:
                aliases[alias] = canonical_skill

    return aliases


def build_skill_terms(skills_list, alias_map=None):
    canonical_skills = load_skills_list(skills_list)
    term_map = {skill: skill for skill in canonical_skills}

    if alias_map:
        canonical_set = set(canonical_skills)
        for alias, canonical in alias_map.items():
            if canonical in canonical_set and is_meaningful_skill(alias):
                term_map[alias] = canonical

    return dict(sorted(term_map.items(), key=lambda item: (-len(item[0]), item[0])))


def extract_skills(text: str, skills_list):
    text = normalize_text(text)
    found = set()

    if isinstance(skills_list, dict):
        terms = skills_list
    else:
        terms = {skill: skill for skill in load_skills_list(skills_list)}

    for term, canonical in terms.items():
        pattern = r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])"
        if re.search(pattern, text):
            found.add(canonical)
    return sorted(found)


def extract_jd_skill_buckets(jd_text, skills_list):
    required_text = extract_section_slice(
        jd_text,
        REQUIRED_SECTION_MARKERS,
        PREFERRED_SECTION_MARKERS + SECTION_END_MARKERS,
    )
    preferred_text = extract_section_slice(
        jd_text,
        PREFERRED_SECTION_MARKERS,
        SECTION_END_MARKERS,
    )
    focus_text = extract_jd_focus_text(jd_text)

    required_skills = set(extract_skills(required_text, skills_list))
    preferred_skills = set(extract_skills(preferred_text, skills_list))

    if not required_skills:
        required_skills = set(extract_skills(focus_text, skills_list))

    if not preferred_skills and preferred_text:
        preferred_skills = set(extract_skills(preferred_text, skills_list))

    preferred_skills -= required_skills

    if not required_skills and not preferred_skills:
        required_skills = set(extract_skills(jd_text, skills_list))

    return {
        "required": sorted(required_skills),
        "preferred": sorted(preferred_skills),
        "all": sorted(required_skills.union(preferred_skills)),
    }


def infer_related_skill_coverage(target_skill, resume_skills):
    canonical_skill = normalize_text(target_skill)
    family = SKILL_FAMILIES.get(canonical_skill, [])
    if not family:
        return 0.0, []

    evidence = sorted(set(family).intersection(resume_skills))
    if not evidence:
        return 0.0, []

    weight = FAMILY_PARTIAL_WEIGHTS.get(canonical_skill, 0.6)
    family_size = max(1, min(4, len(family)))
    evidence_ratio = min(1.0, len(evidence) / family_size)
    return min(weight, weight * evidence_ratio), evidence


def score_skill_bucket(target_skills, resume_skills):
    exact_matches = []
    partial_matches = []
    missing = []
    score_total = 0.0

    for skill in sorted(target_skills):
        if skill in resume_skills:
            exact_matches.append(skill)
            score_total += 1.0
            continue

        partial_credit, evidence = infer_related_skill_coverage(skill, resume_skills)
        if partial_credit > 0:
            partial_matches.append(
                {
                    "skill": skill,
                    "credit": partial_credit,
                    "evidence": evidence,
                }
            )
            score_total += partial_credit
        else:
            missing.append(skill)

    coverage = score_total / len(target_skills) if target_skills else 0.0

    return {
        "coverage": coverage,
        "exact_matches": exact_matches,
        "partial_matches": partial_matches,
        "missing_skills": missing,
        "score_total": score_total,
    }


def analyze_skill_match(resume_text, jd_text, skills_list):
    resume_skills = set(extract_skills(resume_text, skills_list))
    jd_skill_buckets = extract_jd_skill_buckets(jd_text, skills_list)
    required_skills = set(jd_skill_buckets["required"])
    preferred_skills = set(jd_skill_buckets["preferred"])

    required_score = score_skill_bucket(required_skills, resume_skills)
    preferred_score = score_skill_bucket(preferred_skills, resume_skills)

    matched_required = required_score["exact_matches"]
    matched_preferred = preferred_score["exact_matches"]
    missing_required = required_score["missing_skills"]
    missing_preferred = preferred_score["missing_skills"]

    required_coverage = required_score["coverage"]
    preferred_coverage = preferred_score["coverage"]

    if required_skills and preferred_skills:
        weighted_score = 0.75 * required_coverage + 0.25 * preferred_coverage
    elif required_skills:
        weighted_score = required_coverage
    elif preferred_skills:
        weighted_score = preferred_coverage
    else:
        weighted_score = 0.0

    return {
        "weighted_score": weighted_score,
        "required_coverage": required_coverage,
        "preferred_coverage": preferred_coverage,
        "resume_skills": sorted(resume_skills),
        "required_skills": sorted(required_skills),
        "preferred_skills": sorted(preferred_skills),
        "matched_required": matched_required,
        "matched_preferred": matched_preferred,
        "matched_all": sorted(set(matched_required).union(matched_preferred)),
        "exact_required": required_score["exact_matches"],
        "exact_preferred": preferred_score["exact_matches"],
        "missing_required": missing_required,
        "missing_preferred": missing_preferred,
        "missing_all": missing_required + missing_preferred,
        "partial_required": required_score["partial_matches"],
        "partial_preferred": preferred_score["partial_matches"],
        "partial_all": required_score["partial_matches"] + preferred_score["partial_matches"],
    }


def skill_overlap(resume_text, jd_text, skills_list):
    analysis = analyze_skill_match(resume_text, jd_text, skills_list)
    return analysis["weighted_score"], analysis["missing_all"]
