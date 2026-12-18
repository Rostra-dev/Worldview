# Merge SEC-derived companies (revenue, sector, 13G/13D owners) into data.json
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *
import json,re,datetime,collections
from expnames import nice,sector
D=json.load(open(DATA));E={e['id']:e for e in D['entities']};S=D['sources']
C=json.load(open(os.path.join(CACHE,'uscands2.json')))
N=int(sys.argv[1]) if len(sys.argv)>1 else 500
EXCL={'TYGO','PAGP','ATH-PA','CQP','MPLX'}
NM={'Southern':'Southern Company','American International':'AIG','Autonation':'AutoNation','Carmax':'CarMax','Nextera Energy':'NextEra Energy','Autozone':'AutoZone','Firstenergy':'FirstEnergy','Berkley W R':'W. R. Berkley','Borgwarner':'BorgWarner','Mastec':'MasTec','Southern Copper Corp/':'Southern Copper','Davita':'DaVita','Vertex Pharmaceuticals Inc / Ma':'Vertex Pharmaceuticals','Hunt J B Transport Services':'J.B. Hunt','V F':'VF','Centerpoint Energy':'CenterPoint Energy','Jetblue Airways':'JetBlue','Keycorp':'KeyCorp','AMETEK Inc/':'AMETEK','Price T Rowe':'T. Rowe Price','Moodys':"Moody's",'News':'News Corp','Fox':'Fox Corporation','Pultegroup':'PulteGroup','Sherwin Williams':'Sherwin-Williams','Gap':'Gap Inc.','Ball':'Ball Corporation','Crown':'Crown Holdings','Post':'Post Holdings','Williams':'Williams Companies','Equitable':'Equitable Holdings','APi':'APi Group','Rocket':'Rocket Companies','Andersons':'The Andersons','Honeywell International':'Honeywell','Capital One Financial':'Capital One','C. H. Robinson Worldwide':'C.H. Robinson','Plains All American':'Plains All American','Thermo Fisher Scientific':'Thermo Fisher','Coinbase Global':'Coinbase','Cognizant Technology Solutions':'Cognizant','Royal Caribbean Cruises':'Royal Caribbean','Goodyear Tire & Rubber':'Goodyear','Westinghouse Air Brake Technologies':'Wabtec','Expeditors International of Washington':'Expeditors','Hilton Worldwide':'Hilton','Lithia Motors':'Lithia','Performance Food':'Performance Food Group','LyondellBasell Industries':'LyondellBasell','Advanced Micro Devices':'AMD','Automatic Data Processing':'ADP','Air Products & Chemicals':'Air Products','Gold.com':'Gold.com','Somnigroup International':'Somnigroup (Tempur Sealy)','Penske Automotive':'Penske Automotive Group','Asbury Automotive':'Asbury Automotive Group','Charter Communications':'Charter Communications'}
SECO={'3M':'ind','Rockwell Automation':'ind','GXO Logistics':'move','XPO':'move','Airbnb':'media','Sherwin-Williams':'ind','Moody\'s':'fin','Waste Connections':'ind','Icahn Enterprises':'fin','Cintas':'ind','Avis Budget':'move','Hertz Global':'move','Ryder System':'move','Flutter Entertainment':'media','TD Synnex':'tech','Ingram Micro':'tech','Arrow Electronics':'tech','Avnet':'tech','Insight Enterprises':'tech','Weyerhaeuser':'ind','Gold.com':'fin','Somnigroup (Tempur Sealy)':'cons','Newell Brands':'cons','Booking Holdings':'move','Expedia':'move','Aramark':'cons','Seaboard':'cons'}
MAN={'VLO':'o-valero-energy','LOW':'o-lowe-s','GE':'o-ge-aerospace','SCHW':'o-charles-schwab','CHRW':'o-c-h-robinson'}
def sl(n):
  import unicodedata;n=unicodedata.normalize('NFKD',n).encode('ascii','ignore').decode().lower().replace('&',' and ').replace("'",'')
  return re.sub(r'[^a-z0-9]+','-',n).strip('-')
MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
def fd(s):
  try:d=datetime.date.fromisoformat(s[:10]);return f'{MON[d.month-1]} {d.day}, {d.year}'
  except:
    m=re.match(r'(\d\d)/(\d\d)/(\d{4})',s or '')
    return f'{MON[int(m.group(1))-1]} {int(m.group(2))}, {m.group(3)}' if m else s
into=collections.defaultdict(list)
for l in D['links']:into[l['to']].append(l)
persons={}
for i,e in E.items():
  if e['type'] in('person',):
    t=e['name'].lower().replace('.','').split();persons[(t[0],t[-1])]=i
