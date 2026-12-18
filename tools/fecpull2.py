import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *
import json,urllib.request,urllib.parse,time
K=FECKEY()
M={'boeing':('C00142711','The Boeing Company PAC'),'lockheed':('C00303024','Lockheed Martin Employees’ PAC'),'gm':('C00076810','GM PAC'),'ford':('C00046474','Ford Motor Company Civic Action Fund'),'pfizer':('C00016683','Pfizer Inc. PAC'),'merck':('C00097485','Merck PAC'),'jnj':('C00010983','Johnson & Johnson PAC'),'bofa':('C00364778','Bank of America Federal PAC'),'wellsfargo':('C00034595','Wells Fargo Employee PAC'),'goldman':('C00350744','Goldman Sachs PAC'),'morganstanley':('C00337626','Morgan Stanley PAC'),'verizon':('C00186288','Verizon PAC'),'ups':('C00064766','UPSPAC'),'fedex':('C00068692','FedEx PAC'),'homedepot':('C00284885','The Home Depot PAC'),'target':('C00098061','Target Citizens Political Forum'),'mcdonalds':('C00063164','McDonald’s Corporation PAC'),'visa':('C00365122','Visa PAC'),'mastercard':('C00410274','Mastercard Employee PAC'),'chevron':('C00035006','Chevron Employees PAC'),'northrop':('C00088591','Northrop Grumman Employees PAC'),'lilly':('C00082792','Eli Lilly and Company PAC'),'comcast':('C00248716','Comcast & NBCUniversal PAC'),'hershey':('C00200139','The Hershey Company PAC'),'caterpillar':('C00148031','CATPAC'),'amex':('C00040535','American Express PAC'),'disney':('C00197749','Disney PAC'),'salesforce':('C00511600','Salesforce Voluntary Political Participation Network'),'cvs':('C00384818','CVS Health PAC'),'meta':('C00502906','Meta Platforms PAC'),'nike':('C00142786','Nike Federal PAC'),'tyson':('C00169821','Tyson Foods PAC'),'generalmills':('C00062646','General Mills PAC'),'kraft':('C00077701','Kraft Heinz PAC'),'oracle':('C00323048','Oracle PAC'),'dell':('C00369751','Dell Technologies PAC'),'abinbev':('C00034488','Anheuser-Busch PAC'),'molsoncoors':('C00457697','Molson Coors PAC'),'hormel':('C00282863','Hormel PAC'),'smucker':('C00669655','Smucker PAC'),'kdp':('C00484451','Keurig Dr Pepper PAC'),'koch':('C00236489','KochPAC')}
D=json.load(open(DATA));ids={e['id'] for e in D['entities']}
B=json.load(open('fec_b.json'))
for co,(cid,nm) in M.items():
    if co not in ids:print('skip',co);continue
    if co in B:continue
    rows=[];q={'committee_id':cid,'two_year_transaction_period':CYCLE,'line_number':'F3X-23','per_page':100,'api_key':K,'sort':'-disbursement_date'}
    for page in range(40):
        u='https://api.open.fec.gov/v1/schedules/schedule_b/?'+urllib.parse.urlencode(q)
        for t in range(4):
            try:d=json.load(urllib.request.urlopen(u,timeout=60));break
            except Exception as ex:print('retry',ex);time.sleep(8)
        rs=d.get('results',[])
        rows+=[{k:r.get(k) for k in ['candidate_id','candidate_name','candidate_office','candidate_office_state','candidate_office_district','recipient_name','recipient_committee_id','disbursement_amount','disbursement_date','memoed_subtotal']} for r in rs]
        li=d['pagination'].get('last_indexes')
        if not rs or not li:break
        q['last_index']=li['last_index'];q['last_disbursement_date']=li['last_disbursement_date'];time.sleep(.25)
    B[co]={'cmte':cid,'name':nm,'rows':rows};print(co,len(rows));json.dump(B,open('fec_b.json','w'))
json.dump(M,open('fec_map.json','w'))
