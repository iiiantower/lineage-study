"""Adapt lineage v1 records to the offline atlas and chapter reader."""
import re
from design import design
from urllib.parse import urlsplit
from check import require

KINDS = dict(person='P', work='W', org='B', concept='C', event='E')
STATUS = dict(verified='已核实', reported='据述', disputed='有争议', open='待查')
ROLES = dict(design='PW', producer='BW', review='PW', version='WW', influence='WW', component='WW')


def is_brand(meta):
    if type(meta.get('brand')) is bool:
        return meta['brand']
    subtype=str(meta.get('subtype','')).lower()
    return '品牌' in subtype or 'brand' in subtype

def web(url):
    if not url:
        return ''
    address = urlsplit(url)
    require(address.scheme in ('http', 'https') and address.hostname, '网页地址无效 '+url[:60])
    return url


def identifiers(records):
    result = {}
    for record in records:
        key = record['id']
        safe = re.fullmatch(r'[a-zA-Z0-9_.:-]+', key) and key not in ('__proto__','constructor','toString')
        result[key] = key if safe else 'u-'+key.encode().hex()
    require(len(set(result.values())) == len(result), '内部标识冲突，请更换 ID')
    return result


def timeline(edges, main):
    confirmed = [edge for edge in edges if edge['status'] in ('已核实','据述')]
    confirmed.sort(key=lambda edge: (edge["year"] is None,edge["year"]))
    primary = [edge for edge in confirmed if edge['id'] in main] or confirmed
    featured = {edge['id'] for edge in primary}
    rows, links, seen = [], [], set()
    for edge in primary + [item for item in confirmed if item['id'] not in featured]:
        branch = '' if edge['id'] in featured else 'more'
        for key in dict.fromkeys([edge['a'],edge['b']]):
            if key in seen:
                continue
            seen.add(key)
            rows.append(dict(year=edge['time'] or '未定', sort=edge['year'], nodes=[dict(id=key,branch=branch,note=edge['verb'])]))
        if edge['a'] != edge['b']:
            links.append(dict(a=edge['a'],b=edge['b'],edge=edge['id'],branch=branch,lane=1+len(links)%3,label=edge['verb']))
    rows.sort(key=lambda row: (row['sort'] is None,row['sort']))
    branches = {'more':'其他关系'} if len(primary)<len(confirmed) else {}
    return dict(title='沿事件读主线' if rows else '待核线索', caption='每个对象只在首次列入主线或支线时出现。关系发生时间见连线证据。',
                branches=branches,rows=rows,links=links,checks=[edge['id'] for edge in edges if edge not in confirmed])


def reader(extra, edges, main, node_ids, claim_ids):
    chapters = extra.get('chapters')
    if not chapters:
        ordered = list(dict.fromkeys(main+list(edges)))
        chapters = [dict(title='研究记录',evidence=ordered,scenes=[
            [edge['time']+' · '+edge['verb'] if edge['time'] else edge['verb'],
             [edge['status']+' · '+edge['claim']], [[ref['label'],ref['url']] for ref in edge['refs']]]
            for edge in (edges[key] for key in ordered)])]
    for chapter in chapters:
        evidence = chapter.setdefault('evidence',list(edges))
        selected = [edges[key] for key in evidence]
        chapter['evidence'] = [claim_ids[key] for key in evidence]
        chapter['number'] = str(chapter.get('number',''))
        for image in chapter.setdefault('images',[]):
            image[0] = node_ids[image[0]]
        for scene in chapter['scenes']:
            if len(scene)==2:
                scene.append([])
            for label,url in scene[2]:
                web(url)
            if len(scene)>3:
                require(all(type(index) is int and 0<=index<len(chapters) for index in scene[3]), '章节跳转无效')
        if 'tree' not in chapter:
            chapter['tree'] = timeline(selected,[claim_ids[key] for key in chapter.get('main',main)])
            continue
        tree = chapter['tree']
        for branch in tree.setdefault('branches',{}):
            require(re.fullmatch('[a-zA-Z0-9_-]+',branch), '支线 ID 无效')
        members = set()
        for row in tree['rows']:
            for tile in row['nodes']:
                members.add(tile['id'])
                tile['id'] = node_ids[tile['id']]
        tree['checks'] = [claim_ids[key] for key in tree.get('checks',[])]
        for link in tree['links']:
            edge = edges[link['edge']]
            require(edge['id'] in chapter['evidence'], '家谱引用需要列入本章 evidence')
            require(edge['status'] in ('已核实','据述'), '待核关系请放入 checks')
            require({link['a'],link['b']} <= members, '家谱节点缺失')
            link['a'],link['b'] = node_ids[link['a']],node_ids[link['b']]
            require({link['a'],link['b']} == {edge['a'],edge['b']}, '连线与证据端点不符')
            link['edge'] = edge['id']
            link['lane'] = int(link.get('lane',0))
            link.pop('pair',None)
    return chapters


