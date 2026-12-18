# Hand-curated batch 1: largest US private companies, mutual insurers and co-ops. Each fact carries a source.
import os,sys,json;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from common import *
D=json.load(open(DATA));E={e['id']:e for e in D['entities']};S=D['sources']
SRC={
'fbfam26':('Forbes: America’s Largest Family Businesses (May 2026), via Yahoo Finance','https://finance.yahoo.com/markets/stocks/articles/forbes-unveils-inaugural-ranking-top-133239682.html'),
'cargillfam':('Wikipedia: Cargill family','https://en.wikipedia.org/wiki/Cargill_family'),
'bechtelbb':('Bloomberg Billionaires Index: Riley Bechtel (Forbes revenue estimate, 2025)','https://www.bloomberg.com/billionaires/profiles/riley-p-bechtel/'),
'bechtelw':('Wikipedia: Bechtel','https://en.wikipedia.com/wiki/Bechtel'),
'entfin':('Enterprise Mobility: financial information','https://www.enterprisemobility.com/en/about/financial-information.html'),
'entfy25':('Travel Daily News: Enterprise Mobility reports FY2025 results','https://www.traveldailynews.com/ground-transportation/enterprise-mobility-reports-record-fy25-performance-and-39-billion-in-revenue/'),
'entbrands':('Automotive Fleet: Enterprise Mobility FY2025 (brands)','https://automotive-fleet.com/news/enterprise-fleet-management-surpasses-900000-vehicles-in-us-canada'),
'lovesw':('Wikipedia: Love’s','https://en.wikipedia.org/wiki/Love%27s'),
'lovesyf':('Yahoo Finance: Who owns Love’s gas stations? (Forbes 2025 revenue)','https://finance.yahoo.com/sectors/energy/articles/owns-loves-gas-stations-184500905.html'),
'meijerw':('Wikipedia: Meijer','https://Www.Wikipedia.org/wiki/Meijer'),
'wawaw':('Wikipedia: Wawa','https://en.wikipedia.org/wiki/Wawa_(company)'),
'wawarev':('WMMR: Wawa’s 2025 revenue per Forbes','https://wmmr.com/2026/01/22/wawa-dominates-as-pennsylvania-largest-private-company/'),
'sheetzown':('CSP Daily News: Sheetz says Forbes got it wrong (ownership)','https://www.cspdailynews.com/company-news/sheetz-says-forbes-got-it-wrong'),
'sheetzrev':('Mass Market Retailers: Sheetz named retailer of the year (Forbes revenue)','https://massmarketretailers.com/sheetz-named-convenience-retailer-of-the-year/'),
'sgwsw':('Wikipedia: Southern Glazer’s Wine and Spirits','https://en.wikipedia.org/wiki/Southern_Glazer%27s_Wine_and_Spirits'),
'sgwsmerge':('Bev Info Group: Southern Glazer’s, a history of growth','https://bevinfogroup.com/2018/07/10/southern-glazers-a-history-of-growth/'),
'reyesw':('Wikiwand (Wikipedia): Reyes Holdings','https://wikiwand.com/en/Reyes_Holdings'),
'reyeshist':('Reyes Holdings: history','https://reyesholdings.com/about/history'),
'coxboard':('Cox Enterprises: board of directors','https://www.coxenterprises.com/about-us/corporate-leadership/board-of-directors'),
'coxbrands':('Yes Press: Cox Enterprises','https://yespress.io/cox-enterprises'),
'bbgsemafor':('Semafor: Bloomberg’s post-Mike moves are in motion (Jul 2026)','https://semafor.com/article/07/28/2026/bloombergs-post-mike-moves-are-in-motion'),
'bbgw':('Wikipedia: Bloomberg L.P.','https://en.wikipedia.org/wiki/Bloomberg_L.P.'),
'hyvee':('Hy-Vee: our company','https://hy-vee.com/corporate/our-company'),
'hyveerev':('Anglera: Hy-Vee retailer playbook (NRF 2025 sales)','https://www.anglera.com/blog/hy-vee-retailer-playbook'),
'sffort':('Fortune: State Farm Insurance','https://fortune.com/company/state-farm-insurance-cos/fortune500/'),
'sf25':('Coverager: State Farm reports 2025 results','https://coverager.com/state-farm-reports-2025-results/'),
'lmown':('Insurance Business: Liberty Mutual company profile','https://www.insurancebusinessmag.com/us/companies/liberty-mutual/67020/'),
'lm25':('Insurance Business: Liberty Mutual’s 2025 results','https://www.insurancebusinessmag.com/us/news/breaking-news/liberty-mutuals-best-year-hides-a-retail-business-in-retreat-567510.aspx'),
'nw25':('Insurance Journal: Nationwide 2025 results','https://www.insurancejournal.com/news/national/2026/04/07/864774.htm'),
'nwf500':('Nationwide: rises to No. 69 on the Fortune 500','https://news.nationwide.com/from-mutual-roots-to-a-modern-leader-nationwide-rises-to-no-69-on-fortune-500-list/'),
'nwm25':('Northwestern Mutual: 2025 financial results','https://www.northwesternmutual.com/2025-annual-report/detailed-financial-results/'),
'nyl25':('New York Life: record 2025 results','https://www.newyorklife.com/newsroom/2026/record-financial-results-for-2025'),
'usaa25':('USAA: 2025 report to members','https://www.usaa.com/about/annual-report-members/'),
'usaasar':('San Antonio Report: USAA’s 2025 members report','https://sanantonioreport.org/usaa-capital-growth-members-report-2025-lower-insurance-rates/'),
'dfa':('Dairy Farmers of America: USDA grant release (Feb 2026)','https://www.dfamilk.com/stories-inspiration/press/dfa-gets-$46m-for-amp-grant'),
'dfa23':('Dairy Foods: DFA 2023 net sales','https://www.dairyfoods.com/articles/keyword/4919-earnings-of-dairy-companies'),
'ejw':('Wikipedia: Edward Jones Investments','https://en.wikipedia.org/wiki/Edward_Jones_Investments'),
'ej25':('Multiples: Edward Jones 2025 results','https://multiples.vc/private-comps/edward-jones'),
}
for k,(t,u) in SRC.items():S[k]={'title':t,'url':u}
def ent(i,name,type,**kw):
    if i not in E:E[i]={'id':i,'name':name,'type':type};D['entities'].append(E[i])
    E[i].update(kw);return E[i]
