# Save a dated, compressed copy of site/data.json in history/ (kept in the repo, not published on the site).
# History can't be rebuilt later, so every refresh keeps one. Usage: python3 tools/snapshot.py
import os,sys,gzip,shutil,datetime;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));out=os.path.join(root,'history')
os.makedirs(out,exist_ok=True)
p=os.path.join(out,datetime.date.today().isoformat()+'.json.gz')
with open(DATA,'rb') as a,gzip.open(p,'wb',compresslevel=9) as b:shutil.copyfileobj(a,b)
print('snapshot',os.path.relpath(p,root),round(os.path.getsize(p)/1e6,2),'MB')
