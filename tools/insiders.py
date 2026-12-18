import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *
import json,re,time,urllib.request,os,sys
UA={'User-Agent':'Worldview research corrections@rostralabs.app'}
def get(u):
    for t in range(4):
        try:return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
        except Exception as ex:
            if '404' in str(ex):return None
            time.sleep(2+3*t)
M=json.load(open(os.path.join(TOOLS,'cikmap.json')))
out='insiders2.json';R=json.load(open(out)) if os.path.exists(out) else {}
def tag(x,t):
    m=re.search(rf'<{t}>\s*(?:<value>)?\s*([^<]*?)\s*(?:</value>)?\s*</{t}>',x,re.S);return m.group(1).strip() if m else ''
for co,v in M.items():
    if co in R:continue
    cik=v['cik'];j=get(f'https://data.sec.gov/submissions/CIK{cik:010d}.json');time.sleep(.15)
    if not j:R[co]={'err':1};continue
    s=json.loads(j);r=s['filings']['recent']
    idx=[i for i in range(len(r['form'])) if r['form'][i] in('4','3','4/A') and r['filingDate'][i]>=SINCE][:90]
    own={}
    for i in idx:
        acc=r['accessionNumber'][i].replace('-','');doc=r['primaryDocument'][i].split('/')[-1]
        x=get(f'https://www.sec.gov/Archives/edgar/data/{cik}/{acc}/{doc}');time.sleep(.13)
        if not x:continue
        x=x.decode('utf8','ignore')
        if tag(x,'issuerCik').lstrip('0')!=str(cik):continue
        owners=re.findall(r'<reportingOwner>(.*?)</reportingOwner>',x,re.S)
        if len(owners)!=1:continue
        o=owners[0];nm=tag(o,'rptOwnerName');ocik=tag(o,'rptOwnerCik')
        rows={}
        for blk in re.findall(r'<nonDerivative(?:Transaction|Holding)>(.*?)</nonDerivative(?:Transaction|Holding)>',x,re.S):
            sec=tag(blk,'securityTitle');sh=tag(blk,'sharesOwnedFollowingTransaction');di=tag(blk,'directOrIndirectOwnership');nat=tag(blk,'natureOfOwnership')
            if not sh:continue
            try:sh=float(sh)
            except:continue
            rows[(sec,di,nat)]=sh
        if not rows:continue
        per=tag(x,'periodOfReport') or r['filingDate'][i]
        O=own.setdefault(ocik,{'name':nm,'cik':ocik,'date':per,'url':f'https://www.sec.gov/Archives/edgar/data/{cik}/{acc}/{doc}','title':tag(o,'officerTitle'),'acc':{}})
        if per>O['date']:O['date']=per;O['url']=f'https://www.sec.gov/Archives/edgar/data/{cik}/{acc}/{doc}'
        for (a,b,c),v2 in rows.items():
          k='|'.join((a,b,c));pv=O['acc'].get(k)
          if not pv or pv[0]<per:O['acc'][k]=[per,v2]
    facts=get(f'https://data.sec.gov/api/xbrl/companyconcept/CIK{cik:010d}/dei/EntityCommonStockSharesOutstanding.json');time.sleep(.15)
    so=None
    if facts:
        u=json.loads(facts)['units'].get('shares',[])
        if u:
            last=max(z['end'] for z in u);so=sum(z['val'] for z in u if z['end']==last and z['accn']==max(w['accn'] for w in u if w['end']==last));so={'end':last,'val':so}
    R[co]={'owners':[{**o,'rows':[k.split('|')+[v[1],v[0]] for k,v in o['acc'].items()]} for o in own.values()],'so':so}
    json.dump(R,open(out,'w'))
    print(co,len(idx),len(own),so,flush=True)
print('DONE')
