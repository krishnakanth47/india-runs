# Data Directory

Place the following hackathon data files here:

| File | Description | Size |
|---|---|---|
| `candidates.jsonl` | Main candidate dataset | ~487 MB |
| `job_description.docx` | Target job description | ~40 KB |
| `sample_candidates.json` | Small sample (~25 candidates) for testing | ~300 KB |
| `candidate_schema.json` | JSON schema reference | ~9 KB |

## Source

All files provided by the Redrob INDIA RUNS Data & AI Challenge organizers.

## Quick Test

After placing files, run:
```bash
python rank.py --candidates data/sample_candidates.json --out output/test_submission.csv
```
