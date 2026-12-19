# Merge the key-players research lanes (tools/curated/players/*.json) into site/data.json.
# Checks every fact has a known source, every link end exists, percentages are sane; reports what it skipped.
import os,sys,json,glob,re;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from common import *
D=json.load(open(DATA));E={e['id']:e for e in D['entities']};S=D['sources']
TYPES={'person','company','financial','family','trust','state','crowd'};SECS={'fin','tech','media','cons','retail','health','ind','energy','move','other'}
byname={}
for e in D['entities']:byname.setdefault(re.sub(r'[^a-z0-9]','',e['name'].lower()),e['id'])
skip=[];n={'ent':0,'upd':0,'link':0,'role':0,'src':0}
files=sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),'players','*.json')))
alias={}
for f in files:
    try:P=json.load(open(f))
    except Exception as x:skip.append(f'{f}: bad JSON {x}');continue
    lane=P.get('lane',os.path.basename(f)[:-5]);srcmap={}
    for k,v in (P.get('sources') or {}).items():
        if not isinstance(v,dict) or not str(v.get('url','')).startswith('http'):skip.append(f'{lane}: source {k} has no URL');continue
        key=f'kp-{lane[:4]}-{k}'[:60];srcmap[k]=key
        S[key]={'title':v.get('title') or v['url'],'url':v['url'],**({'q':'s'} if v.get('official') is False else {})}
        n['src']+=1
    for e in P.get('entities') or []:
        i,nm,t=e.get('id'),e.get('name'),e.get('type')
        if not i or not nm or t not in TYPES:skip.append(f'{lane}: bad entity {e}');continue
        key=re.sub(r'[^a-z0-9]','',nm.lower())
        if i not in E and key in byname and E[byname[key]]['type'] in (t,'company','financial'):alias[i]=byname[key];i=byname[key]
        if i in E:
            x=E[i]
            for fld in ('rev','revSrc','revNote','tk','cik','sec'):
                if e.get(fld) not in (None,'') and fld not in x:x[fld]=e[fld]
            if e.get('note') and (not x.get('note') or x['note'].startswith('Ownership not traced') or x['note'].startswith('No holder')):x['note']=e['note']
            n['upd']+=1
        else:
            x={'id':i,'name':nm,'type':t}
            for fld in ('note','rev','revSrc','revNote','tk','cik'):
                if e.get(fld) not in (None,''):x[fld]=e[fld]
            if t in('company','financial'):x['sec']=e.get('sec') if e.get('sec') in SECS else 'other'
            D['entities'].append(x);E[i]=x;byname[key]=i;n['ent']+=1
        if x.get('revSrc'):
            if x['revSrc'] in srcmap:x['revSrc']=srcmap[x['revSrc']]
            elif x['revSrc'] not in S:x.pop('revSrc');x.pop('rev',None);x.pop('revNote',None)
        if x.get('rev') is not None and not isinstance(x['rev'],(int,float)):x.pop('rev')
    R=lambda i:alias.get(i,i)
    for l in P.get('links') or []:
        f_,t_=R(l.get('from')),R(l.get('to'));src=srcmap.get(l.get('src'))
        if f_ not in E or t_ not in E:skip.append(f'{lane}: link {l.get("from")}->{l.get("to")} unknown end');continue
        if f_==t_:continue
        if not src:skip.append(f'{lane}: link {f_}->{t_} no source');continue
        k=l.get('kind') if l.get('kind') in('shares','votes') else 'shares';p=l.get('pct')
        if p is not None and not(isinstance(p,(int,float)) and 0<p<=100):skip.append(f'{lane}: link {f_}->{t_} bad pct {p}');continue
        if p is not None and p<5 and not l.get('maj') and E[f_]['type']!='person':skip.append(f'{lane}: {f_}->{t_} under 5%');continue
        old=[m for m in D['links'] if m['from']==f_ and m['to']==t_ and m.get('kind')==k]
        if old and not old[0].get('src','').startswith('kp-'):continue  # keep curated/filing data
        D['links'][:]=[m for m in D['links'] if not(m['from']==f_ and m['to']==t_ and m.get('kind')==k)]
        m={'from':f_,'to':t_,'kind':k,'src':src}
        if p is not None:m['pct']=round(p,3)
        if l.get('maj'):m['maj']=True
        for fld in('note','basis'):
            if l.get(fld):m[fld]=str(l[fld])
        D['links'].append(m);n['link']+=1
    for r in P.get('roles') or []:
        p_,o_=R(r.get('person')),R(r.get('org'));src=srcmap.get(r.get('src'))
        if p_ not in E or not r.get('title') or not src:skip.append(f'{lane}: role {r} incomplete');continue
        if any(x['person']==p_ and x.get('orgName','').lower()==str(r.get('orgName','')).lower() and x['title']==r['title'] for x in D['roles']):continue
        D['roles'].append({'person':p_,'org':o_ if o_ in E else None,'orgName':r.get('orgName') or (E[o_]['name'] if o_ in E else ''),'title':r['title'],'current':True,'src':src});n['role']+=1
        if D['roles'][-1]['org'] is None:D['roles'][-1].pop('org')
json.dump(D,open(DATA,'w'),ensure_ascii=False,separators=(',',':'))
print('merged',n,'skipped',len(skip))
open('/tmp/players_skipped.txt','w').write('\n'.join(skip))
