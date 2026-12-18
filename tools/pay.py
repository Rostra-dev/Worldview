import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *
import json,re,time,urllib.request,os,html
UA={'User-Agent':'Worldview research corrections@rostralabs.app'}
def get(u):
    for t in range(4):
        try:return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=120).read()
        except Exception as ex:
            if '404' in str(ex):return None
            time.sleep(3+3*t)
M=json.load(open(os.path.join(TOOLS,'cikmap.json')));out='pay.json';R=json.load(open(out)) if os.path.exists(out) else {}
for co,v in M.items():
    if co in R:continue
    cik=v['cik'];j=get(f'https://data.sec.gov/submissions/CIK{cik:010d}.json');time.sleep(.5)
    if not j:R[co]=None;continue
    r=json.loads(j)['filings']['recent']
    ix=[i for i in range(len(r['form'])) if r['form'][i]=='DEF 14A'][:1]
    if not ix:R[co]=None;json.dump(R,open(out,'w'));print(co,'no proxy',flush=True);continue
    i=ix[0];acc=r['accessionNumber'][i].replace('-','');doc=r['primaryDocument'][i]
    url=f'https://www.sec.gov/Archives/edgar/data/{cik}/{acc}/{doc}'
    x=get(url);time.sleep(.8)
    if not x:R[co]=None;continue
    x=x.decode('utf8','ignore')
    ctx={}
    for m in re.finditer(r'<(?:xbrli:)?context\b[^>]*\bid="([^"]+)"[^>]*>(.*?)</(?:xbrli:)?context>',x,re.S):
        end=re.search(r'<(?:xbrli:)?(?:endDate|instant)>\s*([^<\s]+)\s*<',m.group(2));mem=re.search(r'<(?:xbrldi:)?explicitMember[^>]*>\s*([^<\s]+)\s*<',m.group(2))
        ctx[m.group(1)]=(end.group(1) if end else '',mem.group(1) if mem else None)
    def facts(name,num=True):
        o=[]
        pat=rf'<ix:{"nonFraction" if num else "nonNumeric"}([^>]*name="{name}"[^>]*)>(.*?)</ix:{"nonFraction" if num else "nonNumeric"}>'
        for m in re.finditer(pat,x,re.S):
            a=m.group(1);c=re.search(r'contextRef="([^"]+)"',a).group(1);txt=re.sub('<[^>]+>','',m.group(2))
            if num:
                try:val=float(txt.replace(',','').strip() or 0)
                except:continue
                sc=re.search(r'scale="(-?\d+)"',a);val*=10**int(sc.group(1)) if sc else 1
                if 'sign="-"' in a:val=-val
                o.append((ctx.get(c,('',None)),val))
            else:o.append((ctx.get(c,('',None)),html.unescape(txt).strip()))
        return o
    tc=facts('ecd:PeoTotalCompAmt');cap=facts('ecd:PeoActuallyPaidCompAmt');nm=facts('ecd:PeoName',False)
    if not tc:R[co]={'url':url,'filed':r['filingDate'][i],'peo':[]};json.dump(R,open(out,'w'));print(co,'no tags',flush=True);continue
    last=max(c[0] for c,_ in tc)
    peo=[]
    for (end,mem),val in tc:
        if end!=last:continue
        name=next((t for (e,m2),t in nm if m2==mem and (e==end or not e)),None) or next((t for (e,m2),t in nm if m2==mem),None)
        if not name and len([1 for (e,_),_ in tc if e==last])==1:name=next((t for _,t in nm),None)
        ap=next((v2 for (e,m2),v2 in cap if e==end and m2==mem),None)
        peo.append({'name':name,'mem':mem,'total':val,'cap':ap,'fy':end})
    R[co]={'url':url,'filed':r['filingDate'][i],'peo':peo}
    json.dump(R,open(out,'w'));print(co,[(p['name'],round(p['total']/1e6,1),p['fy']) for p in peo],flush=True)
print('DONE')
