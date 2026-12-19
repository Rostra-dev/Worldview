"""Refresh Worldview's automated data layers, then sanity-check the result.

  python3 tools/refresh.py weekly    # lobbying filings + company PAC donations
  python3 tools/refresh.py monthly   # weekly + personal political giving + Form 4 holdings

Needs FEC_API_KEY (or tools/.fec_key). Writes site/data.json only if every step and check passes.
Hand-curated data (ownership, brands, boards, sources) is never touched.
"""
import os,sys,json,shutil,subprocess,urllib.request,datetime
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *
mode=(sys.argv[1:] or ['weekly'])[0]
assert mode in('weekly','monthly'),'mode is weekly or monthly'
FECKEY()  # fail fast if the key is missing
backup=DATA+'.bak';shutil.copy(DATA,backup)
def count(D):return {'lobby companies':len(D.get('lobby2',{})),'lobbyists':sum(1 for e in D['entities'] if e['type']=='lobbyist'),
  'politicians':sum(1 for e in D['entities'] if e['type']=='politician'),'PAC gifts':len(D.get('money',[])),
  'people with giving':sum(1 for g in D.get('give',{}).values() if g.get('t')),'people with holdings':len(D.get('hold',{})),'entities':len(D['entities'])}
before=count(json.load(open(DATA)))
def run(script,*a):
    print('\n==',script,*a,flush=True)
    r=subprocess.run([sys.executable,os.path.join(TOOLS,script),*a])
    if r.returncode:fail(f'{script} exited with {r.returncode}')
def fail(msg):
    shutil.copy(backup,DATA);print('\nREFRESH FAILED:',msg,'\nsite/data.json restored.');sys.exit(1)
def fresh(*names):
    for n in names:
        if os.path.exists(n):os.remove(n)
steps={}
# lobbying: re-pull this year and last from lda.gov
fresh('lda.json');run('lda.py');run('ldamerge.py');steps['lobbying']=1
# company PAC donations this cycle, from FEC Schedule B
fresh('fec_b.json');run('fecpull.py');run('fecpull2.py');run('fecagg.py')
urllib.request.urlretrieve('https://raw.githubusercontent.com/unitedstates/congress-legislators/main/legislators-current.yaml','leg.yaml')
run('fecmerge.py');steps['pacs']=1
if mode=='monthly':
    fresh('fec_people.json');run('fecpeople.py');run('fecpeople_merge.py');steps['giving']=1
    fresh('insiders2.json');run('insiders.py');run('insmerge.py');steps['holdings']=1
run('slugs.py')
D=json.load(open(DATA))
D.setdefault('updated',{})
for k in steps:D['updated'][k]=TODAY.isoformat()
json.dump(D,open(DATA,'w'),ensure_ascii=False,separators=(',',':'))
after=count(D)
print('\n== check')
bad=[]
for k,v in before.items():
    print(f'  {k:22} {v:>6} -> {after[k]:>6}')
    if v and after[k]<v*0.75:bad.append(f'{k} fell from {v} to {after[k]}')
if bad:fail('; '.join(bad)+' (more than 25% drop: check the source before publishing)')
os.remove(backup);run('snapshot.py');print('\nREFRESH OK:',mode,', '.join(steps))
