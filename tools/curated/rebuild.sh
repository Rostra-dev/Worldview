#!/bin/sh
# Re-apply all hand-curated and research layers on top of the current site/data.json (e.g. after a data refresh).
set -e
cd "$(dirname "$0")/../.."
python3 tools/curated/private1.py
python3 tools/curated/private2.py
python3 tools/curated/brands1.py
python3 tools/curated/private3.py
python3 tools/curated/fixids.py
python3 tools/curated/players1.py
python3 tools/curated/players_merge.py
python3 tools/curated/brandmerge.py
python3 tools/boardmerge.py

python3 tools/dedupe_people.py
python3 tools/slugs.py
python3 tools/curated/estimates.py
