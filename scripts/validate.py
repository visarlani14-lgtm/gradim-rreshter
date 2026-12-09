#!/usr/bin/env python3
"""Validate the question database and (re)generate data/manifest.json and docs/VALIDATION_REPORT.md.
Run from the repository root:  python3 scripts/validate.py
Exit code 1 if any integrity check fails."""
import json, os, sys, datetime, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
errors, tests = [], []
tot = collections.Counter(); seen_numbers = set(); texts = collections.defaultdict(list)
for t in range(1, 21):
    fn = os.path.join(DATA, "test%02d.json" % t)
    rows = json.load(open(fn, encoding="utf8"))
    first, last = (t - 1) * 200 + 1, t * 200
    if [r["n"] for r in rows] != list(range(first, last + 1)):
        errors.append("test%02d: question numbers are not exactly %d..%d in order" % (t, first, last))
    pos = collections.Counter(); flags = collections.Counter(); missing = []; ready = 0
    for r in rows:
        n = r["n"]
        if n in seen_numbers: errors.append("duplicate question number %d" % n)
        seen_numbers.add(n); texts[r["q"]].append(n)
        if not r.get("q"): errors.append("Q%d: empty question" % n)
        if r.get("a") is None: missing.append(n)
        for f in r.get("f", []): flags[f] += 1
        if "alts" in r:
            a, ok = r["alts"], r.get("ok")
            if r.get("a") is None: errors.append("Q%d: has alternatives but no source answer" % n)
            if len(a) != 4 or len(set(a)) != 4: errors.append("Q%d: needs exactly 4 distinct alternatives" % n)
            elif ok not in range(4) or a[ok] != r["a"]: errors.append("Q%d: correct alternative does not equal the source answer" % n)
            elif sum(1 for x in a if x == r["a"]) != 1: errors.append("Q%d: more than one correct alternative" % n)
            else:
                ready += 1; pos["ABCD"[ok]] += 1
    tests.append({"test": t, "first": first, "last": last, "questions": len(rows),
                  "answers_present": len(rows) - len(missing), "answers_missing": missing,
                  "exam_ready": ready, "exam_complete": ready == 200,
                  "flags": dict(flags), "correct_positions": {k: pos.get(k, 0) for k in "ABCD"}})
    tot["questions"] += len(rows); tot["answers"] += len(rows) - len(missing); tot["exam_ready"] += ready
    tot["alternatives"] += 4 * ready; tot["correct_alternatives"] += ready; tot["wrong_alternatives"] += 3 * ready
    tot["tests_exam_complete"] += (ready == 200)
dups = {k: v for k, v in texts.items() if len(v) > 1}
manifest = {"generated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), "tests": tests, "totals": dict(tot)}
json.dump(manifest, open(os.path.join(DATA, "manifest.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
L = ["# Validation report", "", "Generated: %s" % manifest["generated"], "",
     "## Integrity checks", "",
     "| Check | Result |", "|---|---|",
     "| Tests | %d of 20 | " % len(tests),
     "| Questions | %d of 4000 |" % tot["questions"],
     "| Unique question numbers | %d |" % len(seen_numbers),
     "| 200 questions per test, correct number ranges | %s |" % ("PASS" if not any("numbers" in e for e in errors) else "FAIL"),
     "| Questions with a source answer | %d of 4000 |" % tot["answers"],
     "| Questions with exam alternatives | %d of 4000 |" % tot["exam_ready"],
     "| Alternatives (4 per ready question) | %d of 16000 |" % tot["alternatives"],
     "| Correct / wrong alternatives | %d / %d |" % (tot["correct_alternatives"], tot["wrong_alternatives"]),
     "| Exactly one correct alternative, equal to the source answer | %s |" % ("PASS" if not errors else "FAIL (%d problems)" % len(errors)),
     "| Fully exam-ready tests | %d of 20 |" % tot["tests_exam_complete"], ""]
L += ["## Per test", "", "| Test | Questions | Answers present | Exam ready | A | B | C | D | Notes |", "|---|---|---|---|---|---|---|---|---|"]
for x in tests:
    notes = []
    if x["answers_missing"]: notes.append("no source answer: %d" % len(x["answers_missing"]))
    for k, v in sorted(x["flags"].items()):
        if k != "wording": notes.append("%s: %d" % (k, v))
    p = x["correct_positions"]
    L.append("| %02d | %d–%d | %d | %d/200 | %d | %d | %d | %d | %s |" % (x["test"], x["first"], x["last"], x["answers_present"], x["exam_ready"], p["A"], p["B"], p["C"], p["D"], "; ".join(notes)))
L += ["", "## Questions without an answer in the source PDF", ""]
for x in tests:
    if x["answers_missing"]: L.append("- Test %02d: %s" % (x["test"], ", ".join(map(str, x["answers_missing"]))))
if not any(x["answers_missing"] for x in tests): L.append("- none")
L += ["", "## Flags", "",
      "- `wording`: the question wording differs slightly between the question PDF and the answer PDF (the question-PDF text is used).",
      "- `orientuese`: the source labels the answer as indicative.",
      "- `placeholder`: the source answer is a placeholder.",
      "- `assistant-answer`: the answer is NOT in the source PDFs; it was written by the AI assistant and must be verified.",
      "- `found-online`: the answer is NOT in the source PDFs; it was taken from an official law text and must be verified.",
      "- `loose`: the source answer only loosely matches the question (shown as provided).", ""]
if dups:
    L += ["## Duplicate question texts (informational)", ""] + ["- %s" % ", ".join("Q%d" % n for n in v) for v in dups.values()] + [""]
L += ["## Errors", ""] + (["- " + e for e in errors] if errors else ["None."]) + [""]
open(os.path.join(ROOT, "docs", "VALIDATION_REPORT.md"), "w", encoding="utf8").write("\n".join(L))
print("\n".join(L[:20])); print("\nERRORS:", len(errors)); sys.exit(1 if errors else 0)
