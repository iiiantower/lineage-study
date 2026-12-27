"""Persistent local workflow. Run inside a project, or use --root PATH."""
import editor
import argparse, json, sys, re, os, hashlib, base64, io, tempfile
from pathlib import Path
from datetime import datetime, timezone
from copy import deepcopy
from check import check, require
from reader import prepare, is_brand

HOME = Path(__file__).resolve().parents[1]
def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')

def write(path, data):
    path=Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(data,str):
        data=json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+'\n'
    with tempfile.NamedTemporaryFile('w',dir=path.parent,encoding='utf8',delete=False) as f:
        f.write(data)
    os.replace(f.name,path)

def read(path, default=None):
    return json.loads(Path(path).read_text(encoding='utf-8-sig')) if Path(path).exists() else default

def digest(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,ensure_ascii=False).encode()).hexdigest()

def local(path):
    p=Path(path).resolve()
    require(Path.cwd() in p.parents and not Path(path).is_absolute(),'项目外路径 '+str(path))
    return p

def safe(k):
    require(re.fullmatch('[a-zA-Z0-9_-]+',k),'请使用短英文 ID '+k)
    return k

def log(action):
    with open('history.jsonl','a',encoding='utf8') as f:
        f.write(json.dumps([now(),action],ensure_ascii=False)+'\n')

def init(args):
    require(not any(Path('.').iterdir()),'请选择空目录，续做用 next')
    for name in ['research/people','research/works','research/organizations','research/sources','research/relations','story','images','reviews','outputs','packets']:
        Path(name).mkdir(parents=True,exist_ok=True)
    write('PROJECT.md','# '+args.topic+'\n\n'+args.brief+'\n\n模式 '+args.mode+'。保存用户原话、范围、排除项、审查要求及变更。尊重证据边界。\n')
    write('project.json',dict(topic=args.topic,mode=args.mode,created=now()))
    d=read(args.source) if args.source else dict(version=1,scope=args.topic,nodes=[],claims=[],sources=[])
    require(d,'没有找到输入数据')
    chapters=d.setdefault('extra',{}).pop('chapters',[])
    order=[]
    for i,c in enumerate(chapters):
        k='ch%03d'%i
        order.append(k)
        write('story/'+k+'.json',c)
    write('story/order.json',order)
    for path in ['research/portraits.json','story/planning/development.json','story/planning/prologue.json']:
        write(path,{})
    write('research/lineage.json',d)
    write('research/scope.json',dict(scale='',entry='',question='',purpose='',boundary='',power='off',powerReason='',candidates=[]))
    write('research/coverage.json',[])
    write('research/reverse.json',[])
    write('research/questions.json',[])
    write('images/manifest.json',{})
    write('tasks.json',{})
    write('reviews/verdicts.json',{})
    log('init')

def bitmap(item):
    from PIL import Image
    path=local(item['file'])
    require(Path('images').resolve() in path.parents,'图片请放 images 内')
    raw=path.read_bytes()
    with Image.open(io.BytesIO(raw)) as im:
        require(im.format in ('PNG','JPEG','WEBP','GIF') and max(im.size)<=4096,'请使用合适的位图')
        fmt=im.format.lower()
        im.load()
    return 'data:image/'+fmt+';base64,'+base64.b64encode(raw).decode()

def load():
    global bios,plan,intro
    bios,plan,intro=editor.inputs(read)
    global meta,d,nodes,edges,sources,coverage,reverse,images,book,tasks,verdicts,questions,mode,docs
    meta=read('project.json')
    meta['scopePlan']=read('research/scope.json',{})
    require(meta,'先 init 或指定 --root')
    mode=meta['mode']
    d=read('research/lineage.json')
    nodes,edges,sources=({x['id']:x for x in d[k]} for k in ('nodes','claims','sources'))
    coverage=read('research/coverage.json')
    reverse=read('research/reverse.json')
    questions=read('research/questions.json')
    images=read('images/manifest.json')
    order=read('story/order.json')
    require(len(set(order))==len(order),'章节重复')
    book={k:read('story/'+safe(k)+'.json',{}) for k in order}
    tasks=read('tasks.json')
    verdicts=read('reviews/verdicts.json')
    docs={p.as_posix():p.read_text(encoding='utf-8-sig') for folder in ('research','story') for p in sorted(Path(folder).rglob('*.md'))}
    docs['PROJECT.md']=Path('PROJECT.md').read_text(encoding='utf-8-sig')

def context(ids):
    ks=set(ids)
    claims={k:v for k,v in edges.items() if k in ks}
    for c in claims.values():
        ks.update([c['from'],c.get('to')]+c.get('refs',[])+c.get('counter',[]))
    return dict(claims=claims,nodes={k:v for k,v in nodes.items() if k in ks},
        sources={k:v for k,v in sources.items() if k in ks},
        portraits={n:b for n,b in bios.items() if n in ks},
        notes={k:v for k,v in docs.items() if Path(k).stem in ks})

