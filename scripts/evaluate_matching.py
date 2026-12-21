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


EXTRA_CASES = [
    ("exact", "Python", "TEST-SKILL-002"),
    ("alias", "JS", "TEST-SKILL-001"),
    ("alias", "ECMAScript", "TEST-SKILL-001"),
    ("alias", "Python3", "TEST-SKILL-002"),
    ("alias", "Py", "TEST-SKILL-002"),
    ("spelling", "  MACHINE   LEARNING ", "TEST-SKILL-003"),
    ("spelling", "javascript", "TEST-SKILL-001"),
    ("meaning", "training algorithms to classify unseen examples", "TEST-SKILL-003"),
    ("meaning", "learning patterns to forecast future outcomes", "TEST-SKILL-003"),
    ("meaning", "programming in the language used for browser scripting", "TEST-SKILL-001"),
    ("meaning", "writing programs in the Python programming language", "TEST-SKILL-002"),
    ("unknown", "Kubernetes", None),
    ("unknown", "Microsoft Excel", None),
    ("unknown", "graphic design and illustration", None),
    ("unknown", "relational database administration", None),
    ("unknown", "training employees in workplace safety", None),
    ("unknown", "C++", None),
    ("unknown", "C#", None),
    ("ambiguous", " r ", None),
    ("ambiguous", "", None),
]


def evaluate(normalizer, cases, title):
    print(f"\n{title}")
    tp = fp = fn = passed = 0
    for category, text, expected in cases:
        actual = normalizer.match(text)
        correct = actual == expected
        passed += int(correct)
        tp += int(correct and expected is not None)
        fp += int(not correct and actual is not None)
        fn += int(not correct and expected is not None)
        print(f"{'PASS' if correct else 'MISS'} [{category}] {text}: expected={expected or 'unmatched'} actual={actual or 'unmatched'}")
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    print(f"Matched expectations: {passed}/{len(cases)}")
    print(f"TP={tp} FP={fp} FN={fn}")
    print(f"Precision={precision:.4f} Recall={recall:.4f} F1={f1:.4f}")


def main():
    normalizer = SkillNormalizer(str(CATALOG), semantic=True, threshold=0.45)
    evaluate(normalizer, CASES, "Original calibration cases")
    evaluate(normalizer, EXTRA_CASES, "Additional exploratory cases")


if __name__ == "__main__":
    main()
