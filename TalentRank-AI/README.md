# 🎯 TalentRank AI

### Explainable Hybrid AI Candidate Discovery & Ranking Engine

**INDIA RUNS – Data & AI Challenge by Redrob**

---

## Executive Summary

TalentRank AI is a production-grade, offline, CPU-efficient intelligent candidate ranking system. It processes ~100,000 candidate profiles, understands job descriptions semantically, and ranks the **Top-100 best-fit candidates** using a 7-module hybrid AI architecture — all without any internet access, GPU, or LLM.

---

## 🏗️ Architecture

```
candidates.jsonl (~100K)
        │
        ▼ [ijson streaming — O(1) memory]
Stage 1: TF-IDF Sparse Retrieval
  └─→ Top-5,000 candidates retained
        │
        ▼
Stage 2: Intelligence Scoring (Top-5K only)
  ├─ Semantic Matcher      (35%) — Sentence Transformers
  ├─ Career Analyzer       (20%) — Progression, stability, gaps
  ├─ Experience Analyzer   (15%) — Bell-curve fit to JD range
  ├─ Behavioral Engine     (15%) — 23 Redrob signals
  ├─ Education Analyzer    (5%)  — Tier, degree, field
  ├─ Certification Score   (5%)  — Relevant certifications
  └─ Consistency Validator (5%)  — Timeline & data integrity
        │
        ▼
  Fraud Multiplier — Honeypot/anomaly penalty
        │
        ▼
Hybrid Weighted Score (all configurable via config.yaml)
        │
        ▼
heapq Top-100 Selection — O(n log k)
        │
        ▼
XAI Explanation Engine — Template-based, deterministic
        │
        ▼
submission.csv (exact hackathon format)
```

---

## 📁 Project Structure

```
TalentRank-AI/
├── config/
│   └── config.yaml              # All weights, thresholds — edit here
├── models/
│   └── all-MiniLM-L6-v2/       # Downloaded once via setup_models.py
├── data/                        # Place hackathon data files here
├── parser/
│   ├── job_parser.py            # JD → structured requirements
│   └── skill_taxonomy.py        # 200+ skill ontology / synonyms
├── retrieval/
│   ├── candidate_streamer.py    # ijson streaming
│   └── sparse_retriever.py      # Stage 1 TF-IDF
├── semantic/
│   └── semantic_matcher.py      # Stage 2 embeddings
├── career/
│   └── career_analyzer.py       # Career intelligence
├── experience/
│   └── experience_analyzer.py   # Experience fit scoring
├── education/
│   └── education_analyzer.py    # Education + certification
├── behavior/
│   └── behavioral_engine.py     # 23 Redrob signals
├── validator/
│   └── consistency_validator.py # Profile integrity
├── fraud_detection/
│   └── honeypot_detector.py     # Fraud / anomaly detection
├── ranking/
│   ├── hybrid_scorer.py         # Weighted fusion
│   └── top_k_ranker.py          # heapq Top-100
├── explainability/
│   └── explanation_engine.py    # XAI template engine
├── output/
│   └── submission_writer.py     # CSV output + validation
├── utils/
│   ├── logger.py
│   ├── normalizer.py
│   └── helpers.py
├── tests/                       # pytest unit tests
├── app.py                       # Streamlit demo
├── rank.py                      # 🚀 Main entry point
├── setup_models.py              # One-time model download
└── requirements.txt
```

---

## ⚡ Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Download Models (One-Time Setup)

```bash
python setup_models.py
```

This downloads `all-MiniLM-L6-v2` (~80MB) to `models/` and the spaCy NER model.
**No internet is needed after this step.**

### 3. Place Data Files

Copy the hackathon data files into the `data/` directory:

```
data/
├── candidates.jsonl       # ~487MB main dataset
├── job_description.docx   # Target job description
└── sample_candidates.json # Small sample for testing
```

### 4. Run Ranking

```bash
# Full dataset ranking (reproduce command for submission)
python rank.py --candidates ./data/candidates.jsonl --out ./output/submission.csv

# Test with sample candidates
python rank.py --candidates ./data/sample_candidates.json --out ./output/test_submission.csv

# Full options
python rank.py \
  --candidates ./data/candidates.jsonl \
  --jd ./data/job_description.docx \
  --out ./output/submission.csv \
  --config ./config/config.yaml
```

### 5. Validate Submission

```bash
python validate_submission.py output/submission.csv
```