def assembled(tolerate=False):
    data=deepcopy(d)
    data["powerMode"]=meta["scopePlan"].get("power","off")
    data["scale"]=meta["scopePlan"].get("scale")
    for n in data['nodes']:
        im=images.get(n['id'],{})
        if im.get('file'):
            try:
                n.setdefault('extra',{}).update(image=bitmap(im),credit=im['credit'],caption=im['caption'])
            except Exception:
                if not tolerate:
                    raise
                n.setdefault('extra',{}).pop('image',None)
    extra=data.setdefault('extra',{})
    extra['chapters']=deepcopy(list(book.values()))
    extra.setdefault('title',meta['topic'])
    for i,c in enumerate(book.values()):
        for group in c.get('branches',[])+([c['branch']] if c.get('branch') else []):
            extra.setdefault('branchChapters',{})[group]=i
    editor.exports(data,book,bios,plan)
    return data

def page(data,preview):
    tpl=(HOME/'assets/atlas.html').read_text(encoding='utf8')
    raw=json.dumps(dict(prepare(deepcopy(data)),scale=read("research/scope.json",{}).get("scale")),ensure_ascii=True,allow_nan=False).replace('<',r'\u003c')
    if preview:
        tpl=tpl.replace('<title>','<title>预览 · ').replace('</style>','body:before{content:"研究预览 · 尚未正式验收";display:block;padding:10px;background:#f5e8cd}</style>',1)
    return tpl.replace('/*LINEAGE_DATA*/null',raw)

def enough(x):
    return isinstance(x,str) and x.strip().lower() not in ('','todo','待填','待补','略','...','pass','ok')

def content(text):
    return bool(text and any(enough(line) and not line.lstrip().startswith('#') for line in text.splitlines()))

def fields(obj,names):
    return all(enough(obj.get(n)) for n in names.split())

def blind_valid(r):
    return (r.get('method')=='independent-agent' and r.get('fork')=='none'
            and fields(r,'agent author basis finding test confusion')
            and r['agent'].strip().casefold()!=r['author'].strip().casefold())

def independent(a,b):
    return (blind_valid(a) and blind_valid(b) and
            a['agent'].strip().casefold()!=b['agent'].strip().casefold() and
            a['author']==b['author'] and
            any(a[k].strip()!=b[k].strip() for k in ('test','finding','confusion')))

