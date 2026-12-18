# Household brands for companies added from SEC filings. Each brand cites its owner's annual report (10-K), which names its brands.
import os,sys,json,re,unicodedata;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from common import *
D=json.load(open(DATA));E={e['id']:e for e in D['entities']};S=D['sources']
cm=json.load(open(os.path.join(TOOLS,'cikmap.json')))
def sl(n):n=unicodedata.normalize('NFKD',n).encode('ascii','ignore').decode().lower().replace('&',' and ').replace("'",'').replace('’','');return re.sub(r'[^a-z0-9]+','-',n).strip('-')
names={e['name'].lower():i for i,e in E.items()}
B={
'tjx':'T.J. Maxx|Marshalls|HomeGoods|Sierra','ross-stores':'Ross Dress for Less|dd’s DISCOUNTS','darden-restaurants':'Olive Garden|LongHorn Steakhouse|Yard House|Cheddar’s Scratch Kitchen|Ruth’s Chris Steak House',
'albertsons':'Safeway|Vons|Jewel-Osco|Acme Markets|Shaw’s','gap-inc':'Old Navy|Banana Republic|Athleta|Gap','vf':'The North Face|Vans|Timberland','pvh':'Calvin Klein|Tommy Hilfiger',
'booking-holdings':'Booking.com|Priceline|Kayak|OpenTable','expedia':'Expedia|Hotels.com|Vrbo','hilton':'Hampton by Hilton|Waldorf Astoria|DoubleTree','carnival':'Princess Cruises|Holland America Line|Carnival Cruise Line',
'royal-caribbean':'Celebrity Cruises|Royal Caribbean International','restaurant-brands-international':'Burger King|Tim Hortons|Popeyes|Firehouse Subs','philip-morris-international':'Marlboro|IQOS|Zyn',
'constellation-brands':'Corona|Modelo|Pacifico','monster-beverage':'Monster Energy|Reign','conagra-brands':'Birds Eye|Healthy Choice|Slim Jim|Duncan Hines|Marie Callender’s','mccormick':'French’s|Frank’s RedHot|Old Bay',
'post-holdings':'Honey Bunches of Oats|Pebbles|Grape-Nuts','newell-brands':'Rubbermaid|Sharpie|Yankee Candle|Coleman','somnigroup-tempur-sealy':'Tempur-Pedic|Sealy|Mattress Firm',
'fox-corporation':'Fox News|Fox Sports','news-corp':'The Wall Street Journal|New York Post|HarperCollins','paramount-skydance':'CBS|Paramount+|Nickelodeon|MTV|Paramount Pictures',
'charter-communications':'Spectrum','t-mobile':'Metro by T-Mobile','live-nation':'Ticketmaster','sirius-xm':'SiriusXM|Pandora','block':'Cash App|Square|Afterpay','fiserv':'Clover',
'doordash':'DoorDash|Wolt','wayfair':'Wayfair|Joss & Main','hertz-global':'Hertz|Dollar|Thrifty','avis-budget':'Avis|Budget|Zipcar','deere':'John Deere','stanley-black-and-decker':'DeWalt|Craftsman|Black+Decker',
'sherwin-williams':'Valspar|Sherwin-Williams','3m':'Post-it|Scotch','thor-industries':'Airstream|Jayco','polaris':'Indian Motorcycle|Polaris','caesars-entertainment':'Harrah’s|Caesars Palace',
'intercontinental-exchange':'New York Stock Exchange','capital-one':'Discover','ally-financial':'Ally Bank','dollar-tree':'Dollar Tree','dollar-general':'Dollar General|pOpshelf',
'lowes':'Lowe’s','bath-and-body-works':'Bath & Body Works','ulta-beauty':'Ulta Beauty','autozone':'AutoZone','oreilly-automotive':'O’Reilly Auto Parts','advance-auto-parts':'Advance Auto Parts|Carquest',
'smithfield-foods':'Smithfield|Eckrich|Nathan’s Famous','pilgrims-pride':'Pilgrim’s|Just Bare','chewy':'Chewy','airbnb':'Airbnb','carvana':'Carvana','southwest-airlines':'Southwest Airlines',
'tractor-supply':'Tractor Supply|Petsense','dicks-sporting-goods':'Dick’s Sporting Goods|Golf Galaxy','burlington-stores':'Burlington','kohls':'Kohl’s','caseys':'Casey’s','bjs-wholesale-club':'BJ’s Wholesale Club',
'sprouts-farmers-market':'Sprouts Farmers Market','yum-china':'KFC China|Pizza Hut China','labcorp':'Labcorp','quest-diagnostics':'Quest Diagnostics','progressive':'Progressive','aflac':'Aflac',
'mgm-resorts':'BetMGM|MGM Grand','wynn-resorts':'Wynn Las Vegas','las-vegas-sands':'The Venetian Macao|Marina Bay Sands','warner-music':'Atlantic Records|Warner Records','coinbase':'Coinbase',
}
idx={sl(e['name']):i for i,e in E.items() if e['type']=='company'}
n=0;miss=[]
for co,bs in B.items():
  cid=co if co in E else idx.get(co)
  if not cid:miss.append(co);continue
  c=E[cid];src=c.get('revSrc') if (c.get('revSrc') or '').startswith('x10k-') else None
  if not src:
    m=cm.get(cid)
    if not m:miss.append(co);continue
    src='x10k-'+m['tk'].lower();S.setdefault(src,{'title':f"{c['name']} annual report (SEC filings)",'url':f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={m['cik']}&type=10-K"})
  for b in bs.split('|'):
    if b.lower()==c['name'].lower() or b.lower() in names and E[names[b.lower()]]['type']!='brand':continue
    bid=names.get(b.lower()) if b.lower() in names else 'b-'+sl(b)
    if bid not in E:E[bid]={'id':bid,'name':b,'type':'brand'};D['entities'].append(E[bid]);names[b.lower()]=bid
    if any(l['to']==bid and l['kind']=='brand' for l in D['links']):continue
    D['links'].append({'from':cid,'to':bid,'kind':'brand','src':src});n+=1
json.dump(D,open(DATA,'w'),ensure_ascii=False,separators=(',',':'))
print('brands linked',n,'missing companies',miss)
