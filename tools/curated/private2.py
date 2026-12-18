# Hand-curated batch 2. Each fact carries a source.
import os,sys,json;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from common import *
D=json.load(open(DATA));E={e['id']:e for e in D['entities']};S=D['sources']
SRC={
'fmrsec':('Fidelity Advisor Series VIII, Form N-14 filed with the SEC (2025): control of FMR','https://www.sec.gov/Archives/edgar/data/729218/000113322825001774/fas-efp14752_n14.htm'),
'fmrsec2':('Fidelity Central Investment Portfolios, SEC filing (2025): control of FMR','https://www.sec.gov/Archives/edgar/data/1303459/000130345925000109/filing10112.htm'),
'pilotbrk':('Berkshire Hathaway 10-Q, quarter ended June 2024 (SEC): Pilot acquisition','https://www.sec.gov/Archives/edgar/data/1067983/000095017024090305/Financial_Report.xlsx'),
'pilotnacs':('NACS: Pilot Flying J fully acquired by Berkshire Hathaway (Jan 2024)','https://www.convenience.org/stay-current/news/2024/jan/19/3-pilot-flying-j-acquired-berkshire-hathway_ops'),
'menardsw':('Wikipedia: Menards','https://en.wikipedia.org/wiki/Menards'),
'menardsbt':('BizTimes: John Menard Jr. (Wisconsin 275)','https://biztimes.com/john-menard-jr-wisconsin275'),
'wegmansfb':('Yahoo Finance: Wegmans makes Forbes’ list of largest family businesses (May 2026)','https://finance.yahoo.com/news/wegmans-makes-forbes-list-largest-162619040.html'),
'hlw':('Wikipedia: Hobby Lobby','https://en.wikipedia.org/wiki/Hobby_Lobby'),
'hlfortune':('Fortune: Hobby Lobby founder gives away company (Oct 2022)','https://fortune.com/2022/10/25/wealth-is-a-curse-hobby-lobby-founder-gives-away-company-god'),
}
for k,(t,u) in SRC.items():S[k]={'title':t,'url':u}
def ent(i,name,type,**kw):
    if i not in E:E[i]={'id':i,'name':name,'type':type};D['entities'].append(E[i])
    E[i].update(kw);return E[i]
def link(f,t,pct,src,note=None,kind='shares',**kw):
    D['links'][:]=[l for l in D['links'] if not(l['from']==f and l['to']==t)]
    l={'from':f,'to':t,'kind':kind,'src':src}
    if pct is not None:l['pct']=pct
    if note:l['note']=note
    l.update(kw);D['links'].append(l)
# Fidelity (FMR): two voting series
assert 'fidelity' in E
ent('f-johnson-fidelity','Johnson family (Fidelity)','family',note='Abigail Johnson, Fidelity’s CEO, and her relatives. Edward C. Johnson II took over the firm in 1943.')
ent('fmremp','Fidelity employees','crowd',note='Employees outside the Johnson family who hold FMR’s Series A voting shares.')
link('f-johnson-fidelity','fidelity',None,'fmrsec','The predominant owners of FMR, directly or through trusts. Their Series B shares carry 49% of the votes and are voted as one bloc',maj=True)
link('fmremp','fidelity',51,'fmrsec2','Series A shares carry 51% of the votes, spread across many employees',kind='votes',nctl=True)
# Pilot
ent('pilot','Pilot Travel Centers','company',sec='retail',note='The largest travel-center operator in North America, with the Pilot and Flying J brands. The Haslam family sold the last of its stake in January 2024.')
link('berkshire','pilot',100,'pilotbrk','Berkshire bought 38.6% in 2017, 41.4% in 2023 and the last 20% in January 2024')
# Menards
ent('menards','Menards','company',rev=13.4,revSrc='menardsbt',revNote='2023, as reported',sec='retail',note='The third-largest US home-improvement chain, after Home Depot and Lowe’s.')
ent('p-john-menard','John Menard Jr.','person',note='Founded Menards in 1960 and still owns it.')
link('p-john-menard','menards',100,'menardsw','Owned through his private company, Menard, Inc.')
# Wegmans
ent('wegmans','Wegmans','company',rev=14.3,revSrc='wegmansfb',revNote='Forbes, 2026',sec='retail',note='Rochester, New York, grocery chain run by chairman Danny Wegman and his daughter, CEO Colleen Wegman.')
ent('f-wegman','Wegman family','family')
link('f-wegman','wegmans',None,'wegmansfb','On Forbes’ list of the largest family businesses, where private companies are almost all more than half family-owned; the exact stake is not published',maj=True)
# Hobby Lobby
ent('hobby-lobby','Hobby Lobby','company',rev=7.9,revSrc='hlw',revNote='2023',sec='retail',note='Craft-store chain founded by David Green in Oklahoma City in 1972.')
ent('green-trust','Green family trust (Hobby Lobby)','trust',note='David Green moved all of Hobby Lobby’s voting stock into a trust in 2022, saying “wealth can be a curse.” The Green family runs it.')
link('green-trust','hobby-lobby',100,'hlfortune','All of the voting stock',kind='votes')
json.dump(D,open(DATA,'w'),ensure_ascii=False,separators=(',',':'))
print('ok')
