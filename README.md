# 🧠 Smart Resume AI v3

**ML-Powered ATS Resume Analyzer & Builder**

A data science-style resume intelligence platform using semantic matching, TF-IDF cosine similarity, and dataset-driven skill scoring — not simple keyword lookup.

---

## 🚀 What's New in v3

| Feature | Old (v2) | New (v3) |
|---------|----------|----------|
| Skill matching | Exact keyword search | ML semantic matching + alias expansion |
| Keywords dataset | Hardcoded in code | Structured `skills_dataset.py` |
| Roles dataset | Only "Software Engineer" | 12 roles with full profiles |
| Keyword score | Often falsely low | TF-IDF + semantic cosine similarity |
| No JD upload | Gave wrong score | Graceful fallback with warning |
| Resume Builder | Word document | HTML preview + PDF/HTML export |
| Dashboard | Broken sections | Fully working with all panels |
| Score Booster | Static tips only | Live AI-ranked improvement list |
| AI Optimizer | Partial tab issues | All 4 tabs fully working |

---

## 📁 Project Structure

```
smart_resume_ai/
├── app.py                        # Main Streamlit entry point
├── requirements.txt
├── setup.sh
│
├── data/
│   └── skills_dataset.py         # ← ML dataset: skills taxonomy, role profiles, synonyms
│
├── backend/
│   ├── ats_analyzer.py           # ← ML scoring engine (semantic + TF-IDF)
│   ├── resume_parser.py          # PDF/DOCX text extraction
│   ├── pdf_generator.py          # PDF builder
│   └── auth.py
│
├── database/
│   └── db_manager.py             # SQLite/MongoDB manager
│
└── frontend/pages/
    ├── home.py
    ├── analyzer.py               # ← ML-powered analyzer with JD fallback
    ├── builder.py                # ← HTML template preview + export
    ├── optimizer.py              # ← All 4 tabs working, live score booster
    └── dashboard.py              # ← Full working dashboard
```

---

## 🧠 ML Architecture

### Skill Matching (not keyword search)
1. **Alias Expansion** — "pytorch" matches "torch", "scikit-learn" matches "sklearn"
2. **TF-IDF Cosine Similarity** — document-level semantic similarity
3. **Semantic Group Matching** — if JD has "aws", resume with "cloud computing" gets partial credit
4. **Weighted Scoring** — critical skills count 5x more than nice-to-haves

### Scoring Formula
```
Overall = Keywords×0.30 + Skills×0.30 + ATS×0.20 + Experience×0.12 + Necessities×0.08
```

### Dataset-Driven (not hardcoded)
All skills, roles, synonyms, and industry tips live in `data/skills_dataset.py` as Python dicts — structured like a data science dataset for easy extension.

---

## ⚡ Quick Start

```bash
# Install
pip install -r requirements.txt
python -m spacy download en_core_web_sm

# Run
streamlit run app.py
```

---

## 🎯 Supported Roles

- Software Engineer / Senior Software Engineer
- Data Scientist / Machine Learning Engineer / Data Engineer
- Frontend / Backend / Full Stack Developer
- DevOps Engineer
- Product Manager
- UX Designer
- Cybersecurity Analyst
- Mobile Developer

---

## 📊 Score Breakdown

| Score | Meaning |
|-------|---------|
| 80–100% | Excellent match |
| 65–79% | Strong — minor gaps |
| 50–64% | Fair — needs improvement |
| < 50% | Significant gaps |