INST=[(r'vanguard','vanguard'),(r'blackrock','blackrock'),(r'state street','statestreet'),(r'^fmr|fidelity management','fidelity'),(r'capital world','capitalworld'),(r'capital research global','capresearch'),(r'capital international investors','capintl'),(r'wellington management','wellington'),(r'dodge','dodgecox'),(r'harris associates','harrisassoc'),(r'pnc financial','pnc'),(r'jpmorgan','jpm'),(r'morgan stanley','morganstanley'),(r'goldman sachs','goldman'),(r'berkshire hathaway','berkshire'),(r'lilly endowment','lillyendow'),(r'^ubs','ubs'),(r'silver lake','silverlake'),(r'sumitomo mitsui trust','smtam'),(r'nomura asset','nomuraam')]
CORPW=r'\b(llc|l\.?p\.?|inc|corp|corporation|company|co|management|capital|partners|fund|trust|bank|group|holdings?|advisors?|investors?|associates|ltd|limited|plc|gmbh|s\.?a\.?r\.?l|foundation|endowment|n\.?a\.?|ag|sa|lp|llp|asset|securities|financial|investment|ventures|family|estate|global|international)\b'
ALIAS=[(r'mozart|blackstone|argon holdco','blackstone',None,None),(r'hellman','f-hellman-friedman','Hellman & Friedman','financial'),(r'carlyle','f-carlyle','Carlyle','financial'),(r'ecp controlco|energy capital partners','f-energy-capital-partners','Energy Capital Partners','financial'),(r'lightning power|granite energy','f-ls-power','LS Power','financial'),(r'agnelli|exor n','f-exor','Exor (Agnelli family)','family'),(r'alerian|alps advisors','f-alps-alerian','ALPS Advisors (Alerian MLP ETF)','financial'),(r'wilhelmsen','f-wilhelmsen','A. Wilhelmsen (Norwegian family holding)','family'),(r'davis selected','f-davis-advisers','Davis Selected Advisers','financial'),(r'gates foundation trust','o-gates-foundation',None,None),(r'capital ventures international|susquehanna|sig brokerage','f-susquehanna','Susquehanna (SIG)','financial'),(r'steelmill|pointstate','f-pointstate','PointState Capital','financial'),(r'abrams capital','f-abrams-capital','Abrams Capital','financial'),(r'sb investment advisers|svf invest','f-softbank-vision','SoftBank Vision Fund','financial'),(r'samsung display','samsung',None,None),(r'japan post','f-japan-post','Japan Post Holdings','state'),(r'ssga|state street','statestreet',None,None),(r'franklin (resources|templeton)','franklin-templeton',None,None),(r't\.? rowe','t-rowe-price',None,None),(r'american international group','aig',None,None),(r'^bank of america','bofa',None,None),(r'principal global','principal-financial',None,None),(r'truist','f-truist','Truist','financial'),(r'janus','f-janus-henderson','Janus Henderson','financial'),(r'canadian imperial|cibc','f-cibc','CIBC','financial'),(r'invesco','f-invesco','Invesco','financial'),(r'norges','f-norges','Norges Bank Investment Management (Norway)','state'),(r'abu dhabi investment','f-adia','Abu Dhabi Investment Authority','state'),(r'qatar investment','f-qia','Qatar Investment Authority','state'),(r'gic private','f-gic','GIC (Singapore)','state'),(r'massachusetts financial','f-mfs','MFS Investment Management','financial'),(r'baillie','f-baillie-gifford','Baillie Gifford','financial'),(r'horton family','f-horton-family','Horton family','family'),(r'jane street','f-jane-street','Jane Street','financial'),(r'primecap','f-primecap','Primecap Management','financial'),(r'platinum equity','f-platinum-equity','Platinum Equity','financial'),(r'wh group','f-wh-group','WH Group','company'),(r'quantinno','f-quantinno','Quantinno Capital','financial'),(r'slate path','f-slate-path','Slate Path Capital','financial'),(r'william h\.? gates|^gates','o-gates-foundation',None,None)]
SKIP=[r'dan hagan']
PNI={'p-galkin-vladimir':('p-vladimir-galkin','Vladimir Galkin'),'p-subin-s':('p-neil-subin','Neil Subin'),'p-wynn-q':('p-kevyn-wynn','Kevyn Wynn'),'p-alecta-omsesidigt':('f-alecta','Alecta (Swedish pension fund)'),'p-frederick-ehrsam':('p-fred-ehrsam','Fred Ehrsam'),'p-carlos-helu':('p-carlos-slim','Carlos Slim'),'p-dart-bryan':('p-kenneth-dart','Kenneth Dart'),'p-jonathan-thayer':('p-jonathan-thayer','Jonathan Thayer'),'p-david-duffield':('p-david-duffield','David Duffield'),'p-tilman-fertitta':('p-tilman-fertitta','Tilman Fertitta'),'p-robert-reffkin':('p-robert-reffkin','Robert Reffkin')}
PN={'gates melinda':'Melinda French Gates','carlos slim':'Carlos Slim','dart kenneth':'Kenneth Dart','ernest c':'Ernest Garcia III','edward w':'Edward Stack','michael e. novogratz':'Michael Novogratz','ronald a':'Ronald Duncan','susan slavik':'Susan Slavik Williams','bom kim':'Bom Kim'}
newtype={}
newfin={};newper={}
def pretty(n):
  n=n.replace('&amp;','&').strip()
  n=re.sub(r'\s*/[A-Z]{2}/\s*$','',n)
  if n.upper()==n:n=' '.join(w if len(w)<=3 and not re.search('[AEIOU]',w) else w.capitalize() for w in n.split())
  n=re.sub(r',?\s+(LLC|L\.?P\.?|Inc\.?|LLP|Ltd\.?|Co\.?|Corp\.?|N\.A\.|S\.a\.r\.l\.?|Limited)$','',n,flags=re.I)
  return n.strip(' ,')
