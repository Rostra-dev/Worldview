"""Shared paths for the Worldview data pipeline. Run any script from anywhere."""
import os,sys
TOOLS=os.path.dirname(os.path.abspath(__file__))
ROOT=os.environ.get('WV_ROOT') or os.path.dirname(TOOLS)
DATA=os.path.join(ROOT,'site','data.json')
CACHE=os.path.join(TOOLS,'cache');os.makedirs(CACHE,exist_ok=True)
UA={'User-Agent':'Worldview research corrections@rostralabs.app'}
def FECKEY():
    k=os.environ.get('FEC_API_KEY')
    if k:return k.strip()
    for p in (os.path.join(TOOLS,'.fec_key'),os.path.join(CACHE,'.fec_key')):
        if os.path.exists(p):return open(p).read().strip()
    sys.exit('Set FEC_API_KEY (an api.data.gov key) or put it in tools/.fec_key')
import datetime as _dt
TODAY=_dt.date.today()
YEAR=TODAY.year
CYCLE=YEAR if YEAR%2==0 else YEAR+1          # FEC two-year period, e.g. 2026 for 2025-26
SINCE=(TODAY-_dt.timedelta(days=548)).isoformat()   # about 18 months back, for Form 4s
os.chdir(CACHE)
