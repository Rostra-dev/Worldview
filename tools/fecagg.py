import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *
import json,urllib.request,urllib.parse,time,collections
K=FECKEY()
B=json.load(open('fec_b.json'))
agg=collections.defaultdict(lambda:[0.0,0]);info={}
for co,v in B.items():
    for r in v['rows']:
        c=r['candidate_id']
        if not c:continue
        a=agg[(co,c)];a[0]+=r['disbursement_amount'] or 0;a[1]+=1
        info.setdefault(c,r)
ids=sorted(info);print('candidates',len(ids),'pairs',len(agg))
cand={}
for i in range(0,len(ids),50):
    q=[('candidate_id',x) for x in ids[i:i+50]]+[('per_page',100),('api_key',K)]
    d=json.load(urllib.request.urlopen('https://api.open.fec.gov/v1/candidates/?'+urllib.parse.urlencode(q),timeout=60))
    for r in d['results']:cand[r['candidate_id']]={k:r.get(k) for k in ['name','party','party_full','office','state','district','incumbent_challenge_full','election_years']}
    time.sleep(.3)
print('fetched',len(cand))
json.dump({'agg':[[co,c,round(a[0]),a[1]] for (co,c),a in agg.items()],'cand':cand,'info':{c:{k:info[c][k] for k in ['candidate_name','candidate_office','candidate_office_state','candidate_office_district','recipient_name']} for c in info}},open('fec_agg.json','w'))
