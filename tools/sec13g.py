import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *
import json,urllib.request,time,re,os,sys
UA={'User-Agent':'Worldview research corrections@rostralabs.app'}
def get(u):
    for t in range(4):
        try:return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
        except Exception as ex:print('retry',u[-60:],ex);time.sleep(3)
T=json.load(open(os.path.join(TOOLS,'tickers.json')));CIK={v['ticker']:v['cik_str'] for v in T.values()}
CO=json.loads(sys.argv[1])
out={}
for co,tk in CO.items():
    cik=CIK[tk];sub=json.loads(get(f'https://data.sec.gov/submissions/CIK{cik:010d}.json'));r=sub['filings']['recent']
    rows=[]
    for i in range(len(r['form'])):
        if not (r['form'][i].startswith('SCHEDULE 13G') or r['form'][i].startswith('SCHEDULE 13D')) or r['filingDate'][i]<'2025-01-01':continue
        acc=r['accessionNumber'][i].replace('-','');doc=r['primaryDocument'][i].split('/')[-1]
        x=get(f'https://www.sec.gov/Archives/edgar/data/{cik}/{acc}/{doc}').decode('utf8','ignore');time.sleep(.15)
        ic=re.search(r'<issuerCik>(\d+)</issuerCik>',x)
        if not ic or int(ic.group(1))!=cik:continue
        ev=re.search(r'<eventDateRequiresFilingThisStatement>([^<]+)<',x)
        d13='13D' in r['form'][i]
        pat=r'<reportingPersonName>([^<]+)</reportingPersonName>.*?<percentOfClass>([^<]*)</percentOfClass>' if d13 else r'<reportingPersonName>([^<]+)</reportingPersonName>.*?<classPercent>([^<]*)</classPercent>'
        for m in re.finditer(pat,x,re.S):
            try:pc=float(m.group(2) or 0)
            except:continue
            rows.append({'who':m.group(1).strip(),'pct':pc,'form':r['form'][i],'event':ev.group(1) if ev else '','filed':r['filingDate'][i],'url':f'https://www.sec.gov/Archives/edgar/data/{cik}/{acc}/{doc}'})
    out[co]=rows;print(co,tk,len(rows),[(x['who'][:30],x['pct'],x['filed']) for x in rows][:8],flush=True)
json.dump(out,open(sys.argv[2] if len(sys.argv)>2 else 'sec13g.json','w'))
