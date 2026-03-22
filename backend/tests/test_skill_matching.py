import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from inference.features import (
    analyze_skill_match,
    build_skill_terms,
    extract_section_slice,
    prepare_structured_lines,
    PREFERRED_SECTION_MARKERS,
    REQUIRED_SECTION_MARKERS,
    SECTION_END_MARKERS,
)


SKILLS = [
    "python",
    "sql",
    "tableau",
    "power bi",
    "dashboarding",
    "reporting",
    "data analysis",
    "probability",
    "data visualization",
    "google data studio",
    "aws",
    "spark",
    "excel",
    "pivot tables",
    "statistics",
    "machine learning",
]

ALIASES = {
    "powerbi": "power bi",
    "data studio": "google data studio",
}

SKILL_TERMS = build_skill_terms(SKILLS, ALIASES)


class SkillMatchingTests(unittest.TestCase):
    def test_prepare_structured_lines_splits_inline_headings(self):
        text = (
            "Data Analyst Role\n"
            "Requirements: Python, SQL, Tableau\n"
            "Preferred Qualifications: AWS, Spark\n"
            "Benefits: Remote"
        )
        lines = prepare_structured_lines(text)
        self.assertIn("requirements: python, sql, tableau", lines)
        self.assertIn("preferred qualifications: aws, spark", lines)

    def test_extract_section_slice_reads_required_and_preferred(self):
        text = (
            "Data Analyst Role\n"
            "Requirements: Python, SQL, Tableau\n"
            "Preferred Qualifications: AWS, Spark\n"
            "Benefits: Remote"
        )
        required = extract_section_slice(
            text,
            REQUIRED_SECTION_MARKERS,
            PREFERRED_SECTION_MARKERS + SECTION_END_MARKERS,
        )
        preferred = extract_section_slice(
            text,
            PREFERRED_SECTION_MARKERS,
            SECTION_END_MARKERS,
        )
        self.assertIn("python", required)
        self.assertIn("sql", required)
        self.assertIn("aws", preferred)
        self.assertIn("spark", preferred)

    def test_partial_matches_do_not_appear_as_exact_matches(self):
        jd_text = (
            "Requirements:\n"
            "- Data Visualization\n"
            "- Google Data Studio\n"
            "- Python\n"
            "- SQL\n"
            "Preferred Qualifications:\n"
            "- AWS\n"
        )
        resume_text = (
            "Built dashboards in Tableau and Power BI using Python and SQL. "
            "Created reporting views and interactive charts."
        )

        analysis = analyze_skill_match(resume_text, jd_text, SKILL_TERMS)

        self.assertIn("python", analysis["matched_required"])
        self.assertIn("sql", analysis["matched_required"])
        self.assertNotIn("data visualization", analysis["matched_required"])
        self.assertNotIn("google data studio", analysis["matched_required"])

        partial_skills = {item["skill"] for item in analysis["partial_required"]}
        self.assertIn("data visualization", partial_skills)
        self.assertIn("google data studio", partial_skills)

    def test_weighted_score_rewards_required_and_partial_coverage(self):
        jd_text = (
            "Requirements:\n"
            "- Python\n"
            "- SQL\n"
            "- Data Visualization\n"
            "- Statistics\n"
            "Preferred Qualifications:\n"
            "- AWS\n"
            "- Spark\n"
        )
        resume_text = (
            "Experienced with Python, SQL, Tableau, Power BI, data analysis, and probability."
        )

        analysis = analyze_skill_match(resume_text, jd_text, SKILL_TERMS)

        self.assertGreaterEqual(analysis["required_coverage"], 0.6)
        self.assertLess(analysis["preferred_coverage"], 0.1)
        self.assertGreaterEqual(analysis["weighted_score"], 0.5)


if __name__ == "__main__":
    unittest.main()
