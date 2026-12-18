# Merge directors/CEOs from SEC Forms 3/4 (cache/boards) into roles, for companies without hand-curated boards.
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *
import json,re,glob,unicodedata,collections
D=json.load(open(DATA));E={e['id']:e for e in D['entities']};S=D['sources']
CUT=sys.argv[1] if len(sys.argv)>1 else '2025-10-01'
def a(s):return unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode()
SUF={'jr','sr','ii','iii','iv','md','phd','dr','mr','ms','mrs'}
NICK=[{'james','jim','jamie'},{'william','bill','will'},{'robert','bob','rob'},{'richard','rick','dick'},{'michael','mike'},{'elizabeth','beth','liz'},{'katherine','kathryn','catherine','kate','kathy'},{'thomas','tom'},{'charles','chuck','charlie'},{'joseph','joe'},{'john','jack'},{'edward','ed','ted'},{'christopher','chris'},{'daniel','dan'},{'david','dave'},{'stephen','steven','steve'},{'anthony','tony'},{'andrew','andy'},{'douglas','doug'},{'gregory','greg'},{'jeffrey','jeff'},{'kenneth','ken'},{'ronald','ron'},{'timothy','tim'},{'samuel','sam'},{'alexander','alex'},{'matthew','matt'},{'nicholas','nick'},{'patricia','pat'},{'margaret','peggy'},{'deborah','debra','deb'},{'susan','sue'},{'judith','judy'},{'frederick','fred'},{'lawrence','larry'},{'raymond','ray'},{'gerald','jerry'},{'donald','don'},{'benjamin','ben'},{'jonathan','jon'},{'peter','pete'},{'philip','phil'},{'theodore','ted'},{'victoria','vicki'},{'rebecca','becky'},{'jennifer','jen','jenny'}]
def words(s):return [w for w in re.sub(r'[^a-z\- ]',' ',a(s).lower()).split() if w not in SUF]
def fok(x,y):return x==y or (len(x)>2 and len(y)>2 and (x.startswith(y) or y.startswith(x))) or any(x in s and y in s for s in NICK)
def cap(w):return w if any(c.islower() for c in w) and not w.islower() else '-'.join(p[:1].upper()+p[1:].lower() for p in w.split('-'))
def display(nm):
    nm=a(nm).replace('&amp;','&').replace(',',' ')
    t=[x for x in nm.split() if x]
    suf=[x for x in t if x.lower().strip('.') in SUF];t=[x for x in t if x.lower().strip('.') not in SUF]
    if len(t)<2:return None
    if re.search(r'\b(llc|l\.?p|inc|corp|ltd|holdings?|partners|fund|trust|group|capital|aap|n\.?v)\b',nm,re.I):return None
    PART={'de','van','von','da','del','della','la','le','di','du','dos','das','st','st.','ter','ten'}
    if t[0].lower() in PART and len(t)>2:t=[t[0]+' '+t[1]]+t[2:]
    if t[0].upper()=='O' and len(t)>2:t=['O’'+cap(t[1])]+t[2:]
    last=' '.join(cap(x) if x.lower() not in PART else x.lower().capitalize() for x in t[0].split());rest=t[1:]
    first=cap(rest[0].strip('.'))
    if len(first)==1 and len(rest)>1:first=first+'. '+cap(rest[1].strip('.'))
    mac=lambda w:' '.join(re.sub(r'^(Mc|Mac)([a-z])',lambda m:m.group(1)+m.group(2).upper(),x) if len(x)>4 else x for x in w.split())
    s=f'{first} {mac(last)}'
    if suf and suf[0].lower().strip('.') in('jr','sr','ii','iii','iv'):s+=(', ' if False else ' ')+{'jr':'Jr.','sr':'Sr.'}.get(suf[0].lower().strip('.'),suf[0].upper())
    return s
def title(p):
    t=a(p['title']).replace('&amp;','&').strip()
    t=re.sub(r'\s+',' ',t)
    if t and re.search(r'chief executive|\bceo\b',t,re.I):
        t=re.sub(r'chief executive officer','CEO',t,flags=re.I);t=t.replace('Pres.','President')
        t=' '.join(w if w.isupper() and len(w)<=4 else w.capitalize() if w.islower() or w.isupper() else w for w in t.split())
        return t.replace('Ceo','CEO').replace(' And ',' and ')
    if t and re.search(r'chair',t,re.I) and not p['dir']:return 'Chair'
    return 'Director'
