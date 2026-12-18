import re
KEEP={'CHS','NRG','HCA','TD','PBF','AIG','ADP','PG&E','3M','LPL','BJ\'s','AMD','HP','HF','EOG','GE','PPG','CSX','CDW','CVS','UGI','AES','DTE','CMS','KBR','NOV','RPM','WEC','PPL','LKQ','IBM','ONEOK','AECOM','JLL','XPO','ODP','UFP','MDU','BWX','SAIC','KKR','CBRE','DXC','TJX','SLB','AGCO','NVR','EMCOR','CACI','RXO','GXO','ABM','UPS','AT&T','HNI','DR','RH','CF','KLA','IQVIA','PVH','HII','WESCO','MSC','PACCAR','PNC','USAA','ARKO','MGM','NCR','TTM','TPG','LCI','AGNC','QXO','FMC','EQT','APA','FTAI','ASGN','CNO','TEGNA','AMN','ALLETE','IDACORP','AMETEK','DCP','CNX','RGA','CBIZ','SM','KB','LGI','DHI','ADM','JBS','BRP','CNA','ICF','MSCI','NMI','SEI','TFS'}
OV={'HORTON D R INC /DE/':'D.R. Horton','SCHWAB CHARLES CORP':'Charles Schwab','O REILLY AUTOMOTIVE INC':"O'Reilly Automotive",'US BANCORP \\DE\\':'U.S. Bancorp','SLB LIMITED/NV':'SLB','Skydance Corp':'Paramount Skydance','MARSH & MCLENNAN COMPANIES, INC.':'Marsh McLennan','LOWES COMPANIES INC':"Lowe's",'TJX COMPANIES INC /DE/':'TJX','TRAVELERS COMPANIES, INC.':'Travelers','GENERAL ELECTRIC CO':'GE Aerospace','Archer-Daniels-Midland Co':'Archer Daniels Midland','PROGRESSIVE CORP/OH/':'Progressive','PLAINS ALL AMERICAN PIPELINE LP':'Plains All American','DEERE & CO':'Deere','BECTON DICKINSON & CO':'Becton Dickinson','CASEYS GENERAL STORES INC':"Casey's",'DICK\'S SPORTING GOODS, INC.':"Dick's Sporting Goods",'T-Mobile US, Inc.':'T-Mobile','MOLINA HEALTHCARE, INC.':'Molina Healthcare','PILGRIMS PRIDE CORP':"Pilgrim's Pride",'Murphy USA Inc.':'Murphy USA','ENTERPRISE PRODUCTS PARTNERS L.P.':'Enterprise Products','CHARTER COMMUNICATIONS, INC. /MO/':'Charter Communications','CONOCOPHILLIPS':'ConocoPhillips','FREEPORT-MCMORAN INC':'Freeport-McMoRan','JONES LANG LASALLE INC':'JLL','Carnival Corp Ltd.':'Carnival','KOHLS Corp':"Kohl's",'MACYS, INC.':"Macy's",'Block, Inc.':'Block','LENNAR CORP /NEW/':'Lennar','ONEOK INC /NEW/':'ONEOK','AMPHENOL CORP /DE/':'Amphenol','NEWMONT Corp /DE/':'Newmont','Leidos Holdings, Inc.':'Leidos','Vistra Corp.':'Vistra','Aramark':'Aramark','Corteva, Inc.':'Corteva','Medline Inc.':'Medline','GE HealthCare Technologies Inc.':'GE HealthCare','Ingram Micro Holding Corp':'Ingram Micro','US Foods Holding Corp.':'US Foods','Albertsons Companies, Inc.':'Albertsons','Booking Holdings Inc.':'Booking Holdings','Apollo Global Management, Inc.':'Apollo Global Management','Galaxy Digital Inc.':'Galaxy Digital','Coupang, Inc.':'Coupang','HF Sinclair Corp':'HF Sinclair','Live Nation Entertainment, Inc.':'Live Nation','PG&E Corp':'PG&E','HARTFORD INSURANCE GROUP, INC.':'The Hartford','LOEWS CORP':'Loews','Corebridge Financial, Inc.':'Corebridge Financial','ManpowerGroup Inc.':'ManpowerGroup','MGM Resorts International':'MGM Resorts','Super Micro Computer, Inc.':'Supermicro','Hewlett Packard Enterprise Co':'Hewlett Packard Enterprise','Ferguson Enterprises Inc. /DE/':'Ferguson','STONEX GROUP INC.':'StoneX','StoneX Group Inc.':'StoneX','WORLD KINECT CORP':'World Kinect','APPLIED MATERIALS INC /DE':'Applied Materials','L3HARRIS TECHNOLOGIES, INC. /DE/':'L3Harris','Cheniere Energy, Inc.':'Cheniere Energy','Constellation Energy Corp':'Constellation Energy','Philip Morris International Inc.':'Philip Morris International','Targa Resources Corp.':'Targa Resources','EXPAND ENERGY Corp':'Expand Energy','Venture Global, Inc.':'Venture Global','QXO, Inc.':'QXO'}
SUF=r'(,?\s+(INC\.?|INCORPORATED|CORP\.?|CORPORATION|CO\.?|COMPANY|COMPANIES|LTD\.?|LIMITED|PLC|N\.V\.|L\.?P\.?|LLC|HOLDINGS?|HOLDING CORP|GROUP|& CO\.?|SA|AG))+\s*$'
def nice(n):
    if n in OV:return OV[n]
    s=re.sub(r'\s*[/\\][A-Z]{2,5}[/\\]?\s*$','',n.strip())
    s=re.sub(r'\s*[/\\][A-Z]{2,5}[/\\]?\s*$','',s)
    s=re.sub(SUF,'',s,flags=re.I).strip(' ,.')
    s=re.sub(SUF,'',s,flags=re.I).strip(' ,.')
    if s.upper()==s:
        w=[]
        for t in s.split():
            if t in KEEP or (len(t)<=3 and not re.search('[AEIOU]',t) and t.isalpha()):w.append(t)
            elif '-' in t:w.append('-'.join(x.capitalize() for x in t.split('-')))
            else:w.append(t.capitalize() if not t.startswith('MC') else 'Mc'+t[2:].capitalize())
        s=' '.join(w)
    return s.replace(' And ',' and ').replace(' Of ',' of ').replace(' The ',' the ')
def sector(sic):
    s=int(sic or 0)
    if 6000<=s<6800:return 'health' if s in(6324,) else 'fin'
    if s in(2833,2834,2835,2836,5122,5047) or 3840<=s<3852 or 8000<=s<8100 or s==3826 or s==3829:return 'health'
    if 1300<=s<1400 or s in(2911,2990,5171,5172,4610,4612,4613,4922,4923,4924,4932) or 4900<=s<5000:return 'energy'
    if 4800<=s<4830 or 3570<=s<3580 or 3660<=s<3700 or 7370<=s<7380 or s in(3559,3825,3827,7389,3812,3829) and s!=3812:return 'tech'
    if 4830<=s<4900 or 2700<=s<2790 or 7800<=s<7850 or 7900<=s<8000 or s in(7311,7011,4400,4700,7990):return 'media'
    if 2000<=s<2200 or 2300<=s<2400 or s in(2840,2842,2844,3140,3021,3942,3944,2670,2676) or 5140<=s<5160 or s==5180 or s==100 or s==3630 or s==3634:return 'cons'
    if 5200<=s<6000:return 'retail'
    if 3710<=s<3720 or 4000<=s<4800 or s in(3011,3751,3760,3790):return 'move'
    return 'ind'
