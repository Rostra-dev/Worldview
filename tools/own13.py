# Scan Schedule 13G/13D filings (2025+) for each issuer CIK; writes cache/13g/<cik>.json
import json,urllib.request,time,re,os,sys,concurrent.futures as cf,threading
UA={'User-Agent':'Worldview research cato@rostralabs.app'};lock=threading.Lock();last=[0]
def get(u):
    for t in range(5):
        with lock:
            w=last[0]+.13-time.time()
            if w>0:time.sleep(w)
            last[0]=time.time()
        try:return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read().decode('utf8','ignore')
        except Exception as ex:time.sleep(2+t*2)
    return ''
def scan(cik):
    p=f'cache/13g/{cik}.json'
    if os.path.exists(p):return
    sub=json.load(open(f'cache/sub/{cik}.json')) if os.path.exists(f'cache/sub/{cik}.json') else None
    if sub is None:
        j=json.loads(get(f'https://data.sec.gov/submissions/CIK{cik:010d}.json'));r=j['filings']['recent']
        fl=[[r['form'][i],r['filingDate'][i],r['accessionNumber'][i],r['primaryDocument'][i]] for i in range(len(r['form']))]
    else:fl=sub['f']
    rows=[]
    for form,date,acc,doc in fl:
        if not form.startswith('SCHEDULE 13') or date<'2025-01-01':continue
        a=acc.replace('-','');u=f'https://www.sec.gov/Archives/edgar/data/{cik}/{a}/{doc.split("/")[-1]}'
        x=get(u)
        ic=re.search(r'<issuerCik>(\d+)</issuerCik>',x)
        if not ic or int(ic.group(1))!=cik:continue
        ev=re.search(r'<(?:eventDateRequiresFilingThisStatement|dateOfEvent)>([^<]+)<',x)
        d13='13D' in form
        pat=r'<reportingPersonName>([^<]+)</reportingPersonName>.*?<percentOfClass>([^<]*)</percentOfClass>' if d13 else r'<reportingPersonName>([^<]+)</reportingPersonName>.*?<classPercent>([^<]*)</classPercent>'
        ps=[]
        for m in re.finditer(pat,x,re.S):
            try:ps.append((m.group(1).strip(),float(re.sub(r'[^0-9.]','',m.group(2)) or 0)))
            except:pass
        if ps:rows.append({'form':form,'filed':date,'event':ev.group(1) if ev else '','url':u,'ps':ps})
    json.dump(rows,open(p,'w'))
ciks=json.loads(sys.argv[1])
with cf.ThreadPoolExecutor(8) as ex:
    for i,_ in enumerate(ex.map(scan,ciks)):
        if i%50==0:print(i,flush=True)
