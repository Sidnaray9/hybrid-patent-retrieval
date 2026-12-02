# Hybrid Patent Prior-Art Search: BM25F Candidates, Dense Re-ranking and Rank Fusion

*A team project by S. Zahertar, Lediona Lame, Lazaros Avgeridis and Siddharth Narayanan.*

We built a two-stage prior-art search engine for patents on the CLEF-IP collection. A field-weighted BM25F first stage picks candidates, a dense sentence-embedding model re-ranks them, and weighted-sum or reciprocal-rank fusion combines the two. A Flask interface serves the results. Benchmark evaluation (MAP, nDCG@10, Recall@100, PRES on CLEF-IP qrels) is in progress, so this README makes no accuracy claims yet.

![Pipeline: offline parsing and per-field BM25 indexes; online BM25F candidates, dense re-rank and fusion](assets/architecture.png)

## Why we built this
Before filing or challenging a patent, examiners and attorneys must find the earlier documents that matter. Patents are long, formulaic and full of domain vocabulary, so pure keyword search misses paraphrases, while pure semantic search loses the exact technical terms that decide relevance. We wanted to test whether keeping the patent structure (title, abstract, claims, description) and then adding a semantic re-ranking stage gives a better search engine than either signal alone. We built it as a team during our MSc in AI.

## What we did
- **Parsed CLEF-IP patent XML** into per-field records (`parser.py`). It takes the UCID from the root element, prefers English text and falls back to other languages when English is missing.
- **R1, BM25:** a baseline over title and abstract.
- **R2, BM25F:** a weighted sum of per-field BM25 scores (title 3.0, abstract 2.0, claims 1.5, description 1.0). Before weighting the fields, we checked that each one had text in 91 to 100% of the 2,000 documents.
- **R3, dense re-rank:** the BM25F top-200 is re-ranked with `all-MiniLM-L6-v2`. Each patent is split into 300-word chunks with 50 words of overlap, and its best chunk score is used (MaxP).
- **R4 and R5, fusion:** min-max-normalised weighted fusion (alpha = 0.5) and reciprocal rank fusion (k = 60) over the same candidate pool.
- **Search interface:** a Flask app accepts free text or a patent number and offers all five systems. It highlights query terms and links to the full patent text.

## Results
**Benchmark evaluation (MAP, nDCG@10, Recall@100, PRES on CLEF-IP qrels) in progress.** The pipeline runs end to end, but we have not yet scored it against the CLEF-IP relevance judgements, so we report no retrieval metrics here. What we learned while building it:

- **Domain pre-training is not retrieval training.** We first used `anferico/bert-for-patents` (BERT pre-trained with masked language modelling on patent text) as the re-ranker. Across 100 BM25F candidates its cosine scores spanned only 0.026. A fuel-injection valve and a TV web browser scored almost the same, and re-ranking made the ordering worse than BM25F alone. This matches the known anisotropy of BERT embeddings that are not trained for similarity. A general sentence-embedding model trained with a contrastive objective (MiniLM) separated the candidates; this is why R3 uses MiniLM.
- **Field weighting moves the middle of the ranking, not the top.** In our sensitivity check on a test query, the top results were stable across weight settings while the middle ranks changed. Compared with plain BM25, BM25F promotes patents that match a query across claims and description and demotes ones that match only in the title or abstract; in one query, BM25's top result fell to tenth because it had no evidence beyond title and abstract.

Limitations: there are no qrels-based metrics yet, and the qualitative checks used a 2,000-document subset and a handful of queries. Alpha and k were set, not tuned against relevance judgements.

## Tech stack
Python, rank-bm25, Sentence-Transformers (all-MiniLM-L6-v2), PyTorch, FAISS (dense-only experiments), lxml, pandas, Flask.

## How to run
```bash
git clone https://github.com/Sidnaray9/hybrid-patent-retrieval.git
cd hybrid-patent-retrieval
pip install -r requirements.txt

# try it on the bundled synthetic sample (no CLEF-IP needed)
PATENTS_JSONL=data/sample/synthetic_patents.jsonl python src/app.py   # http://localhost:5001
pytest -q                                                             # all five systems + web routes

# on CLEF-IP (see data/README.md): parse a subset, then search it
python parser.py --subset 2000
python src/app.py
```

## Project structure
```
parser.py                 CLEF-IP XML -> data/interim/parsed_patents.jsonl
src/retrieval.py          R1 BM25, R2 BM25F, R3 dense re-rank, R4 weighted fusion, R5 RRF
src/app.py, templates/    Flask search interface
notebooks/                01 BM25 baseline, 02 BM25F and field analysis, 03 dense retrieval with FAISS, 04 pipeline and fusion
data/sample/              30 synthetic patents for smoke tests
tests/                    end-to-end smoke tests
```

## What we'd do next
- Load the CLEF-IP topics and qrels and report MAP, nDCG@10, Recall@100 and PRES for R1 to R5 side by side, then tune alpha and k on held-out topics.
- Add a cross-encoder re-ranking stage over the fused top-50.
- Use IPC classification codes as a filter or boost, which the collection supports but we have not used yet.

## Acknowledgements
Data: [CLEF-IP](https://www.ifs.tuwien.ac.at/~clef-ip/) test collection (Piroi and Hanbury, Information Retrieval Facility). Libraries: [rank-bm25](https://github.com/dorianbrown/rank_bm25), [Sentence-Transformers](https://www.sbert.net/) with [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2), [FAISS](https://github.com/facebookresearch/faiss), [Flask](https://flask.palletsprojects.com/), lxml and pandas. Methods: BM25F (Robertson, Zaragoza and Taylor, 2004), MaxP passage aggregation (Dai and Callan, 2019), reciprocal rank fusion (Cormack, Clarke and Buettcher, 2009). We also tried [`anferico/bert-for-patents`](https://huggingface.co/anferico/bert-for-patents).

## License
MIT

---
Built by Sid Narayanan · [LinkedIn](https://www.linkedin.com/in/siddharth-narayanan-19b86722a/) · [GitHub](https://github.com/Sidnaray9)
