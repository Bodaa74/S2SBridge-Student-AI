"""New exploratory holdout; do not tune on these cases and report them as independent."""
import argparse
from pathlib import Path
from app.services.skill_normalizer import SkillNormalizer
from scripts.evaluate_matching import CATALOG, evaluate

CASES = [
    ("exact", "PYTHON", "TEST-SKILL-002"),
    ("alias", " js ", "TEST-SKILL-001"),
    ("meaning", "developing interactive websites with client side code", "TEST-SKILL-001"),
    ("meaning", "adding dynamic behavior to web pages", "TEST-SKILL-001"),
    ("meaning", "automating repetitive tasks with Python scripts", "TEST-SKILL-002"),
    ("meaning", "estimating future values from historical observations", "TEST-SKILL-003"),
    ("meaning", "learning a decision rule from labeled observations", "TEST-SKILL-003"),
    ("meaning", "fitting a model that generalizes to new samples", "TEST-SKILL-003"),
    ("unknown", "Java programming language", None),
    ("unknown", "HTML markup", None),
    ("unknown", "CSS styling", None),
    ("unknown", "manual software testing", None),
    ("unknown", "financial forecasting in spreadsheets", None),
    ("unknown", "database query optimization", None),
    ("unknown", "training new team members", None),
    ("unknown", "project management", None),
    ("unknown", "statistical hypothesis testing", None),
    ("unknown", "network security monitoring", None),
    ("ambiguous", "R", None),
    ("unknown", "Rust", None),
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache-dir", type=Path, default=None)
    args = parser.parse_args()
    normalizer = SkillNormalizer(str(CATALOG), semantic=True, threshold=0.45,
                                 margin=0.10, cache_dir=args.cache_dir)
    evaluate(normalizer, CASES, "Exploratory holdout (20 new cases)")


if __name__ == "__main__":
    main()
