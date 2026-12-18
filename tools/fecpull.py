import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *
import json,urllib.request,urllib.parse,time,os
K=FECKEY()
D=json.load(open(DATA))
out={}
for e in D['entities']:
    pac=e.get('pac')
    if not pac or not pac.get('fec'):continue
    cid=pac['fec'];rows=[];q={'committee_id':cid,'two_year_transaction_period':CYCLE,'line_number':'F3X-23','per_page':100,'api_key':K,'sort':'-disbursement_date'}
    for page in range(40):
        u='https://api.open.fec.gov/v1/schedules/schedule_b/?'+urllib.parse.urlencode(q)
        for t in range(3):
            try:d=json.load(urllib.request.urlopen(u,timeout=60));break
            except Exception as ex:print('retry',ex);time.sleep(5)
        rs=d.get('results',[])
        rows+= [{k:r.get(k) for k in ['candidate_id','candidate_name','candidate_office','candidate_office_state','candidate_office_district','recipient_name','recipient_committee_id','disbursement_amount','disbursement_date','memoed_subtotal']} for r in rs]
        li=d['pagination'].get('last_indexes')
        if not rs or not li:break
        q['last_index']=li['last_index'];q['last_disbursement_date']=li['last_disbursement_date']
        time.sleep(.3)
    out[e['id']]={'cmte':cid,'rows':rows};print(e['id'],len(rows),d['pagination']['count'])
json.dump(out,open('fec_b.json','w'))
