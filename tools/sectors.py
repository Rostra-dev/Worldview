import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *
import json
p=DATA;D=json.load(open(p));E={e['id']:e for e in D['entities']}
S={
'fin':'amex berkshire blackrock bofa goldman jpm mastercard morganstanley mufg visa wellsfargo o-allstate o-banco-santander o-bank-of-new-york-mellon o-charles-schwab o-citigroup o-kkr o-metlife o-northern-trust o-paypal o-prudential-financial o-s-p-global o-starwood-property-trust o-trinet vanguard statestreet fidelity capital capitalworld capitalgroup capresearch capintl silverlake',
'tech':'alphabet apple dell ibm meta msft salesforce o-adobe o-applovin o-cisco-systems o-hp-inc o-intuit o-kyndryl o-quantinuum o-at-t verizon openai spacex anthropic nvidia intel broadcom qualcomm oracle o-cdw o-ebay',
'media':'comcast disney netflix o-graham-holdings o-marriott-international',
'cons':'abinbev campbells cocacola colgate esteelauder generalmills hershey hormel kdp kimberlyclark kraft loreal molsoncoors mondelez nestle pepsico pg smucker tyson unilever o-brown-forman o-clorox o-diageo o-kenvue o-land-o-lakes o-international-flavors-fragrances o-ecolab nike o-ralph-lauren o-tapestry o-lululemon o-avery-dennison mars ferrero',
'retail':'amazon costco homedepot kroger mcdonalds starbucks target walmart o-chipotle-mexican-grill o-lowe-s o-williams-sonoma o-yum-brands o-w-w-grainger',
'health':'cencora cigna cvs jnj lilly mckesson merck pfizer unh o-abbott-laboratories o-abbvie o-amgen o-bristol-myers-squibb o-elevance-health o-illumina o-iqvia o-medtronic o-danaher',
'ind':'boeing caterpillar lockheed northrop o-rtx o-ge-aerospace o-ge-vernova o-eaton o-emerson-electric o-cummins o-carrier-global o-dow o-corning o-whirlpool o-republic-services o-waste-management o-bayer',
'energy':'chevron exxon shell aramco o-phillips-66 o-valero-energy o-baker-hughes o-duke-energy',
'move':'ford gm tesla delta fedex ups uber o-american-airlines o-united-airlines o-aptiv o-c-h-robinson',
}
n=0
for k,v in S.items():
  for i in v.split():
    if i in E:E[i]['sec']=k;n+=1
json.dump(D,open(p,'w'),ensure_ascii=False,separators=(',',':'))
c=json.load(open('council_sic.json'))['cos'];print(n,'tagged; untagged council cos:',[o for o in c if 'sec' not in E[o]])
