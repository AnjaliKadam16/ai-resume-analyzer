# AI Resume Analyzer

A Streamlit web application that compares a resume (PDF/DOCX) against a job description and reports match quality, missing skills, and improvement suggestions.

## Features

- Upload resume (**PDF** or **DOCX**)
- Paste job description
- **Resume score** (0–100)
- **Matching percentage** (skill + semantic similarity)
- **Missing skills** vs job description
- **Matched skills** list
- **Actionable suggestions** for improvement

## Tech stack

| Layer | Technology |
|-------|------------|
| UI | Streamlit |
| PDF parsing | PyPDF2 |
| DOCX parsing | python-docx |
| NLP | NLTK, spaCy (optional `en_core_web_sm`) |
| Similarity | scikit-learn (TF-IDF + cosine similarity) |

## Setup

```bash
cd "AI Resume Analyzser"
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
python -m nltk.downloader punkt punkt_tab stopwords wordnet averaged_perceptron_tagger
```

## Run

```bash
streamlit run app.py
```

Open the URL shown in the terminal (usually `http://localhost:8501`).

## Project structure

```
AI Resume Analyzser/
├── app.py                 # Streamlit UI
├── requirements.txt
├── resume_analyzer/
│   ├── extractor.py       # PDF/DOCX text extraction
│   ├── skills.py          # Skill lexicon & detection
│   ├── nlp_processor.py   # NLTK & spaCy helpers
│   └── matcher.py         # Scoring & suggestions
└── README.md
```

## Interview talking points (e.g. Comau)

1. **Pipeline**: upload → extract text → NLP preprocess → skill extraction → TF-IDF similarity → weighted score.
2. **Why TF-IDF**: lightweight, explainable, no API keys; good baseline for document similarity.
3. **Skill lexicon**: includes manufacturing/automation terms (PLC, robotics, SCADA) relevant to industrial employers.
4. **Extensions**: LLM-based rewriting, ATS PDF parsing, multi-language resumes, user-defined skill lists.

## License

MIT — use freely for portfolio and interviews.
