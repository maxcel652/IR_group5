# UBaSearch: 10-minute demonstration plan

The plan uses the real Cranfield data, saved indexes and search modules. Keep
the browser and terminal open before presenting so the demonstration can stay
within ten minutes.

## Before the demonstration

From the project root, use the commands in the README:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest tests/
python main.py build
python app.py
```

Open `http://127.0.0.1:5000` in a browser. The collection files are already in
`data/`. The index build creates stemmed and unstemmed indexes. If indexes
already exist, the application loads them and reuses them.

## Timed presentation

| Time | Demonstration |
|---|---|
| 0:00–0:45 | Introduce the project: Cranfield data, two index settings and the five retrieval options. Point out that the application uses the actual retrieval modules. |
| 0:45–1:30 | Show the architecture diagram in the final report. Explain the path from Cranfield files through preprocessing and the positional index to retrieval and evaluation. |
| 1:30–2:30 | In ranked mode, search for `boundary layer` with BM25. Show the top document IDs, titles, scores and snippets. Open one full record. |
| 2:30–3:15 | Change the ranked model to TF-IDF and run the same query. Explain that scores are model-specific and compare the order rather than their absolute score sizes. |
| 3:15–4:00 | Use Boolean mode with `boundary AND layer`. Point out that it returns matching document IDs without ranking scores. |
| 4:00–4:45 | Use phrase mode with `heat transfer`. Explain that positions check consecutive terms in the processed text. |
| 4:45–5:30 | Toggle stemming off and run `boundary layer` again. Explain that the interface selects the matching saved index. |
| 5:30–6:15 | Briefly show `python main.py search "boundary AND layer" --model boolean` in the terminal to connect the interface with the command-line search path. |
| 6:15–7:30 | Open `results/results.csv`. Explain P@10, MAP and nDCG@10, then show the four model/stemming configurations and the relevance cutoff used. |
| 7:30–9:00 | Open `results/rocchio_results.csv`. Explain top-10 pseudo-relevance feedback, ten expansion terms, alpha 1.0, w 0.5 and gamma 0. Show the measured change against BM25 and the improved/worse/tied counts. |
| 9:00–10:00 | State the main limitations: this is a small aerodynamics collection, phrases follow stopword-filtered positions, and feedback makes some queries worse. Finish with the test command and where the result CSVs are saved. |

## Queries to have ready

| Search mode | Query |
|---|---|
| Ranked BM25 | `boundary layer` |
| Ranked TF-IDF | `boundary layer` |
| Boolean | `boundary AND layer` |
| Phrase | `heat transfer` |
| Rocchio | `boundary layer` |
| No-results fallback | `qzxvnotaword` |

These queries were checked against the current local collection. For the
boundary-layer ranked query, BM25 returned document 4 first, TF-IDF returned
document 3 first, and Rocchio returned document 134 first. Boolean search
returned matches including documents 1, 2 and 3. The phrase query returned
matches including documents 12, 21 and 22. These are demonstrations of
current output, not expected outcomes for other collections or settings.

## Results to show

Use the regenerated CSV files rather than typing results into slides:

| Model | P@10 | MAP | nDCG@10 |
|---|---:|---:|---:|
| BM25 baseline | 0.240444 | 0.315385 | 0.374584 |
| Rocchio | 0.260444 | 0.343705 | 0.391921 |

The per-query file records AP, P@10, nDCG@10 and the expansion terms for each
query. The current comparison reports 140 queries improved in AP, 74 became
worse, and 11 tied. Mention that the results use relevance codes 1–4 as
relevant and exclude code -1.
