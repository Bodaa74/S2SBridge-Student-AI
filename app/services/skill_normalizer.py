"""Exact + alias skill normalization (semantic matching comes later)."""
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
    def __init__(self, catalog_path: str):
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
        return self.alias.get(key)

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
