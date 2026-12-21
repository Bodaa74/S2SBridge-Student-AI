"""Evaluate skill matching on a small, labeled demo catalog sample."""

from pathlib import Path

from app.services.skill_normalizer import SkillNormalizer


CATALOG = Path(__file__).resolve().parents[1] / "app/data/skills_catalog.json"

CASES = [
    ("exact", "JavaScript", "TEST-SKILL-001"),
    ("alias", "ML", "TEST-SKILL-003"),
    ("spelling", "machine-learning", "TEST-SKILL-003"),
    ("meaning", "building predictive models from training data", "TEST-SKILL-003"),
    ("unknown", "ZorvexTool99", None),
    ("ambiguous", "R", None),
]


def main():
    normalizer = SkillNormalizer(str(CATALOG), semantic=True, threshold=0.45)
    passed = 0
    for category, text, expected in CASES:
        actual = normalizer.match(text)
        correct = actual == expected
        passed += int(correct)
        print(
            f"{'PASS' if correct else 'MISS'} [{category}] {text}\n"
            f"  expected={expected or 'unmatched'}  actual={actual or 'unmatched'}"
        )

    print(f"\nMatched expectations: {passed}/{len(CASES)}")


if __name__ == "__main__":
    main()
