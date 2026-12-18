import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *
import json,re,time,urllib.request,urllib.parse,os,sys,unicodedata
UA={'User-Agent':'Worldview research corrections@rostralabs.app'}
d=json.load(open(DATA))
def n(s):
  s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower().replace('&',' and ').replace("'",'').replace('’','')
  s=re.sub(r'\b(the|inc|incorporated|corp|corporation|co|company|companies|plc|llc|ltd|limited|lp|sa|ag|nv|se|holdings?|group|usa|us|u s|na|n a|and its affiliates|international)\b',' ',s)
  return re.sub(r'[^a-z0-9]+',' ',s).strip()
cos=[e for e in d['entities'] if e['type'] in('company','financial') and not e['id'].startswith(('o-','r-'))]
ALIAS={'alphabet':['GOOGLE','ALPHABET'],'meta':['META PLATFORMS','FACEBOOK'],'msft':['MICROSOFT'],'jpm':['JPMORGAN'],'bofa':['BANK OF AMERICA'],'unh':['UNITEDHEALTH','UNITED HEALTH GROUP'],'pg':['PROCTER'],'cocacola':['COCA-COLA COMPANY','THE COCA-COLA'],'kraft':['KRAFT HEINZ'],'cvs':['CVS HEALTH'],'gm':['GENERAL MOTORS'],'ge':['GENERAL ELECTRIC'],'homedepot':['HOME DEPOT'],'jnj':['JOHNSON & JOHNSON'],'lilly':['ELI LILLY'],'exxon':['EXXON'],'kdp':['KEURIG DR PEPPER'],'amex':['AMERICAN EXPRESS'],'mcdonalds':['MCDONALD'],'disney':['WALT DISNEY','DISNEY'],'berkshire':['BERKSHIRE HATHAWAY'],'toyota':['TOYOTA'],'pepsico':['PEPSICO'],'ups':['UNITED PARCEL SERVICE','UPS'],'fedex':['FEDEX'],'lockheed':['LOCKHEED MARTIN'],'northrop':['NORTHROP GRUMMAN'],'boeing':['BOEING'],'wellsfargo':['WELLS FARGO'],'goldman':['GOLDMAN SACHS'],'morganstanley':['MORGAN STANLEY'],'spacex':['SPACE EXPLORATION TECHNOLOGIES','SPACEX'],'openai':['OPENAI'],'anthropic':['ANTHROPIC'],'bytedance':['BYTEDANCE','TIKTOK'],'tiktokus':['TIKTOK USDS'],'samsung':['SAMSUNG ELECTRONICS'],'sony':['SONY'],'nintendo':['NINTENDO'],'costco':['COSTCO WHOLESALE','COSTCO'],'nestle':['NESTLE USA','NESTLE'],'hershey':['HERSHEY'],'abinbev':['ANHEUSER-BUSCH','ANHEUSER BUSCH'],'loreal':['L\'OREAL USA','LOREAL'],'esteelauder':['ESTEE LAUDER'],'fidelity':['FMR','FIDELITY INVESTMENTS'],'aramco':['ARAMCO SERVICES','SAUDI ARAMCO'],'mufg':['MUFG']}
out='lda.json';R=json.load(open(out)) if os.path.exists(out) else {}
def get(u):
  for t in range(5):
    try:return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60))
    except Exception as ex:
      print('err',ex,u[-80:],file=sys.stderr,flush=True);time.sleep(20*(t+1) if '429' in str(ex) else 5)
  return None
for e in cos:
  if e['id'] in R:continue
  qs=ALIAS.get(e['id'],[e['name']])
  core=n(e['name']);rows=[];seen=set()
  for q in qs:
    for yr in (YEAR-1,YEAR):
      url='https://lda.gov/api/v1/filings/?'+urllib.parse.urlencode({'client_name':q,'filing_year':yr,'page_size':25})
      while url:
        j=get(url);time.sleep(1.2)
        if not j:break
        for r in j['results']:
          if r['filing_uuid'] in seen:continue
          cn=n(r['client']['name'])
          ok=any(cn==n(a) or cn.startswith(n(a)+' ') or n(a)==cn.split(' ')[0] and len(cn.split())<=2 for a in qs) or cn==core or cn.startswith(core+' ')
          if not ok:continue
          seen.add(r['filing_uuid'])
          acts=[{'code':a['general_issue_code'],'issue':a['general_issue_code_display'],'desc':(a['description'] or '')[:400],'gov':[g['name'] for g in a['government_entities']],
                 'lob':[[l['lobbyist']['id'],(l['lobbyist']['first_name'] or '').title(),(l['lobbyist']['last_name'] or '').title(),l['covered_position']] for l in a['lobbyists']]} for a in r['lobbying_activities']]
          rows.append({'uuid':r['filing_uuid'],'type':r['filing_type'],'yr':r['filing_year'],'per':r['filing_period'],'reg':r['registrant']['name'],'regid':r['registrant']['id'],'client':r['client']['name'],'cid':r['client']['id'],
            'self':bool(r['client'].get('client_self_select')) ,'income':r['income'],'exp':r['expenses'],'doc':r['filing_document_url'],'acts':acts})
        url=j.get('next')
        if len(rows)>400:break
  R[e['id']]=rows;json.dump(R,open(out,'w'))
  print(e['id'],len(rows),len({x['reg'] for x in rows}),flush=True)
print('DONE')
