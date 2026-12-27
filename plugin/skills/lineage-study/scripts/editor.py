"""Editorial sidecars. Private research notes never go into the public biography."""
from pathlib import Path
import json

def inputs(read):
    return (read('research/portraits.json',{}),read('story/planning/development.json',{}),read('story/planning/prologue.json',{}))

def exports(data,book,portraits,plan):
    for n in data['nodes']:
        if n['kind']!='person': continue
        b=portraits.get(n['id'],{})
        if b.get('public'):
            n.setdefault('extra',{})['profile']=dict(summary=b['public'],refs=b.get('refs',[]),
              chapters=[i for i,c in enumerate(book.values()) if any(u.get('person')==n['id'] for u in c.get('uses',[]))])
    for part in plan.get('parts',[]):
        for k in part.get('chapters',[]):
            if k in book:
                data['extra']['chapters'][list(book).index(k)]['part']=part.get('title','')

def audit(inputs,nodes,edges,sources,book,core,issue,review,fields,write):
    bios,plan,intro=inputs
    people={k for k,v in nodes.items() if v['kind']=='person'}
    known=lambda ids: bool(ids) and set(ids)<=sources.keys()
    items={}
    used={}
    report={}
    for person in sorted(people):
        b=bios.get(person,{})
        rank=b.get('rank')
        good=rank in ('A','B','C') and fields(b,'public role') and known(b.get('refs'))
        if person in core and rank=='C':good=False
        if rank in ('A','B'):
            good=good and fields(b,'formation choice action card')
            if rank=='A':
                good=good and fields(b,'early habits change contrast voice')
            for j,m in enumerate(b.get('materials',[])):
                key=(person,m.get('id'))
                if key in items or not fields(m,'id event sourceType limit') or not known(m.get('refs')):
                    good=False
                items[key]=m
            if not b.get('materials') and not fields(b,'gap'):good=False
        if not good:
            issue('bio-'+person,'补查个人经历、可公开小传、素材与出处 '+nodes[person]['name'],1,[person])
        elif rank in ('A','B'):
            refs=set(b['refs']).union(*(m['refs'] for m in b.get('materials',[])))
            review('portrait-'+person,'遮去头衔和作品名，按行动辨认人物，复查动机、反例与隐私',[b,{x:sources[x] for x in sorted(refs)}],[person])
    if people and core&people and not any(bios.get(n,{}).get('rank')=='A' for n in core&people):
        issue('lead-person','选定核心主角并完成 A 级传记',1)
    chapters=[k for k,c in book.items() if c.get('type') not in ('prologue','epilogue')]
    for k,c in book.items():
        for u in c.get('uses',[]):
            pair=(u.get('person'),u.get('material'))
            j=u.get('scene')
            if pair not in items or type(j)!=int or not 0<=j<len(c.get('scenes',[])) or not fields(u,'excerpt purpose') or u['excerpt'] not in ''.join(c['scenes'][j][1]):
                issue('usage-'+k,'素材引用须指向真实素材和该节原句 '+k,2)
            else:
                used.setdefault(pair,[]).append(k)
    for key,m in items.items():
        n,i=key
        report[n+'/'+str(i)]=dict(chapters=used.get(key,[]),omitted=m.get('omit'))
    write('reviews/material-use.json',report)
    analyses='history generations comparison surprises forks choices question'
    if not fields(plan,analyses+' decision'):
        issue('editor-analysis','先比较时代、世代、实践、反常、分合、人生选择和全书问题',1)
    proposals=plan.get('proposals',[])
    if not {'history','people','theme'}<={v.get('axis') for v in proposals} or len({v.get('outline') for v in proposals})<3 or any(not fields(v,'outline gain loss') for v in proposals):
        issue('editor-options','分别拟历史、人物、问题三种结构并比较得失',1)
    stories=plan.get('discoveries',{})
    for sid,v in stories.items():
        if not fields(v,'change hook alternative') or not v.get('claims') or not set(v['claims'])<=edges.keys():
            issue('story-'+sid,'故事候选缺少变化、悬念、替代解释或真实证据',1)
    parts=plan.get('parts',[])
    if not parts or not stories or [k for t in parts for k in t.get('chapters',[])]!=chapters or len({t.get('title') for t in parts})!=len(parts):
        issue('backbone','各篇须按阅读顺序覆盖全部正式章节一次',2)
    for j,t in enumerate(parts):
        ids=t.get('stories',[])
        if not fields(t,'title question transition') or not ids or not set(ids)<=stories.keys() or not t.get('chapters'):
            issue('part-'+str(j),'检查篇名、问题、承接和故事候选',2)
        elif not any(set(stories[i].get('claims',[])) & set(book.get(ch,{}).get('evidence',[])) for i in ids for ch in t['chapters']):
            issue('part-link-'+str(j),'篇内故事与正文无共用证据',2)
    review('editor-structure','比较三套结构，执行顺序打乱、人物删除和反例测试',[plan,edges,sources,bios,chapters])
    if not fields(intro,'short stages cast') or len({intro.get(k) for k in ('short','stages','cast')})<3:
        issue('intro-plan','短述全书，拟时代与人物两版，允许略去旁支，禁止目录串烧',2)
    review('editor-recall','只读序章，复述历史变化、人物位置和想继续追问的事',[intro,plan,list(book.items())])
    review('editor-use','主角是否得到展开，哪些人应留在图中？抽查原句，不要求穷举素材',[report,bios,sources,list(book.items())])
