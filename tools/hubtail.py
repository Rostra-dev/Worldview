import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *
import json,re
from collections import defaultdict
p=DATA;D=json.load(open(p))
E={e["id"]:e for e in D["entities"]}
slug=lambda s:re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
# reset outside-org links, then classify and re-run the hub pass
for r in D["roles"]:
    if r.get("org","").startswith("o-"): r.pop("org")
_keep={e["id"]:{k:e[k] for k in ("sec","s") if k in e} for e in D["entities"] if e["id"].startswith("o-")}
D["entities"]=[e for e in D["entities"] if not e["id"].startswith("o-")];E={e["id"]:e for e in D["entities"]}
GOV=("U.S. ","State of ","Department","Senate","House of Representatives","Centers for","Office of","Executive Office","UN ","Pension Benefit Guaranty","Food and Drug","Mission to the UN","Federal Reserve","County","President\u2019s Council","National Women")
NP=("Foundation","Institute","University","Hospital","Conservancy","World Wildlife Fund","Economic Club","Health System","Montefiore","Baylor Scott","RAISE US","Food Systems","Duke-","American Enterprise","Caltech","MIT ")
for r in D["roles"]:
    n=r["orgName"];r.pop("sector",None)
    if r.get("org")=="waltons" or n=="Walton Family Holdings Trust": r["sector"]="family"
    elif any(k in n for k in GOV): r["sector"]="gov"
    elif any(k in n for k in NP): r["sector"]="nonprofit"
import unicodedata as _u
_n=lambda s:_u.normalize('NFKC',s).replace("'",'’').lower().replace('the ','').replace(', inc.','').replace(' inc.','').replace(' corporation','').replace(' company','').strip()
_bn={}
for e in D['entities']:
    if e['type'] in('company','financial') and not e['id'].startswith(('o-','r-')):_bn.setdefault(_n(e['name']),e['id'])
for r in D['roles']:
    if not r.get('org'):
        k=_bn.get(_n(r['orgName']))
        if k:r['org']=k
dsorgs=defaultdict(set)
for r in D["roles"]:
    if r.get("org"):dsorgs[r["person"]].add(r["org"])
ext=defaultdict(set);sect={}
for r in D["roles"]:
    if not r.get("org"):ext[r["orgName"]].add(r["person"]);sect[r["orgName"]]=r.get("sector")
hubs=[]
for nm,ps in ext.items():
    if len(ps)>=2 and len(set().union(*[dsorgs[x] for x in ps]))>=2:
        hid="o-"+slug(nm);hubs.append(nm);g=sect.get(nm)=="gov"
        D["entities"].append({"id":hid,"name":nm,"type":"state" if g else "company","note":("A government body, so it has no shareholders. " if g else "Ownership not traced yet. ")+"It appears here because people tie it to companies on this site."})
        for r in D["roles"]:
            if not r.get("org") and r["orgName"]==nm:r["org"]=hid
for e in D["entities"]:
    e.update(_keep.get(e["id"],{}))
json.dump(D,open(p,"w"),ensure_ascii=False,indent=0)
print("people",sum(1 for e in D["entities"] if e["type"]=="person"),"roles",len(D["roles"]),"hubs",len(hubs))
print(sorted(hubs))
