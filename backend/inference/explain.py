def get_match_level(score):
    if score >= 0.8:
        return "Strong match"
    if score >= 0.65:
        return "Good match"
    if score >= 0.5:
        return "Moderate match"
    return "Weak match"


def generate_feedback(skill_overlap, missing_skills):
    level = get_match_level(skill_overlap)

    return {
        "match_level": level,
        "missing_skills": missing_skills[:10]
    }
