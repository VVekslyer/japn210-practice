# JAPN 210 — Canvas-style practice exam

Unofficial, independent Japanese practice site for Genki II lessons 21–23. It uses original questions (plus a few examples adapted from the supplied quiz screenshots), not the Canvas LMS backend. No account, external API, database or paid service is needed.

## Run locally in VS Code

1. Extract the ZIP and open the `japn210-practice` folder in VS Code.
2. Install Node.js 18+ if you do not already have it.
3. Open the integrated terminal and run:

```sh
npm run dev
```

Open **http://localhost:5173**. There is no `npm install` requirement (zero dependencies). The site starts an exam immediately, or resumes the most recent attempt in this browser. Do not open `index.html` via `file://`, because the question bank is fetched as JSON.

## Deploy to Vercel

Create a GitHub repository from this folder, push the files, then import that repository in Vercel. `vercel.json` specifies a static build. If prompted, use Framework Preset **Other**, Build Command `npm run build`, Output Directory `dist`. No environment variables. `npm run build` generates the static site. Do not commit `dist` unless you specifically want a prebuilt copy.

## Quiz structure

| Section | Type | Items | Points |
|---|---|---:|---:|
| 1 | Voice contrasts (especially causative vs causative-passive; passive vs receiving a favor) | 9 | 9 |
| 2 | Conjugation dropdowns (2 or occasionally 3 options) | 9 | 9 |
| 3 | Typed particles (は prohibited; two double-blank sentences) | 7 sentences / 9 blanks | 9 |
| 4 | Mixed grammar contrasts (まで / までに, 間 / 間に, ことにする / ことにしている, etc.) | 9 | 9 |
| 5 | Typed conjugation, base form supplied | 9 | 9 |
| 6 | English-to-Japanese translation, grammar hint | 1 | 3 |
| **Total** | | **44 sentences / 46 responses** | **48** |

The always-visible **New randomized quiz** button in the top breadcrumb replaces every sentence from the immediately preceding attempt (no repeated IDs or sentence text), resets responses, flags, and elapsed time, and shuffles dropdown options. It asks for confirmation if work would be discarded. Older attempts may recur. Topic quotas emphasize voice and ensure a spread of lessons, with no repeated question ID within an exam. Question flags, draft responses, dark/light theme and submission status are saved on the device. The clock displays elapsed time; no hard time limit was specified. Only the translation can be manually re-scored after submission.

## Question bank

`data/questions.json`: 454 records: 120 particle items (100 single-blank and 20 double-blank), 100 of each of the other three objective types, and 34 English-only translation prompts. This file is the runtime source of truth. Each question has a stable ID, type, lesson, topic, prompt, accepted answers, explanation and optional dropdown options/base form/rubric. You can edit JSON directly; do not rerun the generator after manual JSON edits unless you have also updated the generator, because it rewrites the file.

`python scripts/generate.py` regenerates the question bank from the editable source templates (Python 3, standard library only). `npm test` checks bank counts, distinct prompts, answer keys, annotations, random selection and scoring. `npm run build` copies the runtime files to `dist/`.

Example JSON record (the syntax `{漢字|かんじ}` specifies explicit furigana):

```json
{
  "id": "example-001",
  "kind": "contrast",
  "lesson": 23,
  "topic": "まで / までに",
  "prompt": "{雨|あめ}がやむ___、ここで{待|ま}っていよう。",
  "answers": ["まで"],
  "options": ["まで", "までに"],
  "explanation": "まで indicates the end of a continuing action."
}
```

The app turns the inline notation into HTML `<ruby>` and `<rt>` elements, including within custom dropdowns. The test verifies every kanji in the bank's display text is annotated. Text entered by the student is plain text, not automatically annotated. `___` represents one inline input. Multi-blank particle items use two markers and `blankAnswers` (an array of accepted-answer arrays in blank order), `points: 2`, and `answers` containing one canonical complete pair. Optional `answerPairs` lists valid combinations if the two blanks depend on one another. Each blank earns one point.

## Grading

Objective questions use explicit accepted answers, accepting kana or annotated kanji spelling on typed items. The common shorter and longer causative-passive forms are accepted where appropriate. Selected particles allow more than one valid answer when the context permits it. Dropdowns compare against the stored key.

Every translation prompt is an English sentence to translate into Japanese; the target grammar is a separate hint. Translation is a **local estimate**, not semantic AI grading: 1.5 points for the target grammar, 1.5 for required meaning components, rounded to half-points, with a simple ending check and a model similarity indicator. Exact model matches receive full credit. Other answers are capped at 2.5/3 automatically; use the self-review score selector after submission to award full credit or adjust an inaccurate estimate. This deliberately avoids asserting that string similarity alone guarantees a correct translation. The app does not send any answers to a server.

## Scope and limitations

- The latest requested scope (L21–23) supersedes the earlier L20–22 scope. The grammar syllabus is based on Genki II third edition: [publisher's syllabus](https://bookclub2.japantimes.co.jp/download/files/genki3/genki-3rd_syllabus_E.pdf). Vocabulary was informed by the course screenshots and [Genki II vocabulary references](https://marshallyin.com/genki-2-vocabulary/). Familiar prerequisite vocabulary is also used. A complete authoritative course vocabulary whitelist was not provided; strict word-for-word coverage of the exact textbook edition has not been verified. This is a study bank, not a certified textbook answer key.
- Eight screenshots were available, including Quiz 11 with multiple particle blanks. A separate grammar-summary/answer-key document mentioned in the request was not present in the available files. No listening or kanji-writing sections were added, per the requested focus on written question types.
- Objective banks combine curated contextual sentences and systematic conjugation variants. Although structural/answer-key unit tests pass, the language content has not been independently reviewed by a Japanese instructor. Some valid context-dependent alternatives may not be in the keys.
- This is a static personal study site. Answers are in the downloaded JSON, so it is not suitable for a secure proctored exam. Autosave works per browser, not across devices.
- Full browser automation was blocked by the execution environment's browser navigation policy. The build, JavaScript syntax checks, and engine tests were completed. Vercel deployment is configured but not actually performed.

## Version 2

The revised attempt format uses a new storage key, so previously saved v1 attempts are not resumed. The new top button remains visible on scroll, and double-blank questions count individual answers in navigation and grading. The next quiz excludes the immediately preceding attempt, not every historical attempt.
