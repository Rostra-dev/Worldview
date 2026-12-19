# Merge researched brands (tools/curated/brands/*.json) and 2026 ownership changes found during that research.
import os,sys,json,re,glob,unicodedata,collections;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from common import *
D=json.load(open(DATA));E={e['id']:e for e in D['entities']};S=D['sources']
def sl(n):n=unicodedata.normalize('NFKD',n).encode('ascii','ignore').decode().lower().replace('&',' and ').replace("'",'').replace('’','');return re.sub(r'[^a-z0-9]+','-',n).strip('-')
def link(f,t,pct,src,note=None,kind='shares',**kw):
    D['links'][:]=[l for l in D['links'] if not(l['from']==f and l['to']==t)]
    l={'from':f,'to':t,'kind':kind,'src':src}
    if pct is not None:l['pct']=pct
    if note:l['note']=note
    l.update(kw);D['links'].append(l)
def ent(i,name,type,**kw):
    if i not in E:E[i]={'id':i,'name':name,'type':type};D['entities'].append(E[i])
    E[i].update(kw);return E[i]
SKIP={'SkyMiles','MileagePlus','AAdvantage','Membership Rewards','Erica','ExtraCare','Delta Sky Club','United Club','United Polaris','Delta Vacations','CreditWise','AT&T Fiber','Chase UK','Whirlpool','Gillette Venus','Endeavor Air'}
srcix={}
def src(co,url,title):
    if url in srcix:return srcix[url]
    k=f'br-{co[:24]}-{len(srcix)}';S[k]={'title':title or url,'url':url};srcix[url]=k;return k
byname=collections.defaultdict(list)
for e in D['entities']:
    if e['type']=='brand':byname[e['name'].lower()].append(e['id'])
owner={l['to']:l['from'] for l in D['links'] if l['kind']=='brand'}
added=0;skipped=[];removed=0
REMOVED=set()
files=sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),'brands','*.json')))+sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),'brands2','*.json')))
for f in files:
    if f.endswith('_targets.json'):continue
    d=json.load(open(f))
    for co,v in d.items():
        for r in v.get('remove',[]):
            REMOVED.add((co,r['brand'].strip().replace("'",'’').lower()))
            for bid in byname.get(r['brand'].lower(),[]):
                if owner.get(bid)==co:D['links'][:]=[l for l in D['links'] if not(l['from']==co and l['to']==bid and l['kind']=='brand')];owner.pop(bid,None);removed+=1
for f in files:
    if f.endswith('_targets.json'):continue
    d=json.load(open(f))
    for co,v in d.items():
        if co not in E:print('no company',co);continue
        for b in v.get('add',[]):
            nm=b['brand'].strip().replace("'",'’')
            if (co,nm.lower()) in REMOVED:continue
            if nm in SKIP or nm.lower().replace('’',"'")==E[co]['name'].lower().replace('’',"'") or not b.get('src','').startswith('http'):continue
            ids=byname.get(nm.lower(),[])
            bid=next((i for i in ids if owner.get(i) in(None,co)),None)
            if ids and not bid:skipped.append((nm,co,owner.get(ids[0])));continue
            if not bid:
                bid='b-'+sl(nm)
                k=2
                while bid in E and E[bid]['type']!='brand':bid=f"b-{sl(nm)}-{k}";k+=1
                ent(bid,nm,'brand');byname[nm.lower()].append(bid)
            if owner.get(bid)==co:continue
            D['links'].append({'from':co,'to':bid,'kind':'brand','src':src(co,b['src'],b.get('title'))});owner[bid]=co;added+=1
