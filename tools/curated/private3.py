# Hand-curated batch 3: employee-, member- and nonprofit-owned giants. Each fact carries a source.
import os,sys,json;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from common import *
D=json.load(open(DATA));E={e['id']:e for e in D['entities']};S=D['sources']
SRC={
'kiewit26':('Kiewit: 2026 basics (2025 revenue)','https://www.kiewit.com/wp-content/uploads/2026/08/EN_Basics-Page_Equipment_2026.pdf'),
'kiewitsr':('Kiewit: 2025 sustainability report','https://www.kiewit.com/wp-content/uploads/2026/06/2025-Sustainability-Report_EN_compressed.pdf'),
'graybar10k':('Graybar 10-K for 2025 (SEC)','https://www.sec.gov/Archives/edgar/data/205402/000020540226000015/c402-20251231x10k.htm'),
'graybarars':('Graybar 2025 annual report (SEC)','https://www.sec.gov/Archives/edgar/data/0000205402/000020540226000021/109462_GB_Annual_Report.pdf'),
'ace25':('Ace Hardware: 2025 annual report, message to shareholders','https://www.acehardware.com/2025-annualreport/message-to-shareholders/'),
'ace25q2':('Ace Hardware: second-quarter 2025 results','https://newsroom.acehardware.com/2025-08-27-ACE-HARDWARE-REPORTS-SECOND-QUARTER-2025-RESULTS'),
'lol24':('Land O’Lakes: 2024 annual report','https://issuu.com/landolakesinc1/docs/2024_land_o_lakes_inc._annual_report'),
'lolinv':('Land O’Lakes: investors','https://www.landolakesinc.com/investors'),
'tiaagov':('TIAA: governors and trustees','https://www.tiaa.org/public/about-tiaa/corporate-governance-leadership/tiaa-governors-trustees'),
'tiaabro':('TIAA: 2024 advisory vote brochure (governance structure)','https://tiaa.org/public/pdf/t/tiaa-advisory-vote-brochure-2024.pdf'),
'mcktax':('McKinsey & Company: UK tax strategy (ownership)','https://www.mckinsey.com/~/media/mckinsey/locations/Europe%20and%20middle%20east/united%20kingdom/overview/our_tax_strategy_final.pdf'),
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
ent('kiewit','Kiewit','company',rev=18.2,revSrc='kiewit26',revNote='2025',sec='ind',note='Omaha construction and engineering group, founded in 1884 by brothers Peter and Andrew Kiewit.')
ent('kiewitemp','Kiewit employees','crowd',note='Employee ownership at Kiewit dates to the 1930s, when Peter Kiewit began selling shares to his managers.')
link('kiewitemp','kiewit',100,'kiewitsr','The company describes itself as employee-owned')
ent('graybar','Graybar','company',rev=12.9,revSrc='graybarars',revNote='2025 net sales',sec='ind',note='St. Louis distributor of electrical, industrial and networking products, independent since 1925.')
ent('graybaremp','Graybar employees','crowd',note='Graybar files with the SEC because its employee shareholders are numerous, though its shares do not trade.')
link('graybaremp','graybar',100,'graybar10k','Employee-owned, per its 10-K')
ent('ace-hardware','Ace Hardware','company',rev=10.0,revSrc='ace25',revNote='Fiscal 2025',sec='retail',note='The largest hardware cooperative in the world, supplying more than 8,700 locally owned stores.')
ent('acemembers','Ace store owners','crowd',ck='members',note='The independent retailers who run Ace stores own the cooperative and share its profits as dividends.')
link('acemembers','ace-hardware',100,'ace25q2','A retailer-owned cooperative')
E['o-land-o-lakes'].update(rev=16,revSrc='lol24',revNote='2024 net sales',note='Farmer-owned cooperative founded in 1921 by 320 Minnesota dairy farmers. It also owns Purina animal feed and WinField United.')
ent('lolmembers','Land O’Lakes member-owners','crowd',ck='members',note='Dairy farmers and local agricultural co-ops.')
link('lolmembers','o-land-o-lakes',100,'lolinv','A privately held, member-owned cooperative')
E['o-tiaa'].update(note='Retirement provider for teachers and other nonprofit workers, founded with a grant from Andrew Carnegie in 1918.')
ent('tiaa-governors','TIAA Board of Governors','trust',note='A not-for-profit corporation that is TIAA’s sole stockholder and elects its trustees. Carnegie Corporation handed it TIAA’s stock in 1938.')
link('tiaa-governors','o-tiaa',100,'tiaabro','Sole stockholder')
E['o-mckinsey-company'].update(note='Management consulting firm founded in Chicago in 1926.',sec='fin')
ent('mckpartners','McKinsey partners','crowd',note='The firm is owned only by its partners, people who work in the business.')
link('mckpartners','o-mckinsey-company',100,'mcktax','Owned exclusively by its partners')
for i in ['o-land-o-lakes','o-tiaa','o-mckinsey-company']:
    if E[i].get('note','').startswith('Ownership not traced'):E[i].pop('note')
json.dump(D,open(DATA,'w'),ensure_ascii=False,separators=(',',':'))
print('ok')
