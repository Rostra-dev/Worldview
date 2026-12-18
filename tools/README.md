# Worldview data pipeline

Scripts that rebuild the automated layers of `site/data.json` from official sources.
Hand-curated data (ownership links, brands, boards, sources) is never changed by them.

| Layer | Source | Scripts |
|---|---|---|
| Lobbying | lda.gov quarterly reports (LD-2) | `lda.py` → `ldamerge.py` |
| Company PAC donations | FEC Schedule B, line 23 | `fecpull.py`, `fecpull2.py` → `fecagg.py` → `fecmerge.py` |
| Personal political giving | FEC Schedule A (individuals) | `fecpeople.py` → `fecpeople_merge.py` |
| Insider holdings | SEC Form 4 | `insiders.py` → `insmerge.py` |
| CEO pay | Proxy statements' tagged pay tables | `pay.py` → `paymerge.py` (yearly) |
| Fund stakes | SEC Schedule 13G/13D | `sec13g.py` (reviewed by hand) |
| Company inventory (largest US-listed companies) | SEC XBRL revenue frames, submissions, 13G/13D | `own13.py` → `expmerge.py` (names in `expnames.py`, holder aliases in `expmerge.py`) |

Run everything with checks:

    pip install pyyaml
    export FEC_API_KEY=...          # an api.data.gov key; or put it in tools/.fec_key
    python3 tools/refresh.py weekly  # lobbying + PAC donations (~1.5 h)
    python3 tools/refresh.py monthly # weekly + personal giving + Form 4 holdings (~4 h)

`refresh.py` restores the previous `data.json` if any step fails or any count drops by more
than 25%. Then test every page:

    node tools/serve.js &            # local server on :8788
    node tools/crawl.js              # prints CRAWL OK or CRAWL FAILED

Downloads go to `tools/cache/` (not committed). Never commit the FEC key.
