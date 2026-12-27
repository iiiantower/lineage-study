"""Flag fragile claims and map cuts. Never infer causation from reachability."""
import sys
from collections import Counter, defaultdict
from check import read

def groups(nodes, edges, exclude=None):
    adj = {i: set() for i in nodes if i != exclude}
    for a,b in edges:
        if a in adj and b in adj:
            adj[a].add(b)
            adj[b].add(a)
    result = []
    while adj:
        stack = [next(iter(adj))]
        found = set()
        while stack:
            i = stack.pop()
            if i in found:
                continue
            found.add(i)
            stack.extend(adj.pop(i) - found)
        result.append(sorted(found))
    return result

def review(d):
    src = {s['id']:s for s in d['sources']}
    names = {n['id']:n['name'] for n in d['nodes']}
    def origin(k):
        return src[k].get('origin')
    main = set(d.get('main',[]))
    deps = defaultdict(list)
    graph = set()
    strict = set()
    peers = defaultdict(list)
    counts = Counter(c['status'] for c in d['claims'])
    print('范围',d['scope'])
    print('已核实 %d，据述 %d，争议 %d，待查 %d' % tuple(counts[k] for k in ('verified','reported','disputed','open')))
    for c in d['claims']:
        cid, st = c['id'], c['status']
        refs = [origin(k) for k in c['refs']]
        if st in ('verified','reported') and (cid in main or not main):
            if not all(refs):
                print('底本待辨',cid)
            elif len(set(refs)) == 1:
                deps[refs[0]].append(cid)
        if set(refs).intersection(origin(k) for k in c.get('counter',[])) - {None}:
            print('正反说法有共同底本，复读上下文',cid)
        if 'to' not in c:
            continue
        pair = tuple(sorted([c['from'],c['to']]))
        peers[pair].append((cid,st))
        if st in ('verified','reported'):
            graph.add(pair)
        if st=='verified':
            strict.add(pair)
    print('移除单个底本后，失去全部所列支持的记录（%s）' % ('主线' if main else '全档'))
    for root,ids in deps.items():
        print(root,'→',', '.join(ids))
    for pair,rows in peers.items():
        if len(set(st for _,st in rows))>1:
            print('同一对对象有不同状态，图文不可合并',*pair,rows)
    base=groups(names,graph)
    print('仅已核实关系的连通组数',len(groups(names,strict)),'含据述时',len(base),'（包括孤立节点）')
    for g in base:
        if len(g)==1:
            print('没有已核实或据述的直接连接',g[0],names[g[0]])
    candidates = list(d.get('key',{})) if len(names)>400 else list(names)
    if len(names)>400:
        print('大图仅测试已标记的关键节点')
    for n in candidates:
        delta=len(groups(names,graph,n))-len(base)
        if delta>0:
            print('结构桥梁候选',n,names[n],'移除后多出 %d 个分组' % delta)
    print('按无向直接关系计算，仅用于排查。连通不证明影响，底本名称不同也不保证独立。')

if __name__=='__main__':
    if len(sys.argv)!=2:
        sys.exit("python audit.py lineage.json")
    try:
        review(read(sys.argv[1]))
    except (OSError,ValueError) as e:
        sys.exit(str(e))