cm=json.load(open(os.path.join(TOOLS,'cikmap.json')));bycik={v['cik']:k for k,v in cm.items()}
curated={r['org'] for r in D['roles'] if r.get('org') and not str(r.get('src','')).startswith('f4-')}
D['roles']=[r for r in D['roles'] if not str(r.get('src','')).startswith('f4-')]
roles_at=collections.defaultdict(set)
for r in D['roles']:
    if r.get('org'):roles_at[r['org']].add(r['person'])
persons=[e for e in D['entities'] if e['type']=='person' and not e.get('cik') or e['type']=='person' and e['id'] in {r['person'] for r in D['roles']}]
hasrole={r['person'] for r in D['roles']};owners_={l['from'] for l in D['links']}
byfl=collections.defaultdict(list)
for e in persons:
    w=words(e['name'])
    if len(w)>=2:byfl[w[-1]].append(e['id'])
ppl={}  # owner cik -> list of (co, rec)
for f in glob.glob(os.path.join(CACHE,'boards','*.json')):
    d=json.load(open(f));co=d['co']
    if co not in E or co in curated:continue
    for oc,p in d['people'].items():
        if p['filed']<CUT:continue
        ppl.setdefault(oc,[]).append((co,p))
ids={e['id'] for e in D['entities']};made=0;matched=0;nroles=0;owncik={}
for e in persons:
    if e.get('cik'):owncik[str(e['cik'])]=e['id']
def sl(n):return re.sub(r'[^a-z0-9]+','-',a(n).lower()).strip('-')
for oc,xs in ppl.items():
    nm=display(xs[0][1]['name'])
    if not nm:continue
    w=words(nm);pid=owncik.get(oc)
    if not pid:
        # existing person with a role at one of these companies
        c=[x for co,_ in xs for x in roles_at.get(co,()) if words(E[x]['name']) and words(E[x]['name'])[-1]==w[-1] and fok(words(E[x]['name'])[0],w[0])]
        if not c:
            # holders already matched to these companies by insmerge
            c=[pp for pp,hs in D.get('hold',{}).items() if any(h[0] in [co for co,_ in xs] for h in hs) and words(E[pp]['name'])[-1:]==w[-1:] and fok(words(E[pp]['name'])[0],w[0])]
        if not c:
            # exact first+last match anywhere, unique
            c=[x for x in byfl.get(w[-1],[]) if words(E[x]['name'])[0]==w[0]]
            if len(c)>1:c=[]
            if not c:
                given=[g for g in w[:-1] if len(g)>1]
                c=[x for x in byfl.get(w[-1],[]) if any(fok(words(E[x]['name'])[0],g) for g in given) and (x in hasrole or x in owners_)]
                if len(c)>1:c=[]
        c=list(dict.fromkeys(c))
        if len(c)==1:pid=c[0];matched+=1
        else:
            pid='p-'+sl(nm)
            k=2
            while pid in ids and E[pid].get('cik') and str(E[pid]['cik'])!=oc:pid=f"p-{sl(nm)}-{k}";k+=1
            if pid not in ids:E[pid]={'id':pid,'name':nm,'type':'person'};D['entities'].append(E[pid]);ids.add(pid);made+=1
        E[pid].setdefault('cik',int(oc));owncik[oc]=pid
    for co,p in xs:
        k='f4-'+co[:40];cik=cm.get(co,{}).get('cik')
        S[k]={'title':f"{E[co]['name']}: insider filings (SEC Forms 3 and 4)",'url':f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik}&type=4&dateb=&owner=include&count=40"}
        D['roles'].append({'person':pid,'org':co,'orgName':E[co]['name'],'title':title(p),'current':True,'src':k,'asof':p['filed']});nroles+=1
json.dump(D,open(DATA,'w'),ensure_ascii=False,separators=(',',':'))
multi=collections.Counter(r['person'] for r in D['roles'] if r.get('current') and r.get('org') in E and E[r['org']]['type']=='company')
print('people',len(ppl),'matched existing',matched,'new',made,'roles',nroles,'people on 2+ boards',sum(1 for v in multi.values() if v>=2))
