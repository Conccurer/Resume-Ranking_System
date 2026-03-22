from .models import ensemble_predict

def final_score(
    model_scores,
    semantic_similarity,
    skill_overlap,
    required_coverage=None,
    preferred_coverage=None,
):
    raw_ml_score = ensemble_predict(model_scores)
    required_coverage = skill_overlap if required_coverage is None else required_coverage
    preferred_coverage = skill_overlap if preferred_coverage is None else preferred_coverage

    # Production score:
    # keep the learned ensemble as a supporting signal, but weight required
    # skills much higher than preferred skills so the output behaves more like
    # recruiter review than raw keyword overlap.
    calibrated = (
        0.15 * raw_ml_score +
        0.30 * semantic_similarity +
        0.40 * required_coverage +
        0.10 * preferred_coverage +
        0.05 * skill_overlap
    )

    # Reward candidates who cover the core must-have stack even when they miss
    # some optional tooling.
    if required_coverage >= 0.80 and semantic_similarity >= 0.60:
        calibrated += 0.10
    elif required_coverage >= 0.70 and semantic_similarity >= 0.55:
        calibrated += 0.07
    elif required_coverage >= 0.60 and semantic_similarity >= 0.50:
        calibrated += 0.04

    if preferred_coverage >= 0.60:
        calibrated += 0.03
    elif preferred_coverage >= 0.40:
        calibrated += 0.015

    return max(0.0, min(0.95, calibrated))

