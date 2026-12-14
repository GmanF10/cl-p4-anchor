# heads.jsonl format

Encoding: UTF-8/ASCII text, one canonical JSON object per line, LF line endings.
Canonical JSON: sorted keys, separators `,` and `:` with no spaces, non-ASCII escaped.

Every line has exactly two top-level keys:

```json
{"entry": { ... }, "head": "<64 lowercase hex>"}
```

`head` is the SHA-256 hex digest of the canonical JSON of `entry`.

## Common entry fields

| Field | Type | Rule |
|---|---|---|
| `seq` | integer | line number, starting at 0 |
| `prev` | string | previous line's `head`; 64 zeros on line 0 |
| `kind` | string | `"genesis"` on line 0, `"promotion"` afterwards |
| `at` | string | UTC timestamp `YYYY-MM-DDTHH:MM:SSZ` |

## Genesis entry (`seq` = 0)

```json
{"approver":"owner","at":"2026-01-01T00:00:00Z","kind":"genesis","label":"REAL","prev":"0000...0000","seq":0,"trust_root_sha256":"<sha256>"}
```

Additional fields: `trust_root_sha256` (SHA-256 of the trusted-signers file), `approver` (principal label), `label` (`TEST` or `REAL`).

## Promotion entry (`seq` >= 1)

```json
{"approval_sha256":"<sha256>","at":"2026-01-01T00:00:00Z","counter":1,"decision_sha256":"<sha256>","kgi":"<sha256>","kind":"promotion","manifest_sha256":"<sha256>","patch_sha256":"<sha256>","png_sha256":"<sha256>","prev":"<previous head>","review":"review-01","run_id":"<sha256>","seq":1}
```

All `*_sha256`, `kgi` and `run_id` values are 64 lowercase hex characters. `counter` is a positive integer that strictly increases across promotions. `review` is an identifier made of letters, digits and hyphens.

The checker [`verify_chain.py`](verify_chain.py) verifies the chain rules (canonical form, head, `seq`, `prev`, genesis placement). It does not check field types or the meaning of individual fields. A machine-readable description is in [`heads.schema.json`](heads.schema.json).