# 2026 ownership changes found during the research
S['kmbkvue']={'title':'Kimberly-Clark 8-K: completion of the Kenvue acquisition (Nov 2026)','url':'https://www.sec.gov/Archives/edgar/data/0000055785/000110465926120990/tm2628636d1_ex99-1.htm'}
link('kimberlyclark','o-kenvue',100,'kmbkvue','Acquired on Nov 2, 2026')
E['o-kenvue']['note']='Maker of Tylenol, Neutrogena, Listerine and Band-Aid, spun off from Johnson & Johnson in 2023 and bought by Kimberly-Clark in November 2026.'
E['o-kenvue']['sec']='cons'
S['skyvar']={'title':'Variety: Paramount–Warner Bros. merger officially closes (Oct 2026)','url':'https://au.variety.com/2026/film/global/paramount-warner-bros-merger-officially-closes-skydance-david-ellison-41035/'}
S['skyax']={'title':'Axios: Paramount closes Warner Bros. Discovery deal to create Skydance','url':'https://www.axios.com/2026/10/06/paramount-warner-bros-discovery-deal-skydance'}
E['paramount-skydance'].update(name='Skydance',note='Formed in October 2026 when Paramount Skydance took over Warner Bros. Discovery. It owns Paramount Pictures, Warner Bros. Pictures, CBS, CNN, Paramount+ and HBO Max.')
ent('f-ellison','Ellison family','family',note='David Ellison, Skydance’s chairman and CEO, and his father Larry Ellison, Oracle’s co-founder.')
ent('f-redbird','RedBird Capital Partners','financial',note='Investment firm founded by Gerry Cardinale.')
link('f-ellison','paramount-skydance',None,'skyvar','Largest equity stake. With RedBird, holds all Class A shares, which carry 100% of the votes',kind='votes',maj=True)
link('f-redbird','paramount-skydance',None,'skyvar','Holds Class A voting shares alongside the Ellisons',kind='votes')
S['sycwba']={'title':'Business Wire: Sycamore Partners completes acquisition of Walgreens Boots Alliance (Aug 2025)','url':'https://www.businesswire.com/news/home/20250827891313/en'}
S['sycwba2']={'title':'Healthcare Finance News: Sycamore completes Walgreens acquisition','url':'https://www.healthcarefinancenews.com/news/sycamore-partners-completes-acquisition-walgreens'}
ent('f-sycamore','Sycamore Partners','financial',note='New York private-equity firm founded by Stefan Kaluzny.')
link('f-sycamore','wba',100,'sycwba','Taken private in August 2025, with the family of Stefano Pessina reinvesting alongside. Walgreens, Boots and three other units now operate as separate companies')
E['wba']['note']='The pharmacy group behind Walgreens and Boots, taken private by Sycamore Partners in August 2025.'
S['coxchtr']={'title':'Broadband Breakfast: Charter closes Cox acquisition (Aug 2026)','url':'https://broadbandbreakfast.com/charter-closes-cox-acquisition/'}
link('cox-enterprises','charter-communications',26,'coxchtr','Received in the August 2026 merger of Cox Communications into Charter, making Cox Enterprises the largest shareholder')
E['charter-communications']['note']='Merged with Cox Communications in August 2026 and plans to take the Cox Communications name within a year, under the Spectrum brand.'
json.dump(D,open(DATA,'w'),ensure_ascii=False,separators=(',',':'))
print('added',added,'removed',removed,'skipped (owned elsewhere)',len(skipped));print(skipped[:40])
# Same-name brands that are different products, and brands split by territory
D=json.load(open(DATA));E={e['id']:e for e in D['entities']};S=D['sources']
def bsrc(co,name):
    for f in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),'brands','*.json')):
        d=json.load(open(f))
        if co in d and isinstance(d[co],dict):
            for b in d[co].get('add',[]):
                if b['brand'].replace("'",'’')==name:
                    k='br-x-'+sl(co+name);S[k]={'title':b.get('title') or b['src'],'url':b['src']};return k
for co,name,disp in [('mars','Dove','Dove chocolate'),('mars','Galaxy','Galaxy chocolate'),('mars','Bounty','Bounty bar'),('kroger','Smith’s','Smith’s Food and Drug'),('kroger','Baker’s','Baker’s supermarkets'),('disney','ABC','ABC (TV network)')]:
    k=bsrc(co,name)
    if not k:print('no src',co,name);continue
    bid='b-'+sl(disp)
    if bid not in E:E[bid]={'id':bid,'name':disp,'type':'brand'};D['entities'].append(E[bid])
    if not any(l['from']==co and l['to']==bid for l in D['links']):D['links'].append({'from':co,'to':bid,'kind':'brand','src':k})
for co,name,note in [('altria','Marlboro','In the US; Philip Morris International owns it everywhere else'),('kdp','Schweppes','In the US; Coca-Cola owns it in most other countries')]:
    k=bsrc(co,name);bid=next((e['id'] for e in D['entities'] if e['type']=='brand' and e['name']==name),None)
    if k and bid and not any(l['from']==co and l['to']==bid for l in D['links']):D['links'].append({'from':co,'to':bid,'kind':'brand','src':k,'note':note})
json.dump(D,open(DATA,'w'),ensure_ascii=False,separators=(',',':'))
print('extras done')
# Drop brand entries that only repeat their owner's own name (e.g. "Kohl’s" under "Kohl's").
D=json.load(open(DATA));E={e['id']:e for e in D['entities']}
nn=lambda x:re.sub(r'[^a-z0-9+]','',x.lower())
drop={l['to'] for l in D['links'] if l['kind']=='brand' and E[l['to']]['type']=='brand' and nn(E[l['from']]['name'])==nn(E[l['to']]['name']) and sum(1 for m in D['links'] if m['to']==l['to'] or m['from']==l['to'])==1}
D['entities']=[e for e in D['entities'] if e['id'] not in drop];D['links']=[l for l in D['links'] if l['to'] not in drop and l['from'] not in drop]
json.dump(D,open(DATA,'w'),ensure_ascii=False,separators=(',',':'));print('dropped duplicate-name brands',len(drop))
