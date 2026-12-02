# Data

**CLEF-IP is not included.** The collection is distributed by its organisers under their own terms, so no corpus files, topics, qrels or parsed JSONL are committed here.

To use it:
1. Request or download the CLEF-IP collection (patent documents in XML) from the [CLEF-IP project page](https://www.ifs.tuwien.ac.at/~clef-ip/).
2. Put the XML files under `data/raw/clef_ip/` (any folder depth).
3. Run `python parser.py --subset 2000`, which writes `data/interim/parsed_patents.jsonl` with one record per patent: `ucid`, `title`, `abstract`, `claims`, `description`, `ipc`.
4. For evaluation, place the topics and qrels under `data/topics/` and `data/qrels/`.

`data/sample/synthetic_patents.jsonl` holds 30 short synthetic patents that we wrote for smoke tests (5 topics x 6 documents, invented `XX-` numbers). They are not real patents and are not drawn from CLEF-IP.