def link(f,t,pct,src,note=None,kind='shares',basis=None):
    D['links'][:]=[l for l in D['links'] if not(l['from']==f and l['to']==t)]
    l={'from':f,'to':t,'kind':kind,'src':src}
    if pct is not None:l['pct']=pct
    if note:l['note']=note
    if basis:l['basis']=basis
    D['links'].append(l)
def brand(i,name,parent,src):
    ent(i,name,'brand');link(parent,i,None,src,kind='brand')
C=lambda i,n,rev,rs,rn,sec,note:ent(i,n,'company',rev=rev,revSrc=rs,revNote=rn,sec=sec,note=note) if rev else ent(i,n,'company',sec=sec,note=note)
# Cargill
C('cargill','Cargill',154,'fbfam26','Fiscal year ended May 31, 2025','cons','The largest private company in the United States. Founded in 1865 and still owned mostly by descendants of its founder.')
ent('f-cargill','Cargill-MacMillan family','family',note='Descendants of William Wallace Cargill and his son-in-law John MacMillan. About 80 family members share the stake.')
link('f-cargill','cargill',88,'fbfam26','Forbes estimate; the company does not publish its ownership')
# Bechtel
C('bechtel','Bechtel','23','bechtelbb','Forbes estimate, 2025','ind','Engineering and construction giant founded in 1898, led by Brendan Bechtel, the fifth generation of the family.')
E['bechtel']['rev']=23
ent('f-bechtel','Bechtel family','family',note='Five generations of Bechtels have run the company since Warren A. Bechtel founded it in 1898.')
link('f-bechtel','bechtel',None,'bechtelw','Family-owned; the size of the family’s stake is not published');[l.update(maj=True) for l in D['links'] if l['from']=='f-bechtel']
# Enterprise
C('enterprise-mobility','Enterprise Mobility',39,'entfy25','Fiscal year 2025, including subsidiaries and affiliate Enterprise Fleet Management','move','Car rental and fleet company founded by Jack Taylor in 1957. His granddaughter Chrissy Taylor is CEO.')
ent('f-taylor-enterprise','Taylor family (Enterprise)','family',note='The family of Enterprise founder Jack Taylor, which has kept the company private since 1957.')
link('f-taylor-enterprise','enterprise-mobility',100,'entfin','The company describes itself as privately owned by the Taylor family')
brand('b-national-car-rental','National Car Rental','enterprise-mobility','entbrands');brand('b-alamo','Alamo','enterprise-mobility','entbrands')
# Love's
C('loves','Love’s Travel Stops',21.6,'lovesyf','Forbes estimate, 2025','retail','Truck stops and convenience stores founded by Tom and Judy Love in Oklahoma in 1964.')
ent('f-love','Love family','family',note='Judy Love and the four children of co-founder Tom Love, who died in 2023.')
link('f-love','loves',100,'lovesw')
# Meijer
C('meijer','Meijer',None,None,None,'retail','Midwestern supercenter chain founded in 1934 by Hendrik Meijer.')
ent('f-meijer','Meijer family','family',note='Led by Hank and Doug Meijer, grandsons of the founder.')
link('f-meijer','meijer',100,'meijerw','Through Meijer Companies Ltd.')
# Wawa
C('wawa','Wawa',18.64,'wawarev','Forbes estimate, 2025','retail','Convenience-store chain founded by Grahame Wood in 1964, growing out of the Wood family’s dairy.')
ent('f-wood-wawa','Wood family (Wawa)','family',note='Descendants of George Wood, who started the Wawa Dairy Farm in 1890.')
ent('wawaesop','Wawa employees','crowd',note='Employees hold shares through an employee stock ownership plan started in 1992.')
link('f-wood-wawa','wawa',59,'wawaw');link('wawaesop','wawa',41,'wawaw','Through the employee stock ownership plan')
# Sheetz
C('sheetz','Sheetz',11,'sheetzrev','About $11 billion, Forbes estimate','retail','Convenience-store chain founded in Altoona, Pennsylvania, in 1952 and run by the Sheetz family.')
ent('f-sheetz','Sheetz family','family');ent('sheetzemp','Sheetz employees','crowd')
link('f-sheetz','sheetz',90,'sheetzown','Reported; the company does not publish exact figures');link('sheetzemp','sheetz',10,'sheetzown','Reported')
# Southern Glazer's
C('southern-glazers','Southern Glazer’s Wine and Spirits',25,'sgwsw','2026','cons','The largest wine and spirits distributor in the US, formed in 2016 when Southern Wine & Spirits merged with Glazer’s.')
ent('f-chaplin','Chaplin family','family',note='Harvey Chaplin co-founded Southern Wine & Spirits in 1968; his son Wayne Chaplin is CEO.')
ent('f-glazer-sgws','Glazer family','family',note='Bennett Glazer, grandson of Louis Glazer, is executive vice chairman.')
link('f-chaplin','southern-glazers',None,'sgwsmerge','The two families own it together; the split is not published')
link('f-glazer-sgws','southern-glazers',None,'sgwsmerge','The two families own it together; the split is not published')
# Reyes
C('reyes-holdings','Reyes Holdings',40,'reyesw','Reported','cons','Food and beverage distributor and bottler founded in 1976 by brothers Chris and Jude Reyes. Martin Brower supplies McDonald’s restaurants.')
ent('f-reyes','Reyes family','family',note='Brothers Chris and Jude Reyes are co-chairmen; Duke Reyes is CEO.')
link('f-reyes','reyes-holdings',100,'reyeshist','The company says it remains family-owned and family-run')
brand('b-martin-brower','Martin Brower','reyes-holdings','reyesw')
# Cox
C('cox-enterprises','Cox Enterprises',23,'coxboard','Company figure','media','Founded in 1898 when James M. Cox bought the Dayton Evening News. Its great-grandson Alex Taylor is chairman and CEO.')
ent('f-cox','Cox family','family',note='Heirs of Governor James M. Cox, including Jim Kennedy and Alex Taylor.')
link('f-cox','cox-enterprises',100,'coxboard','The company says it is privately held and family-owned')
for b,n in[('b-kelley-blue-book','Kelley Blue Book'),('b-autotrader','Autotrader'),('b-manheim','Manheim'),('b-axios','Axios')]:brand(b,n,'cox-enterprises','coxbrands')
# Bloomberg
C('bloomberg-lp','Bloomberg L.P.',15,'bbgsemafor','Forbes estimate','media','Financial data and news company founded in 1981. The Bloomberg Terminal is its main source of revenue.')
pb=ent('p-michael-bloomberg','Michael Bloomberg','person',note='Founder of Bloomberg L.P. and three-term mayor of New York City.')
link('p-michael-bloomberg','bloomberg-lp',88,'bbgsemafor','Forbes estimate. In 2026 he moved some shares to Bloomberg Philanthropies')
brand('b-bloomberg-news','Bloomberg News','bloomberg-lp','bbgw');brand('b-businessweek','Bloomberg Businessweek','bloomberg-lp','bbgw')
# Hy-Vee
C('hy-vee','Hy-Vee',14.19,'hyveerev','US retail sales, 2025','retail','Midwestern grocery chain founded in Iowa in 1930.')
ent('hyveeemp','Hy-Vee employees','crowd',note='Officers and managers hold stock directly; other employees hold it through the company’s retirement plan.')
link('hyveeemp','hy-vee',100,'hyvee','Employee-owned')
# Mutual insurers: owned by their customers
def mutual(i,n,rev,rs,rn,note,cid,cname,cnote,src,lnote):
    C(i,n,rev,rs,rn,'fin',note);ent(cid,cname,'crowd',note=cnote,ck='members');link(cid,i,100,src,lnote)
