# Key players batch 1: Bill Gates (through Cascade Investment) and Palantir. Each fact carries a source.
import os,sys,json;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from common import *
D=json.load(open(DATA));E={e['id']:e for e in D['entities']};S=D['sources']
SRC={
'rsg13d26':('Republic Services: Schedule 13D/A No. 28 by Cascade Investment and William H. Gates III, Aug 2026 (SEC)','https://www.sec.gov/Archives/edgar/data/0001060391/000110465926099242/primary_doc.xml'),
'an13d26':('AutoNation: Schedule 13D by Cascade Investment, Feb 2026 (via Stock Titan summary of the SEC filing)','https://www.stocktitan.net/sec-filings/AN/schedule-13d-autonation-inc-major-shareholder-acquisition-5-ffc76d1350b3.html'),
'eclown':('Ecolab ownership: Cascade Investment 10.4% (Simply Wall St, from SEC filings)','https://simplywall.st/stocks/us/materials/nyse-ecl/ecolab/ownership'),
'fs26':('Skift: Bill Gates’ firm buys more of Four Seasons, Dec 2026','https://skift.com/2026/12/09/bill-gates-firm-buys-more-of-four-seasons-values-it-at-11-billion/'),
'gftmsft':('IBTimes: the Gates Foundation Trust sells its last Microsoft shares (13F, Q1 2026)','https://www.ibtimes.com/why-bill-gatess-full-microsoft-exit-shouldnt-have-come-surprise-final-32-billion-sale-ends-3802959'),
'gftrustee':('Stocktwits: Gates is sole trustee of the foundation trust, managed by Cascade Asset Management','https://stocktwits.com/news-articles/markets/equity/bill-gates-foundation-sells-last-of-microsoft/cZXVn6yRekK'),
'pltr10q26':('Palantir 10-Q for the quarter ended Sep 30, 2026 (SEC): Class F shares and founder voting power','https://www.sec.gov/Archives/edgar/data/0001321655/000132165526000048/pltr-20260930.htm'),
'pltrpx26':('Palantir 2026 proxy statement (SEC)','https://www.sec.gov/Archives/edgar/data/0001321655/000132165526000019/pltr-20260423.htm'),
'x10k-pltr':('Palantir annual report, fiscal 2025 (SEC filing data)','https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=1321655&type=10-K'),
}
SECONDARY={'an13d26','eclown','fs26','gftmsft','gftrustee'}
for k,(t,u) in SRC.items():S[k]={'title':t,'url':u,**({'q':'s'} if k in SECONDARY else {})}
def ent(i,name,type,**kw):
    if i not in E:E[i]={'id':i,'name':name,'type':type};D['entities'].append(E[i])
    E[i].update(kw);return E[i]
def link(f,t,pct,src,note=None,kind='shares',**kw):
    D['links'][:]=[l for l in D['links'] if not(l['from']==f and l['to']==t)]
    l={'from':f,'to':t,'kind':kind,'src':src}
    if pct is not None:l['pct']=pct
    if note:l['note']=note
    l.update(kw);D['links'].append(l)
def role(p,org,orgName,title,src):
    D['roles'][:]=[r for r in D['roles'] if not(r['person']==p and r.get('org')==org and r['title']==title)]
    D['roles'].append({'person':p,'org':org,'orgName':orgName,'title':title,'current':True,'src':src})

# Bill Gates and Cascade
ent('p-bill-gates','Bill Gates','person',note='Co-founded Microsoft in 1975. He now owns less than 1% of it; most of his fortune sits in Cascade Investment, his private holding company, and he is sole trustee of the Gates Foundation Trust.')
ent('cascade-investment','Cascade Investment','company',sec='fin',note='Gates’s private holding company in Kirkland, Washington, founded in 1995. Its stakes are disclosed when they pass 5% of a public company.')
link('p-bill-gates','cascade-investment',100,'rsg13d26','Sole member of Cascade, per its SEC filings')
link('cascade-investment','o-republic-services',36.7,'rsg13d26','Still buying in 2026',basis='Aug 18, 2026')
link('cascade-investment','autonation',20.1,'an13d26','Rose through AutoNation’s buybacks, not new purchases',basis='Dec 31, 2025')
link('cascade-investment','o-ecolab',10.4,'eclown')
E['o-republic-services'].pop('note',None)
ent('four-seasons','Four Seasons Hotels and Resorts','company',sec=E.get('hilton',{}).get('sec','cons'),rev=0.737,revSrc='fs26',revNote='2025 revenue of Four Seasons Holdings (management and branded residences)',note='Luxury hotel operator based in Toronto. Kingdom Holding, controlled by Saudi Prince Alwaleed bin Talal, keeps 20.1%.')
link('cascade-investment','four-seasons',75.5,'fs26','71.25% since 2021, plus 4.275% bought from Kingdom Holding in Dec 2026')
gf=E['o-gates-foundation']
if gf.get('note','').startswith('Ownership not traced'):gf.pop('note')
gf['note']='The Gates Foundation Trust holds the foundation’s endowment; Bill Gates is its sole trustee and Cascade manages it. It sold its last Microsoft shares in 2026 and plans to spend everything and close by 2045.'
link('p-bill-gates','o-gates-foundation',None,'gftrustee','Sole trustee of the Gates Foundation Trust',kind='votes',maj=True)
role('p-bill-gates','o-gates-foundation','Gates Foundation','Sole trustee, Gates Foundation Trust','gftrustee')
role('p-bill-gates','cascade-investment','Cascade Investment','Sole member','rsg13d26')

# Palantir
ent('palantir','Palantir Technologies','company',sec='tech',tk='PLTR',cik=1321655,rev=4.475,revSrc='x10k-pltr',revNote='Fiscal year ended Dec 31, 2025',note='Data-analysis software for governments, militaries and large companies. Founded in 2003 with early funding from the CIA’s venture arm, In-Q-Tel.')
ent('pltr-founder-trust','Palantir founders’ voting trust','trust',note='Holds all 1,005,000 Class F shares. Their votes float so that the founders always control up to 49.999999% of the total, as long as they keep a minimum stake.')
link('pltr-founder-trust','palantir',49.999999,'pltr10q26','Class F shares: up to 49.999999% of the votes',kind='votes',basis='Sep 30, 2026')
for pid,nm,t,n in [('p-alex-karp','Alex Karp','Chief Executive Officer and co-founder','Co-founded Palantir in 2003 and has run it since.'),
                   ('p-peter-thiel','Peter Thiel','Chairman and co-founder','Co-founded PayPal and Palantir, made the first outside investment in Facebook, and started Founders Fund.'),
                   ('p-stephen-cohen','Stephen Cohen','President and co-founder','Co-founded Palantir in 2003.')]:
    ent(pid,nm,'person',note=n)
    link(pid,'pltr-founder-trust',None,'pltrpx26','A founder and party to the voting trust',kind='votes',maj=True)
    role(pid,'palantir','Palantir Technologies',t,'pltrpx26')
json.dump(D,open(DATA,'w'),ensure_ascii=False,separators=(',',':'))
print('ok')
