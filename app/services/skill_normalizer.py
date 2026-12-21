"""Exact, alias and optional semantic skill normalization."""
import hashlib
import json
import os
import tempfile
import re
from pathlib import Path
from typing import Dict, List, Optional

from app.schemas.student import (
    ExtractedSkill,
    ExtractionStatus,
    NormalizationResult,
    NormalizedSkill,
)


def clean(text: str) -> str:
    """Lowercase, trim, collapse spaces. Punctuation inside names (C++, C#, .NET) is kept."""
    return re.sub(r"\s+", " ", text.strip().lower())


class SkillNormalizer:
    def __init__(self, catalog_path: str, semantic: bool = False, threshold: float = 0.55, margin: float = 0.10, cache_dir: Optional[str] = None):
        self.cache_dir = Path(cache_dir) if cache_dir else None
        self.semantic = semantic
        self.threshold = threshold
        self.margin = margin
        self._model = None
        self._vectors = None
        data = json.loads(Path(catalog_path).read_text(encoding="utf-8"))
        self.by_id: Dict[str, dict] = {}
        self.exact: Dict[str, str] = {}
        self.alias: Dict[str, str] = {}
        self.ambiguous: set = set()
        if not isinstance(data, dict) or not isinstance(data.get("skills"), list):
            raise ValueError("Catalog must contain a skills list")
        claims = {}
        for s in data["skills"]:
            if not isinstance(s, dict):
                raise ValueError("Each skill must be an object")
            for field in ("skill_id", "name"):
                if not isinstance(s.get(field), str) or not s[field].strip():
                    raise ValueError(f"Invalid skill {field}")
            sid = s["skill_id"]
            if sid in self.by_id:
                if self.by_id[sid] == s:
                    continue
                raise ValueError(f"Conflicting duplicate skill ID: {sid}")
            for field in ("aliases", "ambiguous_aliases", "semantic_descriptions"):
                values = s.get(field, [])
                if not isinstance(values, list) or any(not isinstance(v, str) or not v.strip() for v in values):
                    raise ValueError(f"Invalid {field} for {sid}")
            if not isinstance(s.get("description", ""), str):
                raise ValueError(f"Invalid description for {sid}")
            self.by_id[sid] = s
            key = clean(s["name"])
            self.exact[key] = sid
            claims.setdefault(key, set()).add(sid)
            for alias in s.get("aliases", []):
                key = clean(alias)
                self.alias[key] = sid
                claims.setdefault(key, set()).add(sid)
            self.ambiguous.update(clean(a) for a in s.get("ambiguous_aliases", []))
        self.ambiguous.update(key for key, ids in claims.items() if len(ids) > 1)
        for key in self.ambiguous:
            self.exact.pop(key, None)
            self.alias.pop(key, None)

    def match(self, name: str) -> Optional[str]:
        key = clean(name)
        if key in self.ambiguous:
            return None  # never force a guess; stays unmatched
        if key in self.exact:
            return self.exact[key]
        if key in self.alias:
            return self.alias[key]
        if not self.semantic or len(key.split()) < 2:
            return None
        return self._semantic_match(key)

    def _semantic_match(self, key: str) -> Optional[str]:
        from sentence_transformers import SentenceTransformer
        if self._model is None:
            ids, texts = [], []
            for sid, skill in self.by_id.items():
                if clean(skill["name"]) in self.ambiguous:
                    continue
                descriptions = [skill.get("description", "")] + skill.get("semantic_descriptions", [])
                for description in dict.fromkeys(descriptions):
                    ids.append(sid)
                    texts.append(skill["name"] + ". " + description)
            if not ids:
                return None
            model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
            vectors = self._catalog_vectors(model, ids, texts)
            self._ids, self._vectors, self._model = ids, vectors, model
        if not self._ids:
            return None
        query = self._model.encode(key, normalize_embeddings=True)
        scores = self._vectors @ query
        by_skill = {}
        for sid, score in zip(self._ids, scores):
            by_skill[sid] = max(by_skill.get(sid, -1.0), float(score))
        ranked = sorted(by_skill.items(), key=lambda item: item[1], reverse=True)
        best, score = ranked[0]
        if score < self.threshold:
            return None
        if len(ranked) > 1 and score - ranked[1][1] < self.margin:
            return None
        return best

    def _catalog_vectors(self, model, ids, texts):
        import numpy as np
        if self.cache_dir is None:
            return model.encode(texts, normalize_embeddings=True)
        key = hashlib.sha256(json.dumps(
            ["all-MiniLM-L6-v2", "normalized-v1", ids, texts],
            ensure_ascii=False
        ).encode("utf-8")).hexdigest()
        path = self.cache_dir / (key + ".npy")
        try:
            vectors = np.load(path, allow_pickle=False)
            if (vectors.shape == (len(texts), model.get_sentence_embedding_dimension())
                    and np.issubdtype(vectors.dtype, np.floating)
                    and np.isfinite(vectors).all()
                    and np.allclose(np.linalg.norm(vectors, axis=1), 1, atol=1e-4)):
                return vectors
        except (OSError, ValueError, EOFError):
            pass
        vectors = model.encode(texts, normalize_embeddings=True)
        temporary = None
        try:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=self.cache_dir, delete=False) as handle:
                temporary = Path(handle.name)
                np.save(handle, vectors, allow_pickle=False)
            os.replace(temporary, path)
        except OSError:
            pass
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
        return vectors

    def normalize(self, skills: List[ExtractedSkill]) -> NormalizationResult:
        grouped: Dict[str, List[str]] = {}
        unmatched: List[str] = []
        for sk in skills:
            sid = self.match(sk.name)
            if sid is None:
                if sk.name not in unmatched:
                    unmatched.append(sk.name)
                continue
            ev = grouped.setdefault(sid, [])
            if sk.evidence and sk.evidence not in ev:
                ev.append(sk.evidence)
        out = [
            NormalizedSkill(skill_id=sid, name=self.by_id[sid]["name"], evidence=ev)
            for sid, ev in grouped.items()
        ]
        return NormalizationResult(
            extraction_status=ExtractionStatus.success, skills=out, unmatched=unmatched
        )
