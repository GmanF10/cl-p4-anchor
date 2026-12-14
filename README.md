# cl-p4-anchor

An append-only, hash-chained ledger of promotion decisions. It is the public **anchor** for an approval system whose content (code, patches, renders, approvals) lives elsewhere. This repository holds only `heads.jsonl`: hashes, counters, short identifiers and timestamps.

## What `heads.jsonl` contains

One JSON object per line. Each line records one entry and the entry's hash (`head`).

**Genesis** (line 0, written once):

| Field | Meaning |
|---|---|
| `seq` | 0 |
| `prev` | 64 zeros |
| `kind` | `"genesis"` |
| `trust_root_sha256` | SHA-256 of the file listing the trusted public signing key(s) |
| `approver` | label of the approving principal (for example `owner`) |
| `label` | release label, `TEST` or `REAL` |
| `at` | UTC time, `YYYY-MM-DDTHH:MM:SSZ` |

**Promotion** (one line per accepted promotion):

| Field | Meaning |
|---|---|
| `seq` | line number, counting from 0 |
| `prev` | `head` of the previous line |
| `kind` | `"promotion"` |
| `run_id` | SHA-256 of the run's first event line |
| `review` | review identifier inside the run (for example `review-01`) |
| `manifest_sha256`, `patch_sha256`, `png_sha256` | SHA-256 of the review manifest, the patch and the rendered PNG |
| `approval_sha256`, `decision_sha256` | SHA-256 of the signed approval and decision records |
| `kgi` | SHA-256 of the signed release manifest (identifies the verified code) |
| `counter` | decision counter, strictly increasing across promotions |
| `at` | UTC time the promotion was recorded |

**Not contained:** no source code, patches, images, wording, file names, file paths, host names, e-mail addresses or keys. A SHA-256 hash cannot be turned back into the data it was computed from. Anyone can see that promotions happened and when; nobody can see what was approved.

Git commits that add lines use the author `cl-p4-verifier <verifier@box.invalid>` and messages `genesis` or `promotion <seq> <first 12 hex of the line's SHA-256>`.

## How the chain works

Canonical JSON means `json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)` encoded as ASCII.

1. A line is the canonical JSON of `{"entry": <entry>, "head": <head>}`.
2. `head` = SHA-256 (hex) of the canonical JSON of `entry`.
3. `entry.prev` = `head` of the previous line. For the genesis line it is 64 zeros.
4. `entry.seq` = the line number, starting at 0.
5. Line 0 is the only line with `kind` = `"genesis"`.

Because every entry contains the previous head, changing, removing or reordering any earlier line breaks every later link.

## Verify it

```bash
git clone https://github.com/GmanF10/cl-p4-anchor.git
cd cl-p4-anchor
python3 verify_chain.py heads.jsonl
```

`verify_chain.py` uses only the Python standard library. It prints `OK: <n> lines (...); head <sha256>` and exits 0, or prints `FAIL: <reason>` and exits nonzero.

To see that the file only ever grew, check that each commit adds lines and never changes earlier ones:

```bash
git log --format='%H %cI %s' -- heads.jsonl
```

## Threat model

**What protects the history**
- The writer only appends. Each promotion is one new commit pushed as a fast-forward.
- Branch protection on `main` is meant to block force-pushes and branch deletion, so that published commits cannot be replaced through the normal push path. This only holds while that protection is enabled.
- The genesis line pins `trust_root_sha256`. The verifier refuses to promote if the trusted key file on its machine no longer matches that pin.

**What the anchor proves**
- The entries form an unbroken chain, and each head commits to all earlier entries.
- A head you recorded earlier (for example noted or screenshotted) lets you detect later that the chain up to that point changed.

**What it does not prove**
- The chain check alone proves only internal consistency. Someone who can rewrite the repository *and* is not stopped by branch protection could rebuild a valid-looking chain. Protection depends on the hosting settings staying in force; repository administrators control those settings.
- The anchor does not prove that a decision was correct, only that this hash was recorded at that point.
- The anchor does not hold signatures. Signatures live with the approval system; the anchor records their hashes.
- Anyone with push access could append unwanted lines. That stops promotions (the verifier fails closed) and is visible in the history, but it is a denial-of-service risk, not a silent rewrite.

## Reuse this pattern

1. Keep content private; publish only hashes of the records you want to be able to prove later.
2. Chain each entry to the previous head with canonical JSON and SHA-256, and number entries by sequence.
3. Pin your trust root in the genesis entry.
4. Write with a key that can push only to this repository, and protect the branch against force-push and deletion.
5. Publish a small dependency-free checker, and encourage readers to record heads they care about outside the repository.

The format is described in [`SCHEMA.md`](SCHEMA.md) and [`heads.schema.json`](heads.schema.json).

## License

MIT. See [`LICENSE`](LICENSE).
