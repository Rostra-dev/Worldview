# Scorecard pilot: every layer for Apple from official sources (and marked secondary ones).
import os,sys,json;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from common import *
D=json.load(open(DATA));E={e['id']:e for e in D['entities']};S=D['sources']
SRC={
'aapl10k26':('Apple 10-K for fiscal 2026 (SEC)','https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/aapl-20260926.htm'),
'aaplex21':('Apple 10-K fiscal 2026, Exhibit 21.1: subsidiaries (SEC)','https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/a10-kexhibit21109262026.htm'),
'aaplnews26':('Apple Newsroom: Tim Cook to become executive chairman, John Ternus to become CEO (Apr 2026)','https://apple.com/newsroom/2026/04/tim-cook-to-become-apple-executive-chairman-john-ternus-to-become-apple-ceo/'),
'applepol':('Apple: public policy advocacy','https://www.apple.com/public-policy-advocacy/'),
'usasp_aapl':('USAspending.gov: Apple Inc. recipient profile','https://www.usaspending.gov/recipient/09c94e6e-003f-7a9a-a6a9-2305eb5b6025-P/all'),
'vt_aapl':('Violation Tracker (Good Jobs First): Apple Inc.','https://violationtracker.goodjobsfirst.org/parent/apple-inc'),
'proton25':('9to5Mac: Apple fined a total of $851M last year (Proton tally, Jan 2026)','https://9to5mac.com/2026/01/28/apple-was-fined-a-total-of-851m-last-year-for-privacy-and-antitrust-violations'),
}
for k,(t,u) in SRC.items():S[k]={'title':t,'url':u}
a=E['apple']
a.update(rev=478.8,revSrc='aapl10k26',revNote='Fiscal year ended Sep 26, 2026')
a['emp']={'n':167000,'asof':'2026-09-26','src':'aapl10k26','note':'Full-time equivalent employees'}
a['subs']={'src':'aaplex21','list':[['Apple Asia Limited','Hong Kong'],['Apple Asia LLC','Delaware, US'],['Apple Canada Inc.','Canada'],['Apple Computer Trading (Shanghai) Co., Ltd.','China'],['Apple Distribution International Limited','Ireland'],['Apple Europe Limited','United Kingdom'],['Apple India Private Limited','India'],['Apple Insurance Company, Inc.','Arizona, US'],['Apple Japan, Inc.','Japan'],['Apple Korea Limited','South Korea'],['Apple Operations International Limited','Ireland'],['Apple Operations Limited','Ireland'],['Apple Operations Mexico, S.A. de C.V.','Mexico'],['Apple Pty Limited','Australia'],['Apple Services Pte. Ltd.','Singapore'],['Apple South Asia (Thailand) Limited','Thailand'],['Apple South Asia Pte. Ltd.','Singapore'],['Apple Vietnam Limited Liability Company','Vietnam'],['Braeburn Capital, Inc.','Nevada, US'],['iTunes K.K.','Japan']],
 'note':'Apple lists only its significant subsidiaries. SEC rules let a company leave out the rest when, together, they would not be significant.'}
a['trade']={'year':2025,'src':'applepol','note':'Apple publishes the list but not its dues or how much of them goes to lobbying. It says it does not let dues be used for political contributions.',
 'list':['ACT | The App Association','Arizona Technology Council','Brazil-U.S. Business Council','Business Council of Alabama','Business Roundtable','Canadian American Business Council','Center for Cybersecurity Policy and Law','Center for Global Regulatory Cooperation','Chamber of Progress','Computer & Communications Industry Association','Compete America','Consumer Technology Association','CTIA','Digital Media Association','GPS Innovation Alliance','Information Technology Industry Council','IT Caucus of the Texas House of Representatives','National Foreign Trade Council','NetChoice','Oklahoma State Chamber of Commerce','Portable Rechargeable Battery Association','Reform Government Surveillance Coalition','Repair Done Right','Retail Industry Leaders Association','Silicon Valley Leadership Group','Software & Information Industry Association','State Government Affairs Council','TechNet','Technology Association of Georgia','Telecommunications Industry Association','Texas Association of Business','American Uzbekistan Chamber of Commerce','United States ITU Association','United States Council for International Business','United States Information Technology Office','US-Africa Business Center','US-ASEAN Business Council','US-Bangladesh Business Council','US-China Business Council','US-Egypt Business Council','US-GCC Business Initiative','US-India Business Council','US-Japan Business Council','US-Kazakhstan Business Council','US-Korea Business Council','US-Pakistan Business Council','US-Taiwan Business Council','US-Türkiye Business Council','US-UK Business Council','Washington Area State Relations Group','Washington Technology Industry Association']}
a['states']={'n':50,'dc':True,'year':2025,'src':'applepol'}
a['fed']={'total':35486357.99,'n':2871,'since':2008,'latest':9211.93,'src':'usasp_aapl','note':'Contracts and other awards paid to Apple directly. Agencies buy most Apple products through resellers, so that spending is recorded under the resellers instead.'}
a['pen']={'total':1548866606,'n':34,'since':2000,'src':'vt_aapl','groups':[['Consumer protection',765645440,14],['Competition',653750000,3],['Safety',70096505,7],['Employment',58128508,5],['Environment',779241,4]],
 'note':'US cases only, from more than 400 agencies plus settled class actions. It includes $450 million for the e-book price-fixing case and $310 million for slowed iPhones. Fines abroad are not counted: a Proton tally puts Apple’s 2025 fines from regulators worldwide at $851 million.','src2':'proton25'}
# leadership change, Sep 1, 2026
for r in D['roles']:
    if r['person']=='p-tim-cook' and r.get('org')=='apple' and r.get('current'):r.update(title='Executive Chair',src='aaplnews26')
    if r.get('org')=='apple' and E.get(r['person'],{}).get('name')=='Art Levinson' and r.get('current'):r.update(title='Lead independent director',src='aaplnews26')
if 'p-john-ternus' not in E:E['p-john-ternus']={'id':'p-john-ternus','name':'John Ternus','type':'person','note':'Apple’s CEO since September 1, 2026, after 25 years in its product teams, most recently as head of hardware engineering.'};D['entities'].append(E['p-john-ternus'])
if not any(r['person']=='p-john-ternus' and r.get('org')=='apple' for r in D['roles']):D['roles'].append({'person':'p-john-ternus','org':'apple','orgName':'Apple','title':'CEO','current':True,'src':'aaplnews26'})
json.dump(D,open(DATA,'w'),ensure_ascii=False,separators=(',',':'))
print('apple pilot ok')
