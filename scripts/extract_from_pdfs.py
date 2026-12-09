#!/usr/bin/env python3
"""Rebuild the BASE question/answer data from the two source PDFs (questions only + questions with answers).

    python3 scripts/extract_from_pdfs.py questions.pdf answers.pdf [out_dir]

Requires `pdftotext` (poppler-utils). Output goes to out_dir (default: data_raw/) as test01.json ... test20.json,
WITHOUT exam alternatives. Do not overwrite data/ with this output: data/ already contains the hand-written
alternatives and the flagged supplementary answers. Use it to audit the extraction or to start from scratch.
Nothing is guessed: questions without an answer in the answers PDF get "a": null and the flag "answer-missing"."""
import json, os, re, subprocess, sys
def text(pdf): return subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True, check=True).stdout
def clean(s):
    s = re.sub(r"\bgzk\.rks-gov\.net\b", "", s.replace("\f", " "))
    return re.sub(r"\s+", " ", s).strip()
def blocks(txt, max_gap=60):
    lines, idx, last = txt.split("\n"), {}, 0
    for i, l in enumerate(lines):
        m = re.match(r"^\f?\s*(\d{1,4})\.\s+\S", l)
        if m and last < int(m.group(1)) <= last + max_gap and int(m.group(1)) <= 4000:
            idx[int(m.group(1))] = i; last = int(m.group(1))
    ks = sorted(idx)
    return {n: "\n".join(lines[idx[n]:(idx[ks[j + 1]] if j + 1 < len(ks) else len(lines))]) for j, n in enumerate(ks)}
def strip_n(b): return re.sub(r"^\s*\d+\.\s+", "", b.replace("\f", ""), count=1)
def main():
    if len(sys.argv) < 3: sys.exit(__doc__)
    qpdf, apdf = sys.argv[1], sys.argv[2]; out = sys.argv[3] if len(sys.argv) > 3 else "data_raw"
    os.makedirs(out, exist_ok=True); QB, AB = blocks(text(qpdf)), blocks(text(apdf)); rows = []
    for n in range(1, 4001):
        q = re.sub(r"\s\d{1,3}$", "", clean(strip_n(QB[n]))) if n in QB else None   # trailing page number
        r = {"n": n, "q": q, "a": None, "s": ""}; flags = []
        if n in AB:
            b = clean(strip_n(AB[n]))
            m = re.search(r"^(.*?)\s*Përgjigjja(?: orientuese)?:\s*(.*?)\s*((?:Burimi:|Baza ligjore:|Baza referuese:).*)?$", b)
            if m:
                r["a"], r["s"] = m.group(2), (m.group(3) or "")
                if clean(m.group(1)) != q: flags.append("wording")
                if "orientuese" in AB[n]: flags.append("orientuese")
                if "plotësuar pas sigurimit" in r["a"]: flags.append("placeholder")
        if r["a"] is None: flags.append("answer-missing")
        if flags: r["f"] = flags
        rows.append(r)
    for t in range(20):
        chunk = rows[t * 200:(t + 1) * 200]
        assert [r["n"] for r in chunk] == list(range(t * 200 + 1, t * 200 + 201))
        json.dump(chunk, open(os.path.join(out, "test%02d.json" % (t + 1)), "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
    print("questions:", len(rows), "| with answer:", sum(r["a"] is not None for r in rows), "| missing:", [r["n"] for r in rows if r["a"] is None][:50])
if __name__ == "__main__": main()
