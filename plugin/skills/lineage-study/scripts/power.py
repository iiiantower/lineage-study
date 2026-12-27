"""Fixed-frame weighted paths. Unknown mass never drops from the denominator."""
from collections import Counter
from core_metrics import calculate,report
from math import isfinite,fsum
def need(test,msg):
    if not test: raise ValueError("话语分析 · "+msg)
def stats(v,u,k):
    a=sorted(v,reverse=True)
    c=sum(a[:k]);h=sum(x*x for x in a)
    return dict(cr=[c,min(1,c+u)],hhi=[h,min(1,h+2*u*max(a,default=0)+u*u)])
def power(d):
    windows=d.get('extra',{}).get('power',[])
    need(isinstance(windows,list),'power 应为数组')
    names={i['id']:i['name'] for i in d['nodes']}
    claims={i['id']:i for i in d['claims']}
    refs={i['id']:i for i in d['sources']}
    out=[]
    for w in windows:
        need(all(isinstance(w.get(f),str) and w[f].strip() for f in 'title frame period method limitation reverse stop'.split()),'缺少窗口说明、反查或停止依据')
        need(w['title'] not in [r['title'] for r in out],'窗口重名')
        k=w['k'];depth=w['depth'];rows=w['rows']
        need(all(type(i)==int and i>0 for i in (depth,k,w['population'])) and 0<len(rows)<=w['population'],'总体、深度或 k 不合法')
        need(w['sampling'] in ('census','sample') and (w['sampling']!='census' or len(rows)==w['population']),'普查缺行')
        seen=set();paths=[]
        for r in rows:
            key=r['id'];weight=r.get('weight',1)
            need(isinstance(key,str) and key.strip() and key not in seen and type(weight) in (float,int) and isfinite(weight) and weight>0,'重复机会或无效权重')
            seen.add(key)
            need(r['ref'] in refs,'机会缺出处')
            src=refs[r['ref']]
            need(abs(fsum(t['share'] for t in r['paths'])-1)<1e-9,'路径份额之和须为 1')
            for t in r['paths']:
                ids=t['ids'];proof=t['proof'];share=t['share']
                need(type(share) in (float,int) and 0<share<=1 and len(ids)==depth+1 and len(proof)==depth,'路径深度或份额错误')
                labels=[];notes=[src['title']+' · '+src['locator']]
                for j,i in enumerate(ids):
                    if i is None:
                        need(str(t.get('gap') or '').strip() and (not j or proof[j-1] is None),'须记录缺口并留空证据')
                        labels.append(None);notes.append(t['gap']);continue
                    need(i in names and None not in ids[:j] and i not in ids[:j],'未知后跳接、循环或无此节点')
                    labels.append(names[i])
                    if j:
                        e=claims.get(proof[j-1])
                        need(e and e['status']=='verified' and {e['from'],e['to']}=={ids[j-1],i} and e['refs'],'逐跳需要对应已核实证据')
                        notes.append(e['text']+' · '+' / '.join(refs[x]['title']+' '+refs[x]['locator'] for x in e['refs']))
                paths.append(dict(key=key,ids=ids,labels=labels,notes=notes,m=weight*share))
        total=fsum(p['m'] for p in paths)
        levels=[]
        for j in range(depth+1):
            a=Counter()
            for p in paths:a[p['ids'][j]]+=p['m']/total
            u=a.pop(None,0)
            levels.append(dict(unknown=u,count=len(a),**stats(a.values(),u,k)))
        out.append(dict({f:w[f] for f in 'title frame period method limitation reverse stop k population sampling'.split()},core=calculate(w,{i["id"]:i.get("kind") for i in d["nodes"]}),paths=paths,n=len(rows),levels=levels))
    return out
if __name__=='__main__':
    import json,sys
    from pathlib import Path
    result=power(json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig')))
    need(result,'未提供抽样框')
    print(json.dumps([dict(window=r['title'],core=r['core'],levels=r['levels']) for r in result],ensure_ascii=False))
