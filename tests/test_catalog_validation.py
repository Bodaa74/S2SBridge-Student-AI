import json
import pytest
from app.services.skill_normalizer import SkillNormalizer


def build(tmp_path, skills):
    path = tmp_path / "catalog.json"
    path.write_text(json.dumps({"skills": skills}), encoding="utf-8")
    return SkillNormalizer(str(path))


def test_duplicate_identical(tmp_path):
    skill = {"skill_id": "a", "name": "Python"}
    assert len(build(tmp_path, [skill, skill]).by_id) == 1


def test_duplicate_conflicting(tmp_path):
    with pytest.raises(ValueError, match="duplicate"):
        build(tmp_path, [{"skill_id": "a", "name": "Python"},
                         {"skill_id": "a", "name": "Java"}])


def test_alias_collision(tmp_path):
    n = build(tmp_path, [{"skill_id": "a", "name": "Alpha", "aliases": ["Shared"]},
                         {"skill_id": "b", "name": "Beta", "aliases": ["shared"]}])
    assert n.match("SHARED") is None
    assert n.match("Alpha") == "a"


def test_name_alias_collision(tmp_path):
    n = build(tmp_path, [{"skill_id": "a", "name": "Alpha"},
                         {"skill_id": "b", "name": "Beta", "aliases": ["Alpha"]}])
    assert n.match("Alpha") is None


def test_invalid_aliases(tmp_path):
    with pytest.raises(ValueError, match="aliases"):
        build(tmp_path, [{"skill_id": "a", "name": "Alpha", "aliases": "bad"}])


def test_duplicate_name(tmp_path):
    n = build(tmp_path, [{"skill_id": "a", "name": "Alpha"},
                         {"skill_id": "b", "name": "alpha"}])
    assert n.match("Alpha") is None