def inspect():
    global issues,checks,warnings
    wide=meta['scopePlan'].get('scale') in ('S4','S5')
    issues={}
    checks={}
    warnings=[]
    def issue(k,desc,p=1,ids=()):
        issues[k]=dict(title=desc,priority=p,ids=sorted(ids))
    def review(k,desc,materials,ids=()):
        stamp=digest(materials)
        checks[k]=stamp
        r=verdicts.get(k,{})
        if r.get('hash')!=stamp or r.get('result')!='pass' or not fields(r,'basis finding test method'):
            issue(k,desc+(' · 原审查已过期' if r and r.get('hash')!=stamp else '')+' '+r.get('repair',''),1 if k in ('review-coverage','review-proof','review-images') else 3 if k.startswith(('review-','editor-recall','editor-use')) else 2,ids)
    try:
        warnings.extend(check(d))
    except (ValueError,KeyError,TypeError) as err:
        issue('data','补齐研究数据并通过 check.py · '+str(err),0)
    if meta['scopePlan'].get('scale') in ('S3','S4','S5'):
        receipt=verdicts.get('review-coverage',{})
        if receipt.get('result')=='pass' and not (blind_valid(receipt) and fields(receipt,'independentList omissions exclusions anomalies answer')):
            issue('scope-review','缺独立盲查记录',1)
    if not coverage:
        issue('coverage','从独立参照建立覆盖表，列候选支系、依据、缺口和排除理由',0)
    if not d.get('main') or not d.get('key'):
        issue('spine','确定核心对象、入选理由和主线事件',0)
    for q in questions:
        if q.get('status')!='closed' or not enough(q.get('resolution')):
            issue('lead-'+safe(q['id']),q['title'],q.get('priority',1),q.get('ids',[]))
    main=set(d.get('main',[]))
    if len({x.get("id") for x in coverage})!=len(coverage):
        issue("duplicates","支系 ID 重复",0)
    core=set(d.get('key',{}))
    groups={}
    for n,v in nodes.items():
        groups.setdefault(v.get('extra',{}).get('group'),set()).add(n)
    covered=set()
    for b in coverage:
        k=safe(b['id'])
        if fields(b,'excluded reason') and b.get('refs') and set(b['refs'])<=sources.keys():
            continue
        group=b.get('group')
        covered.add(group)
        ids=set(b.get('core',[]))
        core.update(ids)
        rel=set(b.get('main',[]))
        main.update(rel)
        ends={edges[r].get(side) for r in rel if r in edges for side in ('from','to')}
        if not (fields(b,'group reason gap') and b.get('refs') and set(b['refs'])<=sources.keys() and group in groups and ids and ids<=nodes.keys() and ids & groups[group] and rel and rel<=set(d.get('main',[])) and ids<=ends):
            issue('branch-'+k,'补齐覆盖依据、人物或实践、关键转折及在主线中的位置 '+k,0,ids|rel)
        if not any(nodes.get(i,{}).get('kind')=='work' for i in ends) and not enough(b.get('practice')):
            issue('work-'+k,'追查能证明做法的作品或匿名实践 '+k,1,rel)
        if not fields(b,'turn cross reverse') or not any(r.get('entry')==b.get('reverse') and k in r.get('branches',[]) for r in reverse):
            issue('trace-'+k,'核查变化、跨支线联系与独立反查 '+k,1,rel)
        if mode!='explore' and not fields(b,'atlasOnly') and not any(c.get('branch')==group or group in c.get('branches',[]) for c in book.values()):
            issue('chapter-'+k,'安排合适章节，可多支合讲，或说明仅留图谱的理由 atlasOnly  '+str(group),2,rel)
    for i,(group,members) in enumerate(groups.items()):
        if not group or group not in covered:
            issue('map-'+str(i),'核对分支覆盖 '+str(group),0,sorted(members)[:10])
        if not any(nodes[x]['kind']=='work' for x in members) and not any(b.get('group')==group and enough(b.get('practice')) for b in coverage):
            issue('missing-work-'+str(i),'缺代表作或可核实实践 '+str(group),1,sorted(members)[:10])
    if len(covered)!=len([b for b in coverage if not b.get('excluded')]):
        issue('groups','核对重复支系与排除项',0)
    if not covered:
        issue('roots','确定至少一条有证据的主线',0)
    for r in main:
        e=edges.get(r,{})
        core.update(e[s] for s in ('from','to') if s in e)
        if mode!='explore' and (not fields(e,'note') or not e.get('refs') or any(not fields(sources.get(s,{}),'origin') for s in e.get('refs',[]))):
            issue('proof-'+r,'主线补原始底本、依据及最强替代解释 '+r,1,[r])
    import scope
    planScope=meta['scopePlan']
    meta['scopeFindings']=scope.audit(planScope,d,coverage,reverse,issue,fields)
    count={'explore':1,'standard':2,'deep':2}[mode]
    if planScope.get('scale') in ('S3','S4','S5'):count=2
    from record import fingerprint
    version=fingerprint(d,coverage,planScope)
    stable=reverse[-count:]
    if any(r.get('version')!=version for r in stable) or len({r.get('entry') for r in stable})!=count or len(stable)!=count or len({r.get('origin') for r in stable})!=count or any(not fields(r,'entry origin found comparison') or r.get('changed') is not False or not r.get('refs') or not set(r['refs'])<=sources.keys() or r['origin'] not in [sources[s].get('origin') for s in r['refs']] for r in stable):
        issue('reverse','从独立底本先列名单再对照，主线改变后重新观察连续稳定轮次',1)
    if mode!='explore':
        for key in (['research/decisions.md','story/outline.md','story/cast.md','story/continuity.md']):
            if not content(docs.get(key)):
                issue(Path(key).stem,'撰写 '+key,1 if key.startswith('research') else 2)
    actual=[]
    report={k:{'total':0,'available':0,'missing':[]} for k in ('人物','品牌','作品','组织')}
    valid=set()
    for n,v in nodes.items():
        kind=v['kind']
        if kind=='org' and not fields(v.get('extra',{}),'subtype'):
            issue('type-'+n,'区分品牌、团队、学校、企业、产品线等 '+v['name'],1,[n])
        if n in core and kind in ('person','work','org'):
            path='research/'+{'person':'people','work':'works','org':'organizations'}[kind]+'/'+safe(n)+'.md'
            if not content(docs.get(path)):
                issue('file-'+n,'完成人物、作品或组织档案 '+path,1,[n])
        brand=kind=='org' and is_brand(v.get('extra',{}))
        if kind=='org' and type(v.get('extra',{}).get('brand')) is not bool:
            issue('brand-'+n,'明确 extra.brand 布尔值，产品线不可笼统计为品牌 '+v['name'],1,[n])
        if (n in core or mode=='deep' or kind=='person' or brand or wide and kind=='work') and kind in ('person','work','org'):
            im=images.get(n,{})
            try:
                require(fields(im,'search'),'缺检索记录')
                if v.get('extra',{}).get('image') and not im.get('file'):
                    require(fields(im,'caption rights') and v['extra'].get('credit'),'已有图片缺核验元数据')
                    from PIL import Image
                    raw=base64.b64decode(v['extra']['image'].split(',',1)[1],validate=True)
                    with Image.open(io.BytesIO(raw)) as imported:
                        imported.load()
                    actual.append(digest(v['extra']['image']))
                elif im.get('file'):
                    require(fields(im,'credit caption rights') and im['credit'].startswith(('https://','http://')),'缺图源、说明或使用依据')
                    actual.append(digest(bitmap(im)))
                else:
                    require(fields(im,'reason'),'缺图或未说明原因')
                    if mode!='explore' and (kind=='person' or brand or wide and kind=='work'):
                        attempts=im.get('attempts',[])
                        require(isinstance(attempts,list) and len({row['origin'] for row in attempts if isinstance(row,dict) and fields(row,'origin query result')})>=2,'缺两条独立来源的补查记录')
                        require(fields(im,'next'),'缺下一条可查途径或停止依据')
                if im.get('file') or v.get('extra',{}).get('image'):
                    valid.add(n)
            except Exception as err:
                issue('image-'+n,'配图 '+v['name']+' · '+str(err),1,[n])
    for n,v in nodes.items():
        kind=v['kind']
        if kind not in ('person','org','work'):
            continue
        category={'person':'人物','work':'作品','org':'品牌' if is_brand(v.get('extra',{})) else '组织'}[kind]
        row=report[category]
        row['total']+=1
        if n in valid:
            row['available']+=1
        else:
            row['missing'].append(dict(id=n,name=v['name'],core=n in core,reason=images.get(n,{}).get('reason','未通过检查')))
    write('reviews/image-coverage.json',report)
    for cat in (('人物','品牌','作品') if wide else ('人物','品牌')):
        row=report[cat]
        if mode!='explore' and row['missing'] and (row['available']<row['total']*.8 or any(m['core'] for m in row['missing'])):
            key={'作品':'review-works','人物':'review-portraits','品牌':'review-brands'}[cat]
            review(key,cat+'配图不足，逐项复查缺口、二次来源及限制，仍可补图不得通过',[row,images], [m['id'] for m in row['missing']])
    if not actual and mode!='explore':
        issue('no-images','图文交付没有可用图片，继续检索或受限交付',1)
    if not any(c.get('to') and nodes.get(c['from'],{}).get('kind')==nodes.get(c['to'],{}).get('kind')=='person' for c in edges.values()):
        warnings.append('没有直接人物关系，核查是否遗漏工作室、同辈与训练，不虚构师徒')
    research=[d,coverage,reverse,questions,{k:v for k,v in docs.items() if not k.startswith('story/')},meta]
    review('review-coverage','独立列候选再对照，记录漏项、跨支线与停止理由',research)
    review('review-proof','抽查原文并逐条核实关键判断和独立性，检查人物实践与作品',research)
    people={n for n in core if nodes.get(n,{}).get('kind')=='person'}
    if sum(1 for c in edges.values() if c.get('to') in people and c['from'] in people)<max(1,len(people)//3):
        review('review-people','核查稀少的人际记录、组织中介和独立源头，不虚构师徒',research,sorted(people))
    extra=d.get('extra',{})
    if wide:
        spec=extra.get('pyramid',{})
        layers=spec.get('layers',[])
        ids={x.get('id') for x in layers}
        if not fields(spec,'basis unit') or not ids or len(ids)!=len(layers) or not all(fields(x,'id label') for x in layers):
            issue('pyramid','按领域定义代际、分代依据和作品单位',1)
        if mode!='explore':
            order=[k for k,c in book.items() if c.get('type') not in ('prologue','epilogue')]
            last=-1
            for pos,g in enumerate(layers):
                keys=g.get('chapters')
                refs=g.get('refs')
                if not (fields(g,'theme highlight') and isinstance(refs,list) and refs and all(i in sources for i in refs)
                        and isinstance(keys,list) and keys and all(k in order for k in keys)
                        and [order.index(k) for k in keys]==sorted(set(order.index(k) for k in keys))
                        and order.index(keys[0])>=last):
                    issue('era-story-'+str(pos),'按代际顺序补主题、人物作品、来源与正文章节 '+str(g.get('label')),2)
                else:
                    last=order.index(keys[-1])
                    members={i for i,n in nodes.items() if n.get('kind')=='person' and n.get('extra',{}).get('layer')==g.get('id')}
                    if not any(members.intersection((e.get('from'),e.get('to'))) for k in keys for cid in book[k].get('evidence',[]) for e in [edges.get(cid,{})]):
                        issue('era-evidence-'+str(pos),'章节缺少本代人物的证据，核查分代与正文',2)
        people={i for i,n in nodes.items() if n['kind']=='person'}
        works={i for i,n in nodes.items() if n['kind']=='work'}
        linked={x for e in edges.values() if e.get('status') in ('verified','reported') for x,y in [(e.get('from'),e.get('to')),(e.get('to'),e.get('from'))] if x in works and nodes.get(y,{}).get('kind') in ('person','org')}
        if not works or not people:issue('pyramid-empty','补创作者及具体作品',1)
        for i in people|works:
            a=nodes[i].get('extra',{})
            if i in people and (a.get('layer') not in ids and not fields(a,'gap') or not fields(a,'basis') or not isinstance(a.get('roles'),list) or not a['roles']):
                issue('generation-'+i,'补职业分代依据、角色或明确缺口 '+i,1,[i])
            if i in works and (i not in linked or not fields(a,'reason') or not isinstance(a.get('year'),int)):
                issue('practice-'+i,'补作品年代、代表性与署名分工 '+i,1,[i])
        if works and not works.intersection(valid):
            issue('work-images','尚无可核实作品图片，补图或说明受限',1)
        review('review-pyramid','逐支验证职业形成期、创作阶段、作品版本与合作分工',[spec,coverage,d['nodes'],d['claims']])
    if planScope.get('power')=='on':
        from power import power,report
        try:
            windows=power(d)
            draft=extra.get('powerArticle') or {}
            if wide:
                if not fields(draft,'intro boundary') or not draft.get('introRefs'):
                    issue('analysis-text','补分析引子、出处与结论边界',2)
                if not fields(draft.get('metricNotes') or {},'same fresh shared'):
                    issue('analysis-metrics','按本次分母逐项解释三个指标及局限',2)
            planpacket=[windows,draft.get('question'),draft.get('answer'),draft.get('brief'),docs.get('research/focus.md')]
            if fields(draft,'question answer brief') and len(draft['brief'])<=300:
                review('power-plan','核对候选发现、反例、统一分母与 300 字缩略稿',planpacket)
            else:
                issue('power-outline','先在 extra.powerArticle 填入 question、answer、brief 缩略稿',1)
            article=report(d,windows) if draft.get('points') else None
            if not article:
                issue('power-article','按 lineage-editor/focus.md 提炼论点与正文。仅有旧窗口时可预览或受限交付',2)
            else:

                packet=[article,windows,d.get('sources'),d.get('claims'),draft.get('brief')]

                roles={'reader':'仅看默认页，复述判断和依据','critic':'独立复算并挑战结论','editor':'逐段反向提纲与删减'}
                for role,label in roles.items():
                    key='power-'+role
                    review(key,label,packet)
                    r=verdicts.get(key,{})
                    if r.get('result')=='pass' and not blind_valid(r):
                        issue(key,'需要独立审查者及原句批注',2)
                rs=[verdicts.get('power-'+k,{}) for k in roles]
                if all(blind_valid(r) for r in rs) and (len({r['agent'].strip().casefold() for r in rs})!=3 or len({r['author'] for r in rs})!=1):
                    issue('power-editor','三种角色需不同审查者且同一作者',2)
        except (KeyError,ValueError,TypeError,IndexError,AttributeError) as err:
            issue('power-input','复查统计数据与论证材料 '+str(err),1)
    if mode=='explore':
        try:
            page(assembled(),True)
        except Exception as e:
            issue('render','页面预检失败 '+str(e),2)
        return
    editor.audit((bios,plan,intro),nodes,edges,sources,book,core,issue,review,fields,write)
    direction=d.get('extra',{}).get('design',{})
    refs=direction.get('references',[])
    from urllib.parse import urlsplit
    domains={urlsplit(x['url']).hostname for x in refs if fields(x,'url authority lesson') and x['url'].startswith('https://')}
    if len(domains-{None})<2 or not fields(direction,'rationale'):
        issue('design-research','比较至少两家领域权威机构的页面，记录依据、可借鉴细节和独立取舍',2)
    review('review-images','核对图片身份、版本、许可和缺失影响',[images,actual,d['nodes']])
    if not book or next(iter(book.values())).get('type')!='prologue' or sum(c.get('type')=='prologue' for c in book.values())!=1:
        issue('prologue','全书首章必须是唯一序章，按传承树介绍人物、分叉与钩子',2)
    if mode=='deep' and (not book or list(book.values())[-1].get('type')!='epilogue'):
        issue('epilogue','补尾声，回应序章并重看作品',2)
    for i,(k,c) in enumerate(book.items()):
        ev=set(c.get('evidence',[]))
        trunk=set(c.get('main',[]))
        body=''.join(p for scene in c.get('scenes',[]) for p in scene[1])
        if not fields(c,'title opener') or not body.strip() or not trunk or not trunk<=ev<=edges.keys():
            issue('draft-'+k,'补正文、开场、证据、主线 '+k,2,ev)
        if len(body)<500:
            warnings.append(k+' 正文偏短 '+str(len(body))+' 字，试读重点检查动机、作品和结尾')
        links=[edges[r] for r in trunk if r in edges and edges[r].get('to') and edges[r]['status'] in ('reported','verified')]
        tied={r[x] for r in links for x in ('from','to')}
        if any(r in edges and edges[r]['status'] in ('disputed','open') for r in trunk) or not links or any(edges[r]['from'] not in tied for r in trunk if r in edges):
            issue('tree-'+k,'章节主干缺少可显示的真实关系，核对孤立人物 '+k,2,ev)
        if links and c.get('type') not in ('prologue','epilogue'):
            seen={links[0]['from']}
            for _ in range(len(tied)):
                for link in links:
                    if seen & {link['from'],link['to']}:
                        seen.update((link['from'],link['to']))
            if seen!=tied:
                review('compare-'+k,'核实独立主线对照理由，不强接孤岛',[c,context(ev)],ev)
        if 'tree' in c and not {e['id'] for e in links} <= {e['edge'] for e in c['tree']['links'] if not e.get('branch')}:
            issue('links-'+k,'主线关系未在章节家谱默认显示',2,ev)
        if not c.get('images') and not fields(c,'imageGap'):
            issue('illustrate-'+k,'配图指出观察细节，缺图写明原因 '+k,2,ev)
        for pair in c.get('images',[]):
            if not images.get(pair[0],{}).get('file') and not nodes.get(pair[0],{}).get('extra',{}).get('image'):
                issue('figure-'+k,'故事配图不存在 '+pair[0],2,ev)
        if c.get("branch") and not any(b.get("group")==c["branch"] and trunk.intersection(b.get("main",[])) for b in coverage):
            issue("match-"+k,"本章主线与覆盖表不符",2,ev)
        if mode=="deep" and c.get("type") not in ("prologue","epilogue") and not content(docs.get("story/"+k+".md")):
            issue("brief-"+k,"准备章节资料包 story/"+k+".md",2,ev)
        if not c.get("sceneClaims") or len(c["sceneClaims"])!=len(c.get("scenes",[])) or any(not row or not set(row)<=ev for row in c.get("sceneClaims",[])):
            issue("scene-"+k,"逐节标明说法 ID 到 sceneClaims",2,ev)
        packet=[c,{u['person']:bios.get(u['person']) for u in c.get('uses',[]) if 'person' in u},context(ev),docs.get('story/'+k+'.md'),[images.get(x) for x in sorted(tied)]]
        review('facts-'+k,'核对正文中人名、引语、动机、先后与传承强度 '+k,packet,ev)
        draft=Path('story/drafts',k+'.md')
        if draft.exists():
            from manuscript import parse
            title,opener,scenes=parse(draft.read_text(encoding='utf-8-sig'))
            if (title,opener,scenes)!=(c.get('title'),c.get('opener'),[x[:2] for x in c.get('scenes',[])]):
                issue('sync-'+k,'成稿和编辑版不同步，重新导入并核对图注和证据',2)
        if mode=='deep':
            photos=[]
            for im in c.get('images',[]):
                file=images.get(im[0],{}).get('file')
                if file and local(file).is_file():
                    photos.append(hashlib.sha256(local(file).read_bytes()).hexdigest())
            visible=[{x:c.get(x) for x in ('title','opener','bridge','images','diagrams','tree','main','evidence','question','answer')},[x[:2] for x in c.get('scenes',[])],photos,
                     [edges.get(x) for x in c.get('evidence',[])],
                     [nodes.get(x) for x in sorted(tied)]]
            receipts=[]
            for slot in ('A','B'):
                key='blind-'+slot+'-'+k
                review(key,'独立外行 '+slot+' 盲读图文及家谱 '+k,visible)
                receipt=verdicts.get(key,{})
                receipts.append(receipt)
                if receipt.get('result')=='pass' and not blind_valid(receipt):
                    issue(key,'缺独立读者记录 '+slot,2)
            if not independent(*receipts):
                issue('blind-B-'+k,'需要第二位不同的独立读者与独立批注 '+k,2)
            packet=[visible,receipts]
        review('listen-'+k,'总编核对两份批注、返工和复读' if mode=='deep' else '外行复述与卡点核查',packet,ev)
    review('review-book','主问题、逐段反向提纲、删减与复述，核对序章到结尾。领域版逐代复述难题、人物作品和变化',[list(book.items()),docs,coverage])
    if verdicts.get('review-book',{}).get('result')=='pass' and not fields(verdicts['review-book'],'centralQuestion reverseOutline deletion recall'):
        issue('review-book','补充主线与删改实录',2)
    try:
        data=assembled()
        check(data)
        html=page(data,False)
        review('review-ui','浏览器验收桌面与窄屏、分代与作品归属、主干、证据、章节、图片及可选分析切换',html)
    except Exception as e:
        issue('render','页面预检失败 '+str(e),2)

def queue():
    result={}
    for k,v in tasks.items():
        if v.get('status')=='done':
            if all(local(f).exists() and digest(local(f).read_bytes().hex())==h for f,h in v.get('outputs',{}).items()):
                continue
            v['status']='stale'
        result[k]=v
    result.update(issues)
    return dict(sorted(result.items(),key=lambda kv:(kv[1]['priority'],kv[0] in checks,kv[0])))

def sync():
    inspect()
    work=queue()
    ready=[k for k,t in work.items() if not any(dep in work for dep in t.get('after',[]))]
    if 'editor-structure' in ready and not any(k in work for k in ('editor-analysis','editor-options','backbone','data','coverage')) and not any(work[k]['priority']<2 for k in ready):
        ready.remove('editor-structure')
        ready.insert(0,'editor-structure')
    ready.sort(key=lambda key: (work[key]['priority'],key.startswith('listen-')))
    marker=read("outputs/last-build.json",{})
    state=digest([d,coverage,reverse,questions,images,list(book.items()),docs,verdicts,bios,plan,intro])
    if marker and marker.get("input")!=state and not marker.get("stale"):
        marker["stale"]=True
        write("outputs/last-build.json",marker)
    require(not work or ready,'任务依赖循环')
    summary=dict(scope=meta.get('scopeFindings'),project=meta['topic'],mode=mode,updated=now(),pending=len(work),next=ready[:8],
        counts={k:len(d[k]) for k in ('nodes','sources','claims')},branches=len(coverage),chapters=len(book),
        input=state,previousBuildStale=bool(marker and (marker.get("stale") or work)),status='pending' if work else 'checked',warnings=warnings)
    write('tasks.json',tasks)
    write('progress.json',summary)
    write('reviews/acceptance.json',dict(summary=summary,queue=work,versions=checks))
    return work,summary

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=Path.cwd())
    parser.add_argument('action',choices='init next context status audit preview release limited add complete review packet'.split())
    parser.add_argument('key',nargs='?')
    parser.add_argument('--topic')
    parser.add_argument('--source',type=Path)
    parser.add_argument('--mode',choices=['deep','standard','explore'],default='deep')
    parser.add_argument('--brief',default='')
    parser.add_argument('--priority',type=int,choices=range(4),default=1)
    for name in ['ids','after','files']:
        parser.add_argument('--'+name,nargs='+',default=[])
    a=parser.parse_args()
    if a.source:
        a.source=a.source.resolve()
    act=a.action
    if act=='init':
        require(a.topic,'需要 --topic')
        a.root.mkdir(exist_ok=True,parents=True)
    os.chdir(a.root)
    if act=='init':
        init(a)
    load()
    k=a.key
    if act=='add':
        require(safe(k).startswith('T-') and k not in tasks and a.brief,'新任务需要唯一 T-xxx 和 --brief')
        require(set(a.after)<=tasks.keys(),'前置任务需为已有自定义任务')
        tasks[k]=dict(title=a.brief,priority=a.priority,ids=a.ids,after=a.after,status='pending')
        log(['add',k])
    if act=='complete':
        require(k in tasks and a.files and a.brief,'自定义任务需要 --brief 和 --files，自动缺口修好后自行消失')
        inspect()
        queue()
        require(all(tasks[x]['status']=='done' for x in tasks[k]['after']),'前置未完成')
        tasks[k].update(status='done',result=a.brief,outputs={x:digest(local(x).read_bytes().hex()) for x in a.files})
        log(['complete',k,a.brief])
    work,summary=sync()
    if act=='review':
        require(k in checks and a.source,'指定审核 ID 及 --source 审稿 JSON')
        r=read(a.source)
        require(r and r.get('hash')==checks[k] and r.get('result') in ('pass','fail') and fields(r,'basis finding test method'),'版本变化或缺少复核依据、判断、测试、方法')
        require(r['result']=='pass' or fields(r,'repair'),'失败须含 repair')
        if k in ('power-reader','power-critic','power-editor'):
            require('power-plan' not in work,'请先通过缩略稿审查')
            require(blind_valid(r),'需要未继承作者上下文的独立审查者')
            for role in ('power-reader','power-critic','power-editor'):
                peer=verdicts.get(role,{})
                if role!=k and peer.get('hash')==checks[k]:
                    require(independent(r,peer),'三位审查者必须独立')
            if r['result']=='pass':
                require(not any(x[0]==k and x[1].get('hash')==checks[k] and x[1].get('result')=='fail' for x in (json.loads(line)[1] for line in Path('history.jsonl').read_text(encoding='utf8').splitlines()) if isinstance(x,list) and len(x)==2 and isinstance(x[1],dict)),'退回后需改稿再审')
        if k.startswith('blind-'):
            require(blind_valid(r),'需要隔离的非作者 Agent ID、作者 ID 和原句批注')
            other='blind-'+('B' if k[6]=='A' else 'A')+k[7:]
            peer=verdicts.get(other,{})
            if peer.get('hash')==checks[k]:
                require(independent(r,peer),'两位读者须不同，使用同一作者 ID，不能复用批注')
            for line in Path('history.jsonl').read_text(encoding='utf8').splitlines():
                entry=json.loads(line)[1]
                if isinstance(entry,list) and len(entry)==2 and entry[0] in (k,other) and isinstance(entry[1],dict):
                    prior=entry[1]
                    require(not (prior.get('hash')==checks[k] and prior.get('result')=='fail' and r['result']=='pass'),'盲读退回，请实际改稿并重新双读')
        if r['result']=='pass':
            if mode=='deep' and k.startswith('listen-'):
                require(all('blind-'+slot+'-'+k[7:] not in work for slot in 'AB'),'须先收齐本版两份独立通过记录')
            old=verdicts.get(k,{})
            if old.get('result')=='fail' and old.get('hash')==checks[k]:
                require(not k.startswith('listen-'),'读者试读失败后必须实际修订稿件')
                require(fields(r,'recheck') and r['test']!=old.get('test'),'未修改材料，须给出独立复测结果和 recheck 理由')
            if k=='review-coverage' and meta['scopePlan'].get('scale') in ('S3','S4','S5'):
                require(blind_valid(r) and fields(r,'independentList omissions exclusions anomalies answer'),'需独立盲列、差集、排除项、异常和原问题复核')
            needed={'review-book':'centralQuestion reverseOutline deletion recall','power-plan':'candidates rejected alternative denominator','power-reader':'recall numbers','power-critic':'recompute alternative boundary','power-editor':'reverseOutline deletion transition','editor-structure':'orderTest deletionTest rejected','editor-recall':'timeline tree curiosity mismatch','editor-use':'recognition omission'}
            if k.startswith('listen-'):
                needed[k]='reader turningPoint confusion edit'
            if k in needed:
                require(fields(r,needed[k]),'缺审查实录 '+needed[k])
        r['time']=now()
        verdicts[k]=r
        write('reviews/verdicts.json',verdicts)
        log([k,r])
        work,summary=sync()
    if act in ('next','context','packet') and work:
        k=k or summary['next'][0]
        require(k in work,'任务不存在或已通过')
        item=work[k]
        result=dict(id=k,**item,hash=checks.get(k))
        if act!='next':
            if k=='review-coverage':
                scopePlan=meta['scopePlan']
                result=dict(id=k,hash=checks[k],topic=meta['topic'],scope={f:scopePlan.get(f) for f in ('entry','question','purpose','boundary','scale')})
            elif k=='power-plan':
                result.update(outline={i:d['extra']['powerArticle'][i] for i in ('question','answer','brief')},candidates=docs.get('research/focus.md'))
            elif k in ('power-editor','power-critic','power-reader'):
                from power import power,report
                windows=power(d)
                article=report(d,windows)
                result=dict(id=k,hash=checks[k],article=article,primary=next(w['core'] for w in windows if w['title']==article['window']))
                if k=='power-critic':
                    result.update(windows=windows,raw=d['extra']['power'],sources=d['sources'])
                else:
                    for pt in article['points']:pt.pop('refs',None)
            elif k=='editor-recall':
                c=next(iter(book.values()),{})
                result=dict(id=k,hash=checks[k],opener=c.get('opener'),body=[x[:2] for x in c.get('scenes',[])],bridge=c.get('bridge'))
            elif k.startswith('blind-') or k.startswith('listen-'):
                c=book[k[7:]]
                result=dict(id=k,hash=checks[k],title=c.get('title'),figures=c.get('images',[]),opener=c.get('opener'),body=[s[:2] for s in c.get('scenes',[])],bridge=c.get('bridge'))
            else:
                ids=set(a.ids or item['ids'])
                links=[cid for cid,e in edges.items() if ids & {e.get('from'),e.get('to')}]
                result.update(brief=docs['PROJECT.md'],branches=[b.get('group') for b in coverage],
                    material=context(ids|set(links[:16])),other=links[16:],previous=verdicts.get(k))
                if k.startswith('facts-'):
                    result['chapter']=book[k[6:]]
            if act=='packet':
                write(local('packets/'+safe(k)+'.json'),result)
                return print('packets/'+k+'.json')
        return print(json.dumps(result,ensure_ascii=False,indent=2))
    if act in ('preview','limited','release'):
        if act=='release':
            require(not work,'未通过验收，请查看 reviews/acceptance.json')
        if act=='limited':
            require(a.brief,'需说明实际限制及重启条件')
        data=assembled(act!='release')
        check(data)
        label=('exploration' if mode=='explore' else 'lineage') if act=='release' else act
        data['audit']=dict(original=data.get('audit'),coverage=coverage,reverse=reverse,limitations=a.brief,status=label)
        out=Path('outputs')/label
        html=page(data,label!='lineage')
        write(out.with_suffix('.json'),data)
        write(out.with_suffix('.html'),html)
        write(out.with_suffix('.md'),docs['PROJECT.md']+'\n\n'+label+' '+a.brief+'\n\n'+docs.get('research/decisions.md','')+'\n\n'+
            json.dumps(dict(summary=summary,coverage=coverage,reverse=reverse,open=work,reviews=verdicts),ensure_ascii=False,indent=2))
        write('outputs/last-build.json',dict(input=summary["input"],version=digest(html),state=label,time=now()))
        log([act,label,a.brief])
        return print(out.with_suffix('.html'))
    if act=='audit':
        for key,v in work.items():
            print(key,v['title'])
        if work:
            return 2
    print(json.dumps(summary,ensure_ascii=False,indent=2))

if __name__=='__main__':
    try:
        sys.exit(main())
    except (OSError,ValueError,KeyError,TypeError,IndexError) as e:
        sys.exit(str(e))