def who(ps):
  names=[p[0].replace('&amp;','&') for p in ps]
  for n in names:
    for rx,i,nm,ty in ALIAS:
      if re.search(rx,n,re.I):
        if nm:newfin[i]=nm;newtype[i]=ty
        return i,names[0]
  if any(re.search(x,names[0],re.I) for x in SKIP):return None,names[0]
  for n in names:
    if re.search(r'berkshire hathaway inc',n,re.I):return 'berkshire',n
  n=names[0];low=n.lower()
  for rx,i in INST:
    if re.search(rx,low):return i,n
  if not re.search(CORPW,low,re.I) and 2<=len(n.split())<=4:
    t=re.sub(r'[^a-z ]','',low.replace('.','')).split();t=[x for x in t if len(x)>1 or x==t[-1]]
    if t[-1] in('jr','sr','ii','iii'):t=t[:-1]
    k=(t[0],t[-1])
    if k in persons:return persons[k],n
    i='p-'+sl(t[0]+' '+t[-1])
    if i in PNI:
      j,nm2=PNI[i]
      if j.startswith('f-'):newfin[j]=nm2;newtype[j]='financial'
      elif j in E:return j,n
      else:newper[j]=nm2
      return j,n
    for k2,v2 in PN.items():
      if low.startswith(k2):newper[i]=v2;return i,n
    newper[i]=' '.join(w.capitalize() if w.isupper() or w.islower() else w for w in n.replace('.','. ').replace('  ',' ').split()).replace(' .','.') ;return i,n
  i='f-'+sl(pretty(n))[:40];newfin[i]=pretty(n);return i,n
