import json
import numpy as np
from app.services.skill_normalizer import SkillNormalizer


class FakeModel:
    calls = 0

    def get_sentence_embedding_dimension(self):
        return 2

    def encode(self, texts, normalize_embeddings=True):
        self.calls += 1
        return np.tile([1.0, 0.0], (len(texts), 1))


def test_cache_reuse_and_invalidation(tmp_path):
    catalog = tmp_path / "catalog.json"
    catalog.write_text(json.dumps({"skills": []}), encoding="utf-8")
    model = FakeModel()
    for _ in range(2):
        n = SkillNormalizer(str(catalog), cache_dir=str(tmp_path / "cache"))
        n._catalog_vectors(model, ["a"], ["Alpha"])
    assert model.calls == 1
    n._catalog_vectors(model, ["a"], ["Changed"])
    assert model.calls == 2
