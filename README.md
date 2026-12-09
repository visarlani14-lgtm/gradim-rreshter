# Përgatitja për Gradim – Rreshter

Static exam-preparation website for **4,000 questions in 20 tests of 200** (Q1–200 = Test 01 … Q3801–4000 = Test 20).
No build step, no dependencies: plain HTML + CSS + JavaScript, data in JSON.

- **Mësimi (study mode)** – every question with its original answer and legal source, search, show/hide answer, progress bar.
- **Provimi (exam mode)** – one question at a time with four alternatives (A–D, exactly one correct), question navigator,
  instant green/red feedback, restart button, results with configurable pass mark (default 60%), review, and a
  "you got these wrong – learn them" section. Attempts and progress are stored in the browser (`localStorage`).
- Dark/light mode, responsive layout, each test is loaded on demand (`data/testNN.json`).

## Current status

Exam alternatives written so far: **2000 of 4,000 questions** (10 of 20 tests complete). Tests without alternatives are fully available in study mode;
their exam page says so and nothing is guessed or auto-filled.

| Test | Questions | Answers in source | Exam (Provimi) |
|---|---|---|---|
| 01 | 1–200 | 200/200 | ✅ 200/200 |
| 02 | 201–400 | 200/200 | ✅ 200/200 |
| 03 | 401–600 | 200/200 | ✅ 200/200 |
| 04 | 601–800 | 200/200 | ✅ 200/200 |
| 05 | 801–1000 | 200/200 | ✅ 200/200 |
| 06 | 1001–1200 | 200/200 | ✅ 200/200 |
| 07 | 1201–1400 | 200/200 | ✅ 200/200 |
| 08 | 1401–1600 | 200/200 | ✅ 200/200 |
| 09 | 1601–1800 | 200/200 | ✅ 200/200 |
| 10 | 1801–2000 | 200/200 | ✅ 200/200 |
| 11 | 2001–2200 | 200/200 | — not yet |
| 12 | 2201–2400 | 200/200 | — not yet |
| 13 | 2401–2600 | 200/200 | — not yet |
| 14 | 2601–2800 | 200/200 | — not yet |
| 15 | 2801–3000 | 200/200 | — not yet |
| 16 | 3001–3200 | 200/200 | — not yet |
| 17 | 3201–3400 | 200/200 | — not yet |
| 18 | 3401–3600 | 200/200 | — not yet |
| 19 | 3601–3800 | 199/200 | — not yet |
| 20 | 3801–4000 | 200/200 | — not yet |

Source answers missing for **1 questions** (see `docs/VALIDATION_REPORT.md`). Some of those were filled in from other
sources and are visibly flagged in the app (⚠) – **verify them before relying on them**.

## Run locally

Browsers block `fetch()` for `file://` pages, so serve the folder:

```bash
python3 -m http.server 8000
# open http://localhost:8000
```

## Publish on GitHub Pages

1. Create a repository and push this folder to the `main` branch.
2. **Settings → Pages → Build and deployment → Source: GitHub Actions** (the workflow in `.github/workflows/pages.yml`
   validates the data and deploys). Alternatively choose *Deploy from a branch → main / (root)*; `.nojekyll` is included.
3. The site appears at `https://<user>.github.io/<repo>/`.

## Repository layout

```
index.html              app shell
css/app.css, js/app.js  interface (no framework)
data/testNN.json        20 files × 200 questions
data/manifest.json      per-test status used by the dashboard (generated)
scripts/validate.py     integrity checks, regenerates manifest + report
scripts/extract_from_pdfs.py   rebuilds the base data from the source PDFs (needs pdftotext)
docs/VALIDATION_REPORT.md      latest validation report (generated)
```

## Data format (`data/testNN.json`)

```json
{"n": 201, "q": "original question", "a": "original answer", "s": "Burimi: ...",
  "f": ["flag"],                       // optional: data-quality flags (see report)
  "alts": ["A text","B text","C text","D text"], "ok": 2}   // optional: exam alternatives; ok = index of the correct one
```

`a` is `null` when the source has no answer. A question appears in exam mode only if `alts` has four distinct entries and
`alts[ok] === a`.

## Adding / editing exam alternatives

1. Edit `alts` and `ok` for the questions in `data/testNN.json` (the correct text must equal `a` exactly).
2. Run `python3 scripts/validate.py` – it fails if a question has ≠4 distinct alternatives or the marked one differs from the source answer,
   and regenerates `data/manifest.json` and `docs/VALIDATION_REPORT.md`.
3. Commit and push; the workflow redeploys.

## Notes and caveats

- The question/answer text comes from the supplied PDFs and was not rewritten. The PDFs are **not** included (`.gitignore`); check you
  are allowed to publish the content before making the repository public.
- Wrong alternatives were written by an AI assistant to be plausible; skim them for any option that could also be defended.
- Flags: `wording` (slight text difference between the two PDFs), `orientuese` (source says indicative answer), `placeholder`,
  `loose` (source answer only loosely fits), `assistant-answer` / `found-online` (answer not in the PDFs – verify).
- No license is set; add one before publishing if you want others to reuse the code.