def prepare(source):
    extra = source.get('extra',{})
    node_ids = identifiers(source['nodes'])
    claim_ids = identifiers(source['claims'])
    notes = {node_ids[key]:note for key,note in source.get('key',{}).items()}
    groups, values, edges, sources = {}, {}, {}, {}
    for item in source['sources']:
        sources[item['id']] = dict(label=item['title']+' · '+item['locator'],url=web(item.get('url')))
    for node in source['nodes']:
        key = node_ids[node['id']]
        meta = node.get('extra',{})
        title = meta.get('group') or '全部对象'
        group = groups.setdefault(title,dict(title=title,ids=[],index=len(groups)))
        group['ids'].append(key)
        image = meta.get('image')
        if image:
            require(meta.get('credit') and re.fullmatch(r'data:image/(jpeg|png|webp|gif);base64,[0-9a-zA-Z+/=]+',image),key+' 需内嵌位图与图源')
        values[key] = dict(id=key,name=node['name'],type=KINDS[node['kind']],group=group['index'],key=key in notes,
                           basis=meta.get("basis"),reason=meta.get("reason"),roles=meta.get("roles",[]),layer=meta.get("layer"),profile=meta.get('profile'),subtype=meta.get('subtype'),brand=is_brand(meta),caption=meta.get('caption'),image=image,credit=web(meta.get('credit')),url=web(meta.get('url')),year=meta.get('year'))
    for v in values.values():
        profile=v.get('profile')
        if isinstance(profile,dict):
            v['profile']=dict(summary=profile.get('summary',''),chapters=profile.get('chapters',[]),sources=[sources[k] for k in profile.get('refs',[])])
        else:
            v['profile']=None
    sources_by_id = {item['id']:item for item in source['sources']}
    earliest = {}
    for record in source['claims']:
        meta = record.get('extra',{})
        first = node_ids[record['from']]
        second = node_ids[record.get('to',record['from'])]
        year = record.get('year')
        status = record['status']
        if year is not None and status in ('verified','reported'):
            for key in [first,second]:
                earliest[key] = min(year,earliest.get(key,year))
        role = meta.get('role')
        if 'role' not in meta:
            pair = values[first]['type'] + values[second]['type']
            if pair == 'PW' and record['verb'] in ('设计','共同设计','创作','试印'):
                role = 'design'
            if pair == 'BW' and record['verb'] in ('制造','生产','发行'):
                role = 'producer'
        if role not in ROLES:
            role = None
        reverse = bool(meta.get('reverse'))
        if role:
            types = values[first]['type']+values[second]['type']
            if role=='producer' and types=='WB':
                reverse = True
            require((types[::-1] if reverse else types)==ROLES[role] and first!=second,'偏好角色与对象不符 '+record['id'])
            if status in ('open','disputed'):
                role = 'review' if role in ('design','review') else None
        refs = [sources[key] for key in record['refs']]
        refs.extend(dict(sources[key],label='相反记录 · '+sources[key]['label']) for key in record.get('counter',[]))
        transfer = record.get('transfer',{})
        detail = [label+' · '+transfer[field] for field,label in [('kept','保留'),('changed','改变'),('via','途径')] if field in transfer]
        origins = [sources_by_id[key].get('origin') for key in record['refs']]
        if len(origins)>1 and all(origins) and len(set(origins))==1:
            detail.append('多处定位来自同一底本')
        if record.get('note') and record['note']!=record['text']:
            detail.append(record['note'])
        edges[record['id']] = dict(id=claim_ids[record['id']],a=first,b=second,trace=meta.get('trace'),verb=record['verb'],relationType=str(meta.get('relationType') or '').strip(),claim=record['text'],refs=refs,
            status=STATUS[status],time=record.get('when',str(year) if year is not None else ''),year=year,kind=role,reverse=reverse,
            detail=detail,tree=bool(meta.get('tree')) and status in ('已核实','据述'),symmetric=meta.get('symmetric',False),main=record['id'] in source.get('main',[]))
    for key,node in values.items():
        if node['year'] is None:
            node['year'] = earliest.get(key)
    years = sorted({node['year'] for node in values.values() if node['year'] is not None})
    step = max(1,(len(years)+7)//8)
    eras = []
    for start in range(0,len(years),step):
        block = years[start:start+step]
        eras.append([str(block[0]) if len(block)==1 else f'{block[0]}–{block[-1]}',block[-1]])
    eras.append(['时间未定',None])
    main = source.get('main',[])
    focus = node_ids[extra['focus']] if extra.get('focus') else edges[main[0] if main else next(iter(edges))]['a']
    chapters = reader(extra,edges,main,node_ids,claim_ids)
    mapping = extra.get("branchChapters", {})
    for group in groups.values():
        index = mapping.get(group["title"])
        if index is None:
            overlaps = [len(set(group["ids"]) & {node["id"] for row in chapter["tree"]["rows"] for node in row["nodes"]}) for chapter in chapters]
            if max(overlaps):
                index = overlaps.index(max(overlaps))
        if index is not None:
            require(type(index) is int and 0 <= index < len(chapters), "支线章节索引无效")
            group.update(chapter=index,title=chapters[index]["title"])
    windows,article=[],None
    if source.get('powerMode')=='on':
        from power import power,report
        windows=power(source)
        article=report(source,windows)
    return dict(pyramid=extra.get("pyramid",{}),power=windows,powerArticle=article,design=design(source),title=extra.get('title',source['scope']),topic=extra.get('topic','作品谱系'),scope=source['scope'] if extra.get('title') else '',
                values=values,parts=list(edges.values()),groups=list(groups.values()),eras=eras,notes=notes,focus=focus,
                chapters=chapters)

