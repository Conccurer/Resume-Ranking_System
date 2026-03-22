from .preprocessing import clean_resume, clean_job_description
from .embedding import embed_text
from .features import (
    analyze_skill_match,
    build_skill_terms,
    cosine_sim,
    load_skill_aliases,
    load_skills_list,
)
from .models import predict_all, predict_all_with_debug
from .ensemble import final_score as compute_final_score
from .explain import generate_feedback, get_match_level
from .gemini_suggestions import generate_resume_suggestions

import os

# Load skills list
skills_path = os.path.join(os.path.dirname(__file__), "..", "data", "skills_list.txt")
aliases_path = os.path.join(os.path.dirname(__file__), "..", "data", "skill_aliases.json")
with open(skills_path, "r", encoding="utf-8") as f:
    SKILLS = load_skills_list(f.readlines())
SKILL_ALIASES = load_skill_aliases(aliases_path)
SKILL_TERMS = build_skill_terms(SKILLS, SKILL_ALIASES)


def rank_resume(jd_text, resume_text):
    result = _build_ranking_result(jd_text, resume_text, include_debug=False)
    return result


def rank_resume_debug(jd_text, resume_text):
    return _build_ranking_result(jd_text, resume_text, include_debug=True)


def _build_ranking_result(jd_text, resume_text, include_debug=False):
    jd_clean = clean_job_description(jd_text)
    resume_clean = clean_resume(resume_text)

    jd_vec = embed_text(jd_clean)
    resume_vec = embed_text(resume_clean)

    semantic_sim = cosine_sim(jd_vec, resume_vec)
    skill_analysis = analyze_skill_match(resume_text, jd_text, SKILL_TERMS)
    skill_score = skill_analysis["weighted_score"]
    missing = skill_analysis["missing_all"]
    exact_matched_skills = skill_analysis["matched_all"]
    partially_matched_skills = skill_analysis["partial_all"]

    # Feature vector must match training
    jd_len = len(jd_clean.split())
    resume_len = len(resume_clean.split())

    # Normalize lengths (simple but effective)
    jd_len_norm = jd_len / 1000
    resume_len_norm = resume_len / 1000
    features = (
    list(jd_vec) +
    list(resume_vec) +
    list(abs(jd_vec - resume_vec)) +
    [semantic_sim, skill_score, jd_len_norm, resume_len_norm]
    )


    model_scores = predict_all(features)
    final_score = compute_final_score(
        model_scores,
        semantic_sim,
        skill_score,
        required_coverage=skill_analysis["required_coverage"],
        preferred_coverage=skill_analysis["preferred_coverage"],
    )

    feedback = generate_feedback(skill_score, missing)
    final_match_level = get_match_level(final_score)
    suggestions = generate_resume_suggestions(
        jd_text=jd_clean,
        resume_text=resume_clean,
        missing_skills=skill_analysis["missing_required"] + skill_analysis["missing_preferred"],
        partially_covered_skills=skill_analysis["partial_required"] + skill_analysis["partial_preferred"],
        match_level=final_match_level,
    )

    result = {
    "final_score": float(final_score),
    "model_scores": {
        "linear": float(model_scores["linear"]),
        "rf": float(model_scores["rf"]),
        "mlp": float(model_scores["mlp"]),
        "ensemble": float(final_score)
    },
    "similarity": {
        "semantic": float(semantic_sim),
        "skill_overlap": float(skill_score),
        "required_coverage": float(skill_analysis["required_coverage"]),
        "preferred_coverage": float(skill_analysis["preferred_coverage"]),
    },
    "score_band": final_match_level,
    "missing_skills": missing,
    "matched_skills": exact_matched_skills,
    "partially_matched_skills": partially_matched_skills,
    "missing_required_skills": skill_analysis["missing_required"],
    "missing_preferred_skills": skill_analysis["missing_preferred"],
    "matched_required_skills": skill_analysis["matched_required"],
    "matched_preferred_skills": skill_analysis["matched_preferred"],
    "partially_matched_required_skills": skill_analysis["partial_required"],
    "partially_matched_preferred_skills": skill_analysis["partial_preferred"],
    "jd_skill_buckets": {
        "required": skill_analysis["required_skills"],
        "preferred": skill_analysis["preferred_skills"],
    },
    "feedback": {
        **feedback,
        "match_level": final_match_level,
    },
    "suggestions": suggestions
    }

    if include_debug:
        debug_info = predict_all_with_debug(features)
        result["debug"] = {
            **debug_info,
            "text_summary": {
                "jd_word_count": jd_len,
                "resume_word_count": resume_len,
                "missing_skill_count": len(missing),
                "matched_skill_count": len(exact_matched_skills),
                "partial_skill_count": len(partially_matched_skills),
                "required_skill_count": len(skill_analysis["required_skills"]),
                "preferred_skill_count": len(skill_analysis["preferred_skills"]),
            },
            "skills": {
                "matched": exact_matched_skills,
                "partial": partially_matched_skills,
                "missing": missing,
                "matched_required": skill_analysis["matched_required"],
                "matched_preferred": skill_analysis["matched_preferred"],
                "partial_required": skill_analysis["partial_required"],
                "partial_preferred": skill_analysis["partial_preferred"],
                "missing_required": skill_analysis["missing_required"],
                "missing_preferred": skill_analysis["missing_preferred"],
            },
            "cleaned_text_preview": {
                "jd": jd_clean[:1000],
                "resume": resume_clean[:1000],
            },
            "scoring": {
                "raw_ml_ensemble": float(
                    0.2 * model_scores["linear"] +
                    0.35 * model_scores["rf"] +
                    0.45 * model_scores["mlp"]
                ),
                "calibrated_final_score": float(final_score),
            },
        }

    return result