added=0;enr=0;nl=0;out=[]
for c in C:
  if c['tk'] in EXCL:continue
  nm=NM.get(nice(c['name']),nice(c['name']))
  i=c['id'] or MAN.get(c['tk'])
  new=not i
  if new:
    if len(out)>=N:continue
    i=sl(nm)
    if i in E:i=i+'-co'
    E[i]={'id':i,'name':nm,'type':'company'};D['entities'].append(E[i]);added+=1
  out.append(i)
  e=E[i]
  e.setdefault('tk',c['tk']);e.setdefault('cik',c['cik'])
  if not e.get('rev'):
    k='x10k-'+c['tk'].lower();S[k]={'title':f"{nm} annual report, fiscal {c['yr']} (SEC filing data)",'url':f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={c['cik']}&type=10-K"}
    e['rev']=round(c['rev'],1);e['revSrc']=k;e['revNote']='Fiscal year ended '+fd(c['end']);enr+=1
  if not e.get('sec') and e['type']=='company':e['sec']=SECO.get(nm,sector(c['sic']))
  if e['type']!='company' or (into[i] and not new):continue
  if 'Ownership not traced' in e.get('note',''):e.pop('note')
  p=os.path.join(CACHE,'13g',f"{c['cik']}.json")
  if not os.path.exists(p):continue
  latest={}
  for r in json.load(open(p)):
    if not r['ps']:continue
    oid,rep=who(r['ps'])
    if not oid:continue
    pc=max(x[1] for x in r['ps'])
    key=rep.lower()
    if key not in latest or r['filed']>latest[key][1]['filed']:latest[key]=(oid,r,pc,rep)
  by=collections.defaultdict(list)
  for oid,r,pc,rep in latest.values():
    if pc<=100:by[oid].append((r,pc,rep))
  for oid in list(by):
    if oid!='vanguard':by[oid]=[max(by[oid],key=lambda x:(x[0]['filed'],x[1]))]
    by[oid]=[x for x in by[oid] if x[1]>=5]
    if not by[oid]:del by[oid]
  if 'vanguard' in by:
    nu=[x for x in by['vanguard'] if 'capital management' in x[2].lower() or 'portfolio management' in x[2].lower()]
    if nu:by['vanguard']=nu
  for oid,rs in by.items():
    if oid=='vanguard' and len(rs)>1:pc=round(sum(x[1] for x in rs),2);r=max(rs,key=lambda x:x[0]['filed'])[0];multi=True
    else:r,pc,rep=max(rs,key=lambda x:x[1]);multi=False
    k=f"g13-{oid}-{c['tk'].lower()}"[:60]
    holder=E[oid]['name'] if oid in E else newfin.get(oid) or newper.get(oid)
    asof=fd(r['event']) if r['event'] else fd(r['filed'])
    S[k]={'title':f"{holder} {r['form'].replace('SCHEDULE','Schedule')} on {nm} ({asof})",'url':r['url']}
    l={'from':oid,'to':i,'kind':'shares','pct':round(pc,2),'src':k,'basis':'SEC filing, '+fd(r['filed'])[:3]+' '+r['filed'][:4],'note':('Two Vanguard units combined, ' if multi else '')+'as of '+asof}
    if '13D' in r['form']:l['note']+='; a 13D means the holder may seek to influence the company'
    D['links'].append(l);into[i].append(l);nl+=1
  top=max([l.get('pct',0) for l in into[i]] or [0])
  if not into[i]:e['note']='No holder reports a stake above 5% in SEC filings'
def nn(x):
  x=x.lower().replace('&amp;','&');x=re.sub(r',.*$','',x);x=re.sub(r'\b(the|inc|corp|corporation|company|co|group|holdings?|plc|llc|ltd|limited|n\.?a|na|ag|lp|l\.p)\b|[^a-z0-9 ]',' ',x);return ' '.join(x.split())
byn={}
for k,e in E.items():
  if e['type'] in('company','financial','state','trust','family') and not k.startswith('f-'):byn.setdefault(nn(e['name']),k)
EXTRA={'wellington trust':'wellington','franklin mutual':'franklin-templeton','apollo management':'apollo-global-management','nomura':'nomuraam','bank of new york mellon':'o-bank-of-new-york-mellon','northern trust':'o-northern-trust','walgreens':'wba','sequoia capital':('f-sequoia','Sequoia Capital'),'ocm xi|oaktree':('f-oaktree','Oaktree Capital'),'gtcr':('f-gtcr','GTCR'),'winder pte':'f-gic','alecta':('f-alecta','Alecta (Swedish pension fund)'),'ralph lauren':'p-ralph-lauren','deutsche bank':('f-deutsche-bank','Deutsche Bank'),'td securities|toronto-dominion':('f-td-bank','TD Bank'),'pacer us':('f-pacer','Pacer ETFs'),'perpetual':('f-perpetual','Perpetual'),'venture global partners':('f-vg-founders','Venture Global founders\' partnership')}
remap={}
for i,n in list(newfin.items()):
  t=None
  for rx,v in EXTRA.items():
    if re.search(rx,n,re.I):t=v;break
  if t is None and nn(n) in byn:t=byn[nn(n)]
  if t is None:continue
  if isinstance(t,tuple):
    if t[0]!=i:remap[i]=t[0];newfin.pop(i);newfin[t[0]]=t[1]
    else:newfin[i]=t[1]
  else:remap[i]=t;newfin.pop(i)
for l in D['links']:
  if l['from'] in remap:l['from']=remap[l['from']]
for k in list(S):
  if k.startswith('g13-'):
    for a2,b2 in remap.items():
      if k.startswith('g13-'+a2+'-'):pass
if 'p-ralph-lauren' in remap.values() and 'p-ralph-lauren' not in E:newper['p-ralph-lauren']='Ralph Lauren'
print('REMAP',remap)
for i,n in newfin.items():
  if i not in E:
    E[i]={'id':i,'name':n,'type':newtype.get(i,'financial')};D['entities'].append(E[i])
    if E[i]['type']=='financial':E[i]['note']='An investment firm that reports a stake above 5% in at least one company in an SEC filing'
for i,n in newper.items():
  if i not in E:E[i]={'id':i,'name':n,'type':'person'};D['entities'].append(E[i])
json.dump(D,open(DATA,'w'),ensure_ascii=False,separators=(',',':'))
cm=json.load(open(os.path.join(TOOLS,'cikmap.json')))
for i in out:
  if i not in cm and E[i].get('cik'):cm[i]={'cik':E[i]['cik'],'tk':E[i]['tk'],'t':E[i]['name']}
json.dump(cm,open(os.path.join(TOOLS,'cikmap.json'),'w'),indent=0)
print('added',added,'rev filled',enr,'links',nl,'new financial',len(newfin),'new persons',len(newper))
print('PERSONS',newper);print('FIN',sorted(newfin.values()))
