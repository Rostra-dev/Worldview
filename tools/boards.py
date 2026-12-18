# Directors and top officers from SEC Forms 3/4 (2025-06 onward). Writes cache/boards/<cik>.json per company.
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *
import json,re,time,urllib.request,threading,concurrent.futures as cf
UA={'User-Agent':'Worldview research cato@rostralabs.app'};lock=threading.Lock();last=[0]
def get(u):
    for t in range(5):
        with lock:
            w=last[0]+.125-time.time()
            if w>0:time.sleep(w)
            last[0]=time.time()
        try:return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read().decode('utf8','ignore')
        except Exception as ex:
            if '404' in str(ex):return ''
            time.sleep(2+2*t)
    return ''
def tag(x,t):
    m=re.search(rf'<{t}>\s*(?:<value>)?\s*([^<]*?)\s*(?:</value>)?\s*</{t}>',x,re.S);return m.group(1).strip() if m else ''
SINCE='2025-06-01';MAXDOCS=110
def scan(item):
    co,cik=item;p=os.path.join(CACHE,'boards',f'{cik}.json')
    if os.path.exists(p):return
    j=get(f'https://data.sec.gov/submissions/CIK{cik:010d}.json')
    if not j:return
    r=json.loads(j)['filings']['recent']
    idx=[i for i in range(len(r['form'])) if r['form'][i] in('3','4','3/A','4/A') and r['filingDate'][i]>=SINCE][:MAXDOCS]
    people={}
    for i in idx:
        acc=r['accessionNumber'][i].replace('-','');doc=r['primaryDocument'][i].split('/')[-1]
        u=f'https://www.sec.gov/Archives/edgar/data/{cik}/{acc}/{doc}'
        x=get(u)
        if not x or tag(x,'issuerCik').lstrip('0')!=str(cik):continue
        for o in re.findall(r'<reportingOwner>(.*?)</reportingOwner>',x,re.S):
            oc=tag(o,'rptOwnerCik').lstrip('0');nm=tag(o,'rptOwnerName')
            if not oc or oc in people:continue
            d=tag(o,'isDirector') in('1','true');off=tag(o,'isOfficer') in('1','true');tt=tag(o,'officerTitle')
            if not d and not (off and re.search(r'chief executive|\bceo\b|chair',tt,re.I)):continue
            people[oc]={'name':nm,'dir':d,'title':tt if off else '','filed':r['filingDate'][i],'url':u}
    json.dump({'co':co,'people':people},open(p,'w'))
M=json.load(open(os.path.join(TOOLS,'cikmap.json')))
only=set(sys.argv[1:])
items=[(k,v['cik']) for k,v in M.items() if not only or k in only]
with cf.ThreadPoolExecutor(8) as ex:
    for n,_ in enumerate(ex.map(scan,items)):
        if n%25==0:print(n,len(items),flush=True)
print('done')
