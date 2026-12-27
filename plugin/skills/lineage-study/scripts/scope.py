"""Coverage outside the graph. Reuse project issues, sources and reverse rounds."""
def audit(s,d,branches,rounds,issue,fields):
    scale=s.get('scale')
    if scale not in ('S1','S2','S3','S4','S5') or not fields(s,'entry purpose boundary question') or s.get('power','off') not in ('on','off','limited'):
        issue('scope','先按 scope.md 确定问题、尺度、边界和话语分析条件',0)
        return {}
    large=scale>='S3'
    if s.get('power')=='limited' or (s.get('power')=='on' and (not fields(s,'powerReason') or not d.get('extra',{}).get('power'))):
        issue('scope-power','核对话语分析与承诺，缺分母且用户明确要求时仅可受限交付',1)
    nodes={x['id']:x for x in d['nodes']}
    refs={x['id']:x.get('origin') for x in d['sources']}
    groups={b['id'] for b in branches if not b.get('excluded')}
    rows=s.get('candidates',[])
    if large and not any(r.get('kind')!='branch' and r.get('state')=='in' for r in rows):issue('scope-objects','核对外部人物、作品或实践候选',1)
    if not rows:issue('candidates','先从图外独立列出候选，不能只复制现有节点',0)
    included=set();origins=set();names=set();counts={}
    for i,r in enumerate(rows):
        state=r.get('state','open')
        counts[state]=counts.get(state,0)+1
        key=(r.get('kind'),r.get('name'))
        source=refs.get(r.get('ref'))
        if source:origins.add(source)
        valid=fields(r,'kind name reason') and key not in names and source
        names.add(key)
        if state=='in':
            target=r.get('id')
            valid=valid and (target in groups if key[0]=='branch' else nodes.get(target,{}).get('kind')==key[0])
            if valid and key[0]=='branch':included.add(target)
        elif state in ('out','gap'):
            valid=valid and fields(r,'check') and (state!='gap' or r.get('critical') is False)
        else:valid=False
        if not valid:issue('candidate-'+str(i),'补查、核对归属或复核排除理由 '+str(key[1]),1)
    if large:
        if len(origins)<2 or groups-included or not included or not fields(s,'periods roles'):
            issue('scope-map','用两种独立底本定位时期、角色和支线，逐一对照覆盖表',0)
        if scale>='S4' and ((len(groups)<2 and not fields(s,'singleBranchEvidence')) or not fields(s,'regions languages')):
            issue('field','整体领域需分支研究，并反查地域、语言偏差',0)
        if scale=='S5' and not fields(s,'volumes'):
            issue('volumes','列分卷成果位置和各卷未决问题',1)
        last=rounds[-2:]
        if (len(last)<2 or not groups.issubset({g for r in last for g in r.get('branches',[])})
            or not any(r.get('holdout') is True for r in last)
            or any(not fields(r,'challenge') or r.get('newCore')!=0 or r.get('newBranch')!=0 for r in last)):
            issue('saturation','两轮异源反查须覆盖全部主支，含保留入口、反例和新增关键项记录；发现重要遗漏则重开',1)
    if scale=='S2' and not fields(s,'frontier'):
        issue('frontier','核查上下游、同代与旁系的边界，记录停止原因',1)
    edges=d['claims']
    core={i for b in branches for i in b.get('core',[]) if nodes.get(i,{}).get('kind')=='person'}
    flags={}
    for label,side in [('noIncoming','to'),('noOutgoing','from')]:
        flags[label]=sorted(core-{e.get(side) for e in edges if e.get('from')!=e.get('to')})
    works={i for i,n in nodes.items() if n['kind']=='work'}
    flags['noWork']=sorted(core-{x for e in edges for x,y in [(e.get('from'),e.get('to')),(e.get('to'),e.get('from'))] if y in works})
    return dict(scale=scale,candidates=counts,checkDirectionAndPractice=flags)