### 6. Run Tests

```bash
pytest tests/ -v
```

### 7. Launch Demo App

```bash
streamlit run app.py
```

---

## ⚙️ Configuration

All scoring weights and thresholds are in [`config/config.yaml`](config/config.yaml).

```yaml
scoring_weights:
  semantic: 0.35        # Semantic skill matching (35%)
  career: 0.20          # Career intelligence (20%)
  experience: 0.15      # Experience fit (15%)
  behavior: 0.15        # Behavioral signals (15%)
  education: 0.05       # Education quality (5%)
  certification: 0.05   # Certifications (5%)
  consistency: 0.05     # Profile integrity (5%)
```

**Modify weights** without touching source code. They auto-normalize if they don't sum to 1.0.

---

## 🧠 Intelligence Modules

### 1. Semantic Matcher (35%)
Uses `all-MiniLM-L6-v2` sentence transformer to compute cosine similarity between JD skills and candidate profile text. Recognizes related skills (PyTorch → Deep Learning) via the skill taxonomy.

### 2. Career Intelligence (20%)
Analyzes career progression, employment stability, industry relevance, leadership experience, and employment gaps. Rewards upward trajectories and penalizes frequent job hopping.

### 3. Experience Analyzer (15%)
Bell-curve scoring: perfect fit within JD range = 1.0, overqualified = 0.6-0.9, underqualified = graduated penalty.

### 4. Behavioral Engine (15%)
Processes all 23 Redrob platform signals including: open_to_work, recruiter_response_rate, interview_completion_rate, notice_period_days, github_activity_score, and profile_completeness_score.

### 5. Education Analyzer (5% + 5%)
Scores degree level (PhD → Diploma), field relevance (CS/AI > unrelated), institution tier (tier_1 > tier_4), and relevant certifications.

### 6. Consistency Validator (5%)
Detects: employment overlaps, experience claim mismatches, education timeline violations, skill duration inflation.

### 7. Fraud / Honeypot Detector (Multiplier)
Rules-based detection of: skill flooding, expert claims with low experience, certification stuffing, keyword density anomalies. Applies graduated score multiplier.

---

## 📊 Performance Targets

| Stage | Target Time |
|---|---|
| JD Parsing | < 2 seconds |
| Stage 1 TF-IDF (100K candidates) | < 60 seconds |
| Stage 2 Semantic (5K candidates) | < 120 seconds |
| Intelligence Modules (5K) | < 60 seconds |
| Scoring + Ranking | < 10 seconds |
| **Total** | **< 4 minutes** |

**Memory**: Peak ~1-2 GB (well within 16 GB limit)

---

## 🔒 Hackathon Constraints Compliance

| Constraint | Implementation |
|---|---|
| Offline only | Model stored in `models/`, no API calls |
| No GPU | CPU-only inference via `sentence-transformers` |
| < 16 GB RAM | ijson streaming, batch processing, heap-based ranking |
| < 5 minutes | Two-stage retrieval reduces 100K → 5K before embeddings |
| Deterministic | All algorithms are deterministic given same inputs |
| Reproducible | Single `python rank.py ...` command |

---

## 💡 Explainable AI

Every ranked candidate receives a transparent reasoning text:

> *"Excellent semantic match with AI Engineer role. 6.8 years experience (ideal experience range). Skills: Python, TensorFlow, Docker. Actively looking; high response rate (82%). Active GitHub contributor. 15d notice period. Strong educational background."*

No LLMs. Pure deterministic templates based on actual scores and profile data.

---

## 🧪 Testing

```bash
pytest tests/ -v --tb=short

# With coverage
pytest tests/ --cov=. --cov-report=term-missing
```

Tests cover: JD parsing, career analysis, consistency validation, hybrid scoring, Top-K ranking, and submission format.

---

## 📋 Submission Metadata

Fill in [`submission_metadata.yaml`](../data/submission_metadata_template.yaml) with:

```yaml
reproduce_command: "python rank.py --candidates ./data/candidates.jsonl --out ./output/submission.csv"
compute:
  uses_gpu_for_inference: false
  has_network_during_ranking: false
```

---

## 🔭 Future Enhancements

- Learning-to-Rank with historical hiring data
- Recruiter feedback adaptive weight tuning
- Fairness & bias monitoring
- Multi-language JD support
- Skill gap analysis per candidate

---

## 📄 License

Built for the INDIA RUNS – Data & AI Challenge by Redrob.
