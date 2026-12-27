"""Record an independent comparison against the current main conclusions."""
import sys,json
from pathlib import Path
from project import read,write,digest,log,require,fields

def fingerprint(d,branches,plan=None):
    focus=set(d.get('main',[]))
    return digest([plan,sorted(focus),{c['id']:[c.get(k) for k in ('from','to','verb','text','status','year','refs','counter','transfer')] for c in d['claims'] if c['id'] in focus},
                   [{k:b.get(k) for k in ('id','core','main','group','excluded')} for b in branches]])
if __name__=='__main__':
    p=Path('research/reverse.json')
    d=read('research/lineage.json')
    b=read('research/coverage.json')
    result=read(sys.argv[1])
    require(b and d and result and fields(result,'entry origin found comparison') and type(result.get('changed')) is bool and result.get('branches') and result.get('refs'),'缺反查记录，先读 workflow.md')
    result['version']=fingerprint(d,b,read("research/scope.json",{}))
    rounds=read(p)
    rounds.append(result)
    write(p,rounds)
    log(['reverse',result['entry'],result['version']])