mutual('state-farm','State Farm',132.3,'sf25','2025 total revenue','The largest US car and home insurer. As a mutual company it has no shareholders.','sfpolicy','State Farm policyholders','Its roughly 97 million policies and accounts make customers the owners.','sffort','A mutual company, owned by its policyholders')
mutual('liberty-mutual','Liberty Mutual',50.5,'lm25','2025 total revenue','Boston insurer founded in 1912.','lmpolicy','Liberty Mutual policyholders','Through Liberty Mutual Holding Company, a mutual holding company.','lmown','Owned by its policyholders through a mutual holding company')
mutual('nationwide','Nationwide',73.2,'nw25','2025 sales and premiums','Columbus, Ohio, insurer founded in 1926; No. 69 on the 2026 Fortune 500.','nwpolicy','Nationwide policyholders','Nationwide is a mutual insurer with no outside shareholders.','nwf500','A mutual insurer')
mutual('northwestern-mutual','Northwestern Mutual',41,'nwm25','2025','Milwaukee life insurer and wealth manager, founded more than 165 years ago.','nwmpolicy','Northwestern Mutual policyowners','A mutual company, owned by the people who hold its policies.','nwm25','A mutual company')
mutual('new-york-life','New York Life',None,None,None,'Founded in 1845; the largest mutual life insurer in the US.','nylpolicy','New York Life policyholders','A mutual company, owned by its policyholders.','nyl25','A mutual life insurer')
mutual('usaa','USAA',None,None,None,'San Antonio bank and insurer for the military community. It stopped publishing revenue in its 2025 report.','usaamembers','USAA members','About 14.3 million members of the military community.','usaa25','A member-owned association')
# Co-op
C('dfa','Dairy Farmers of America',16.8,'dfa23','2023 net sales','cons','The largest US dairy cooperative.')
ent('dfamembers','DFA farmer-owners','crowd',note='About 9,500 dairy farmers.',ck='members')
link('dfamembers','dfa',100,'dfa','A farmer-owned cooperative')
# Edward Jones
C('edward-jones','Edward Jones',18,'ej25','2025 net revenue','fin','St. Louis brokerage founded in 1922, with about 20,000 financial advisors.')
ent('ejpartners','Edward Jones partners','crowd',note='Employees and retired employees who hold partnership stakes in The Jones Financial Companies.')
link('ejpartners','edward-jones',100,'ejw','A private partnership owned by its employees and retired employees')
json.dump(D,open(DATA,'w'),ensure_ascii=False,separators=(',',':'))
print('ok',len(D['entities']))
