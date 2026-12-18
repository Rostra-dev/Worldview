import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *
import json,collections,re
SM={'CO','COM','FOR','THE','OF','AND','INC','TO','IN','ON','AT','BY','A','AN','OUR','NEW','ONE','WIN','NOT','ALL','WAR','LEE','KIM','DAN','BEN','TOM','JIM','ROB','JOE','RON','BOB','AMY','ANN','ROY','JAY','KAY','SUE','MAX','REX','DON','KEN','TIM','SAM','LEO'}
def tc(n):
  def w(x):
    if x in SM:return x.capitalize() if x not in {'COM','FOR','THE','OF','AND','TO','IN','ON','AT','BY','A','AN'} else x.lower()
    if len(x)<=3 and x.isalpha():return x
    return x.capitalize()
  if (n or '').upper()=='WINRED':return 'WinRed'
  if (n or '').upper()=='ACTBLUE':return 'ActBlue'
  out=re.sub(r"[A-Za-z]+",lambda m:w(m.group(0).upper()),n or '')
  return out[:1].upper()+out[1:]
f=DATA;d=json.load(open(f))
R=json.load(open('fec_people.json'));E={e['id'] for e in d['entities']}
G={}
for pid,v in R.items():
  if pid not in E or 'rows' not in v:continue
  rows=[r for r in v['rows'] if (r['amt'] or 0)>0]
  agg={}
  for r in rows:
    k=r['cid'];a=agg.setdefault(k,{'c':tc(r['cmte']),'id':k,'p':r['party'] or '','cand':r['cands'] or [],'t':0,'n':0,'last':'','ty':r['type'] or ''})
    a['t']+=r['amt'];a['n']+=1;a['last']=max(a['last'],(r['date'] or '')[:10])
  xs=sorted(agg.values(),key=lambda a:-a['t'])
  G[pid]={'k':v['orgs'],'t':round(sum(a['t'] for a in xs)),'n':sum(a['n'] for a in xs),
    'x':[[a['c'],a['id'],a['p'],a['cand'],round(a['t']),a['n'],a['last'],a['ty']] for a in xs[:40]],'more':max(0,len(xs)-40),
    'occ':collections.Counter((r['occ'] or '').title() for r in rows).most_common(1)[0][0] if rows else ''}
d['give']=G;d['giveSince']=CYCLE-3;d['giveAsOf']=__import__('datetime').date.today().isoformat()
json.dump(d,open(f,'w'),ensure_ascii=False,separators=(',',':'))
print(len(G),'people searched,',sum(1 for g in G.values() if g['t']),'with giving')
