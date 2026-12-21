# Decisions to confirm

| # | Decision | Current default | Who to confirm with |
|---|----------|-----------------|---------------------|
| 1 | JSON contract (field names, `failed` + `error`) | Proposed in `app/schemas/student.py` | Omar, Sohila |
| 2 | Catalog IDs: real ESCO URIs or internal IDs | TEST IDs for now | Rawan, Salma |
| 3 | Arabic CVs in scope? | Unknown. all-MiniLM-L6-v2 is English-oriented, so Arabic may need a multilingual model | Team / doctor |
| 4 | Ambiguous skills (R, Go...) | Left `unmatched`, never guessed | Team |
| 5 | First review matching | Exact + alias only, embeddings later | Done |
