"""Observed frame statistics. Draw distinct units, never pair a record with itself."""
from collections import Counter
from math import fsum
from datetime import date


def require(ok, msg):
    if not ok: raise ValueError("话语分析 · "+msg)

def pairs(rows):
    # Sum ordered cross-unit dot products, excluding self and unknown matches.
    if len(rows)<2: return None
    a=Counter()
    for r in rows:a.update(r)
    den=len(rows)*(len(rows)-1)
    lo=(fsum(x*x for x in a.values())-fsum(x*x for r in rows for x in r.values()))/den
    known=[fsum(r.values()) for r in rows]
    missing=1-(fsum(known)**2-fsum(x*x for x in known))/den
    return [round(max(0,lo),12),round(min(1,lo+max(0,missing)),12)]

def calculate(w,kinds):
    spec=w.get('cohort')
    if spec is None:return None
    require(all(isinstance(spec.get(k),str) and spec[k].strip() for k in ('role','unit','origin','splitRule')),'缺角色、机会单位、来源定义或联名规则')
    start,cut,end=[spec[k] for k in ('start','cut','end')]
    require(all(type(i)==int for i in (start,cut,end)) and start<cut<=end<date.today().year,'分期须为已结束年份，cut 是后期首年')
    events=[];periods=[set(),set()];people={};unknown=[0,0]
    for r in w['rows']:
        require(type(r.get('year'))==int and start<=r['year']<=end,'每项机会须有窗口内年份')
        side=int(r['year']>=cut)
        persons=Counter();sources={}
        for path in r['paths']:
            person,source=path['ids'][:2]
            if person is None:
                unknown[side]+=1
                continue
            require(kinds[person]=='person','核心指标只统计自然人')
            persons[person]+=path['share']
            if source is not None:sources.setdefault(person,Counter())[source]+=path['share']
        for i,mass in persons.items():
            dist={k:round(x/mass,12) for k,x in sources.get(i,{}).items()}
            require(i not in people or people[i]==dist,'同一人的首代来源在不同机会中冲突，请统一口径或分窗')
            people[i]=dist
        periods[side].update(persons)
        events.append(persons)
    before,after=periods
    complete=w['sampling']=='census' and not any(unknown)
    new=len(after-before)
    equal=all(r.get('weight',1)==1 for r in w['rows'])
    result=dict(**{k:spec[k] for k in ('start','cut','end','role','unit','origin','splitRule')},
        persons=len(people),events=len(events),before=len(before),after=len(after),
        new=new if complete and before and after else None,
        same=pairs(events) if equal and people else None,
        fresh=[new/len(after)]*2 if complete and before and after else None,
        shared=pairs(list(people.values())) if not any(unknown) and any(people.values()) else None,
        coverage=fsum(sum(r.values()) for r in people.values())/len(people) if people else 0,
        equal=equal,complete=complete,standard=cut-start==end-cut+1==5)
    return result

def report(source,windows):
    a=source.get('extra',{}).get('powerArticle')
    if not a or 'points' not in a:return None
    def words(obj,fields):
        require(all(isinstance(obj.get(k),str) and obj[k].strip() for k in fields.split()),'缺文字 '+fields)
    words(a,'question answer brief conclusion window')
    require(len(a['brief'])<=300,'先将总论证压缩至 300 字以内')
    ws={w['title']:w for w in windows}
    require(a['window'] in ws and ws[a['window']].get('core'),'指定有固定指标的主窗口')
    items=a['points']
    require(1<=len(items)<=3 and len({v['claim'] for v in items})==len(items),'只保留 1–3 个不同论点')
    if len(items)==1:words(a,'singleReason')
    sources={i['id']:i for i in source['sources']}
    visible=[]
    for n,v in enumerate(items):
        words(v,'claim window metric evidence meaning example limit counter')
        if n+1<len(items):words(v,'bridge')
        w=ws.get(v['window'])
        require(w and w.get('core') and v['metric'] in ('same','fresh','shared') and w['core'][v['metric']] is not None,'缺少可计算的主证据')
        require(isinstance(v['refs'],list) and v['refs'] and set(v['refs'])<=sources.keys(),'核对论点来源')
        visible.append(dict({k:v.get(k,'') for k in 'claim window metric evidence meaning example limit bridge'.split()},
            refs=[sources[k]['title']+' · '+sources[k]['locator'] for k in v['refs']]))
    layers=source.get('extra',{}).get('pyramid',{}).get('layers',[])
    def cites(ids):
        require(isinstance(ids,list) and set(ids)<=sources.keys(),'核对故事来源')
        return [sources[i]['title']+' · '+sources[i]['locator'] for i in ids]
    eras=[dict(label=g['label'],theme=g['theme'],highlight=g['highlight'],refs=cites(g.get('refs',[]))) for g in layers if g.get('theme') and g.get('highlight')]
    return dict(generations=eras,introRefs=cites(a.get('introRefs',[])),metricNotes=a.get('metricNotes',{}),intro=a.get('intro'),history=a.get('history'),boundary=a.get('boundary'),question=a['question'],answer=a['answer'],window=a['window'],conclusion=a['conclusion'],points=visible)
