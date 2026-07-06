# Resume Screening Agent

An agent that takes a job description and a folder of resumes, and produces
a ranked, scored, explained shortlist — no manual reading required.

> **One sentence:** this agent takes a job description + a folder of resumes
> and produces a ranked CSV/JSON shortlist with a per-candidate score and
> plain-English reasoning.

Built for the Rooman 24-Hour AI Agent Challenge (Resume Screening Agent brief).

---

## What it does

1. Reads a job description (`.txt`, `.pdf`, or `.docx`).
2. Reads every resume in a folder (`.txt`, `.pdf`, `.docx` — mixed formats OK).
3. Extracts skills, education level, and years of experience from each resume.
4. Scores each resume against the JD using a weighted mix of NLP semantic
   similarity + rule-based skill/experience/education matching.
5. Ranks candidates best-to-worst, with a written reason for each score.
6. Writes `output/ranked_candidates.csv` and `output/ranked_candidates.json`.

No OpenAI/Anthropic API key required — the whole pipeline runs locally and
offline, in under a second for 12 resumes.

---

## Setup

Requires Python 3.9+.

```bash
git clone <this-repo-url>
cd resume-screening-agent
pip install -r requirements.txt
```

No API keys, no `.env` file, no internet connection needed to run the agent.

---

## Run it

The repo already ships with a sample job description and 12 sample resumes
(mixed `.txt` / `.pdf` / `.docx`) in `sample_data/`, so you can run it
immediately:

```bash
python -m app.main --jd sample_data/job_description.txt --resumes sample_data/resumes --out output
```

You'll see a leaderboard printed to the console, and two files written to
`output/`:

- `ranked_candidates.csv` — one row per candidate, sorted best-first
- `ranked_candidates.json` — same data, plus the JD requirements the agent
  extracted (useful for debugging *why* it scored things the way it did)

### Run it on your own data

```bash
python -m app.main --jd path/to/your_job_description.pdf --resumes path/to/your_resumes_folder --out output
```

The resumes folder can contain any mix of `.pdf`, `.docx`, and `.txt` files.

---

## Approach: how scoring works

Each candidate gets a `final_score` from 0–100, computed as:

```
final_score = 0.5 × semantic_similarity
            + 0.3 × skill_overlap
            + 0.1 × experience_fit
            + 0.1 × education_fit
```

| Component | How it's computed |
|---|---|
| **Semantic similarity** | TF-IDF vectorizes the JD and all resumes together (unigrams + bigrams), then computes cosine similarity between each resume and the JD. This is the "does this resume generally read like a match for this role" signal — it picks up on phrasing and context beyond exact keyword hits. |
| **Skill overlap** | A curated ~100-term skill vocabulary (languages, frameworks, cloud/infra, soft skills) is matched against both the JD and each resume using word-boundary regex. Score = `(matched skills) / (JD-required skills)`. |
| **Experience fit** | Years of experience are estimated two ways — explicit phrases like "5+ years", and summing date ranges in the work history (e.g. `2019–2023`) — then the larger estimate is compared against the JD's stated requirement. |
| **Education fit** | Highest degree level found in the resume (PhD > Master's > Bachelor's > Diploma > High School) compared against the JD's stated requirement. |

**Why TF-IDF instead of a transformer embedding model (e.g. Sentence-BERT)?**
It needs no model download, no GPU, and no API key — it runs instantly and
identically on any reviewer's machine. This trades some semantic nuance
(TF-IDF won't know "led a team" and "managed engineers" mean the same thing)
for reproducibility. See **Tradeoffs** below for what a v2 would add.

**Why not just ask an LLM to score each resume 0–100?**
That was the first design I considered, and it's a reasonable approach too —
but a bare LLM score is a black box and isn't guaranteed to be numerically
consistent between runs. This agent instead computes every sub-score from
data it can point to (which skills matched, which didn't, how many years
were found), so the reasoning is auditable rather than just plausible-sounding.

---

## Sample output

Console leaderboard (from `sample_data/`, JD = Backend Software Engineer,
3+ years, Python/Django/FastAPI/PostgreSQL):

```
Rank Name                  Score   Skills  Exp     Edu
------------------------------------------------------------------------------
1    John Carter           48.91   75.0    100.0   100.0
2    Carlos Fernandez      47.88   75.0    100.0   100.0
3    Aisha Rahman          46.16   62.5    100.0   100.0
4    Sophia Martinez       40.75   50.0    100.0   100.0
...
12   Emma Wilson           20.09   25.0    0.0     100.0
```

Full per-candidate reasoning is in `output/ranked_candidates.json`, e.g.:

> "Matches 12 required skill(s): aws, django, docker, fastapi, git,
> kubernetes (+6 more). Missing: communication, machine learning, system
> design, teamwork. Meets the 3+ year experience requirement (7.0 yrs
> found). Education: bachelor."

The ranking matches intuition: senior/mid Python backend engineers
(Django/FastAPI/PostgreSQL/Docker) rank at the top; a product manager, a
frontend engineer, and a fresh graduate rank at the bottom — even though all
three technically have "SQL" or "Python" somewhere on their resume.

---

## Project structure

```
resume-screening-agent/
├── app/
│   ├── parser.py      # text extraction + skill/education/experience extraction
│   ├── scorer.py       # TF-IDF similarity + weighted scoring + reasoning
│   └── main.py          # CLI entrypoint
├── sample_data/
│   ├── job_description.txt
│   └── resumes/          # 12 sample resumes (.txt/.pdf/.docx mixed)
├── scripts/
│   └── generate_sample_resumes.py   # (re)generates the sample_data/resumes/ folder
├── output/                # ranked_candidates.csv / .json land here
├── requirements.txt
└── README.md
```

---

## Tradeoffs and what I'd improve with more time

- **TF-IDF vs. real embeddings.** TF-IDF is fast, offline, and dependency-light,
  but it's a bag-of-words method — it can't tell that "built scalable APIs"
  and "designed high-throughput services" mean roughly the same thing. With
  more time I'd add an offline sentence-embedding model (e.g. a small
  Sentence-Transformers model bundled locally, not downloaded at runtime) as
  an optional upgrade path, and compare the two side by side.
- **Skill vocabulary is a fixed list.** Skills outside the ~100-term
  vocabulary (a niche tool, a specific certification) simply won't be
  detected. A v2 could use the LLM itself to extract skills as free text
  instead of matching against a fixed list — more flexible, but slower and
  less deterministic to grade/debug.
- **Experience-years extraction is heuristic.** It looks for explicit "X
  years" phrases and date ranges, but doesn't distinguish concurrent roles,
  internships vs. full-time, or career gaps. Good enough for a fast filter,
  not a substitute for actually reading the resume.
- **No name/entity extraction model.** Candidate name is guessed from the
  first non-empty line of the resume, which works for conventionally
  formatted resumes but would break on more creative layouts. A proper NER
  model would be more robust.
- **Single JD, batch resumes only.** The agent doesn't yet support ranking
  one resume against many JDs (the reverse use case), though the scoring
  functions are already structured to make that a small addition.
- **No PDF OCR.** Scanned/image-based PDFs (no selectable text) aren't
  handled — `pdfplumber` only extracts text that's actually embedded in the
  PDF. Handling scanned resumes would need an OCR step (e.g. Tesseract).

---

## Notes on the sample data

`sample_data/resumes/` was generated by `scripts/generate_sample_resumes.py`
to give reviewers a realistic, varied set to test against — a spread from
"perfect fit" (8 years, Python/Django/AWS/Kubernetes) down to weak fits
(a product manager, a frontend engineer, a fresh graduate), across three
file formats to prove the parser handles all of them.
