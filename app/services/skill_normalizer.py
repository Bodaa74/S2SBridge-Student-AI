"""Exact, alias and optional semantic skill normalization."""
import json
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
    def __init__(self, catalog_path: str, semantic: bool = False, threshold: float = 0.55, margin: float = 0.10):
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
        for s in data["skills"]:
            self.by_id[s["skill_id"]] = s
            self.exact[clean(s["name"])] = s["skill_id"]
            for a in s.get("aliases", []):
                self.alias[clean(a)] = s["skill_id"]
            for a in s.get("ambiguous_aliases", []):
                self.ambiguous.add(clean(a))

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
            self._model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
            self._ids = [sid for sid, skill in self.by_id.items() if clean(skill['name']) not in self.ambiguous]
            if self._ids:
                self._vectors = self._model.encode([self.by_id[sid]['name'] + '. ' + self.by_id[sid].get('description', '') for sid in self._ids], normalize_embeddings=True)
        if not self._ids:
            return None
        query = self._model.encode(key, normalize_embeddings=True)
        scores = self._vectors @ query
        ranked = sorted(range(len(scores)), key=lambda i: float(scores[i]), reverse=True)
        best = ranked[0]
        if float(scores[best]) < self.threshold:
            return None
        if len(ranked) > 1 and float(scores[best] - scores[ranked[1]]) < self.margin:
            return None
        return self._ids[best]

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
