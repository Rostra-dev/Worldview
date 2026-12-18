import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *
import json,re,yaml
A=json.load(open('fec_agg.json'));L=yaml.safe_load(open('leg.yaml'))
ST={'AL':'Alabama','AK':'Alaska','AZ':'Arizona','AR':'Arkansas','CA':'California','CO':'Colorado','CT':'Connecticut','DE':'Delaware','FL':'Florida','GA':'Georgia','HI':'Hawaii','ID':'Idaho','IL':'Illinois','IN':'Indiana','IA':'Iowa','KS':'Kansas','KY':'Kentucky','LA':'Louisiana','ME':'Maine','MD':'Maryland','MA':'Massachusetts','MI':'Michigan','MN':'Minnesota','MS':'Mississippi','MO':'Missouri','MT':'Montana','NE':'Nebraska','NV':'Nevada','NH':'New Hampshire','NJ':'New Jersey','NM':'New Mexico','NY':'New York','NC':'North Carolina','ND':'North Dakota','OH':'Ohio','OK':'Oklahoma','OR':'Oregon','PA':'Pennsylvania','RI':'Rhode Island','SC':'South Carolina','SD':'South Dakota','TN':'Tennessee','TX':'Texas','UT':'Utah','VT':'Vermont','VA':'Virginia','WA':'Washington','WV':'West Virginia','WI':'Wisconsin','WY':'Wyoming','DC':'District of Columbia','PR':'Puerto Rico','GU':'Guam','VI':'Virgin Islands','AS':'American Samoa','MP':'Northern Mariana Islands'}
mem={}
for m in L:
    t=m['terms'][-1]
    for f in m['id'].get('fec',[]) or []:mem[f]={'name':m['name'].get('official_full') or (m['name']['first']+' '+m['name']['last']),'type':t['type'],'state':t['state'],'district':t.get('district'),'party':t['party']}
def tc(w):
    out='-'.join(x[:1].upper()+x[1:].lower() for x in w.split('-'))
    out=re.sub(r"\bMc([a-z])",lambda m:'Mc'+m.group(1).upper(),out);return re.sub(r"\bO'([a-z])",lambda m:"O'"+m.group(1).upper(),out)
SUF={'JR','SR','II','III','IV'}
def fmt(raw):
    nick=re.search(r'"([^"]+)"',raw);raw2=re.sub(r'"[^"]*"','',raw).replace('.',' ')
    last,first=(raw2.split(',',1)+[''])[:2] if ',' in raw2 else (raw2.split()[-1],' '.join(raw2.split()[:-1]))
    ft=[t for t in first.replace(',',' ').split() if t.upper() not in {'MR','MRS','MS','DR','HON'}]
    suf=[t for t in ft+last.split() if t.upper() in SUF];ft=[t for t in ft if t.upper() not in SUF];lt=[t for t in last.split() if t.upper() not in SUF]
    nm=' '.join([tc(nick.group(1) if nick else (ft[0] if ft else ''))]+[tc(x) for x in lt]).strip()
    if suf:s=suf[0].upper();nm+=' '+(s if s in {'II','III','IV'} else s.title()+'.')
    return nm
PM={'DEM':'D','REP':'R','IND':'I','Democrat':'D','Republican':'R','Independent':'I'}
p=DATA;D=json.load(open(p))
D['entities']=[e for e in D['entities'] if e['type']!='politician']
D['sources']['fecb']={'title':'FEC: PAC contributions to federal candidates, {}–{} cycle (Schedule B, line 23)'.format(CYCLE-1,str(CYCLE)[2:])+'','url':'https://www.fec.gov/data/disbursements/?two_year_transaction_period='+str(CYCLE)+'&line_number=F3X-23'}
D['sources']['cleg']={'title':'@unitedstates congress-legislators: current members of Congress','url':'https://github.com/unitedstates/congress-legislators'}
ids=sorted({c for _,c,_,_ in A['agg']})
for c in ids:
    m=mem.get(c);ci=A['cand'].get(c) or {};inf=A['info'].get(c,{})
    if not m and ci.get('incumbent_challenge_full')=='Incumbent':
        last=(ci.get('name') or '').split(',')[0].strip().lower()
        for f,mm in mem.items():
            if mm['state']==ci.get('state') and ((ci.get('office')=='S' and mm['type']=='sen') or (ci.get('office')=='H' and mm['type']=='rep' and str(mm.get('district') or 0)==str(int(ci.get('district') or 0)))) and last.replace(' ','') in mm['name'].lower().replace(' ',''):m=mm;break
    if m:
        name=m['name'];party=PM.get(m['party'],m['party'][:1]);st=m['state'];ro=('Senator from '+ST.get(st,st)) if m['type']=='sen' else ('Representative, '+st+('' if not m['district'] else '-'+str(m['district'])))
        pol={'p':party,'o':'S' if m['type']=='sen' else 'H','st':st,'d':m.get('district'),'now':ro,'m':1}
    else:
        name=fmt(ci.get('name') or inf.get('candidate_name') or c);party=PM.get(ci.get('party'),(ci.get('party') or '?')[:1]);o=ci.get('office') or inf.get('candidate_office');st=ci.get('state') or inf.get('candidate_office_state');d=ci.get('district') or inf.get('candidate_office_district')
        ro=('Senate campaign, '+ST.get(st,st or '')) if o=='S' else ('Presidential campaign' if o=='P' else 'House campaign, '+(st or '')+('' if not d or d=='00' else '-'+str(int(d))))
        pol={'p':party,'o':o,'st':st,'d':d,'now':ro,'m':0}
    D['entities'].append({'id':'c-'+c,'name':name,'type':'politician','pol':pol})
D['money']=[[co,'c-'+c,amt,n] for co,c,amt,n in A['agg'] if amt>0]
json.dump(D,open(p,'w'),ensure_ascii=False,indent=0)
pols=[e for e in D['entities'] if e['type']=='politician'];print(len(pols),sum(e['pol']['m'] for e in pols),len(D['money']))
print([ (e['name'],e['pol']['now'],e['pol']['p']) for e in pols if not e['pol']['m']][:8])
