"""Merge a small batch of v1 records without loading the whole project into chat."""
import sys, argparse
from project import read,write,log,require,check,digest
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('file')
p.add_argument('--replace',action='store_true')
a=p.parse_args()
f=Path('research/lineage.json')
before=read(f)
add=read(a.file)
require(before and add,'从项目根目录调用，提供批次 JSON')
old=digest(before)
for name in ['nodes','claims','sources']:
    pool={row['id']:row for row in before[name]}
    for row in add.get(name,[]):
        k=row['id']
        require(a.replace or k not in pool or row==pool[k],k+' 存在差异。先核对旧记录，确认后加 --replace')
        pool[k]=row
    before[name]=list(pool.values())
before['main']=list(dict.fromkeys(before.get('main',[])+add.get('main',[])))
before.setdefault('key',{}).update(add.get('key',{}))
check(before)
require(digest(read(f))==old,'文件已变化，请重新合并')
write('snapshots/'+old+'.json',read(f))
write(f,before)
log(['batch',old,digest(before)])
print('OK',len(before['nodes']),len(before['claims']))
