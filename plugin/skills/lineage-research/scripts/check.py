"""Structural checks only. No external dependencies or network calls."""
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit

def require(ok, message):
    if not ok:
        raise ValueError(message)

def string(s):
    return isinstance(s, str) and bool(s.strip())

def index(data, field, required):
    rows = data.get(field)
    require(isinstance(rows, list), field + " 需为数组")
    result = {}
    for pos, obj in enumerate(rows):
        ctx = f"{field}[{pos}]"
        require(isinstance(obj, dict), ctx + " 不是对象")
        for k in ["id"] + required.split():
            require(string(obj.get(k)), ctx + " 缺少有效 " + k)
        key = obj["id"]
        require(key not in result, "重复 ID " + key)
        result[key] = obj
    return result

def refs(ids, pool, ctx):
    require(isinstance(ids, list), ctx + " 需为数组")
    for x in ids:
        require(string(x) and x in pool, f"{ctx} 引用不存在 {x}")
    require(len(set(ids)) == len(ids), ctx + " 重复引用")

def check(data):
    require(isinstance(data, dict) and type(data.get("version")) is int and data["version"] == 1, "仅支持 version 1")
    require(string(data.get("scope")), "缺少研究范围")
    nodes = index(data, "nodes", "name kind")
    sources = index(data, "sources", "title locator")
    claims = index(data, "claims", "from verb text status")
    require(nodes and claims, "缺少对象或说法")
    main = data.get("main", [])
    refs(main, claims, "main")
    key = data.get("key", {})
    require(isinstance(key, dict) and all(k in nodes and string(v) for k,v in key.items()), "关键节点或入选理由无效")
    warnings, used, seen = [], set(), set()
    for n, obj in nodes.items():
        require(obj["kind"] in ("person","work","org","concept","event"), n+" 未知对象类型")
        if obj["name"] in seen:
            warnings.append("同名对象需消歧 "+n)
        seen.add(obj["name"])
    for s,obj in sources.items():
        if "url" in obj:
            url = obj["url"]
            require(string(url) and not any(c.isspace() for c in url), s+" 无效链接")
            u = urlsplit(url)
            require(u.scheme in ("http","https") and u.hostname and not u.username, s+" 只接受可复查的网页地址")
        if "origin" in obj:
            require(string(obj["origin"]), s+" 底本标记无效")
    for cid,c in claims.items():
        st = c["status"]
        require(st in ("verified","reported","disputed","open"), cid+" 状态无效")
        ends = [c["from"]] + ([c["to"]] if "to" in c else [])
        refs(ends, nodes, cid)
        used.update(ends)
        for k in ["when","note"]:
            if k in c:
                require(string(c[k]), cid+" 无效字段 "+k)
        if "year" in c:
            require(type(c["year"]) is int and abs(c["year"]) < 1000000, cid+" year 需要整数")
        if "transfer" in c:
            t = c["transfer"]
            require(isinstance(t, dict) and all(string(t.get(k)) for k in ("via","kept","changed")), cid+" 传递说明缺途径、保留或变化")
            if st=="verified" and any(x in t["via"] for x in ("未知","不明","待查","unknown")):
                warnings.append(cid+" 渠道未知，重新核定传承措辞")
        refs(c.get("refs"), sources, cid)
        other = c.get("counter",[])
        refs(other, sources, cid+" 反证")
        require(st=="open" or c["refs"], cid+" 缺出处")
        require(st!="open" or string(c.get("note")), cid+" 待查项缺原因")
        require(st!="disputed" or other, cid+" 争议缺反方出处")
        require(not set(c["refs"]).intersection(other), cid+" 正反方定位相同")
        require(not other or st=="disputed" or c.get("note"), cid+" 存在反证，需解释处置")
        if st in ("open","disputed"):
            require(cid not in main, cid+" 未决项不可放入事实主线")
        if cid in main:
            roots = [sources[x].get("origin") for x in c["refs"]]
            if not all(roots) or len(set(roots)) < 2:
                warnings.append(cid+" 主线单一底本或独立性未明，核对结论强度")
    warnings.extend("孤立对象 "+n for n in sorted(set(nodes)-used))
    if not data.get("audit"):
        warnings.append("无审查记录，不能推断范围充分")
    return warnings

def read(path):
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    for message in check(data):
        print("复查", message)
    return data

if __name__ == "__main__":
    if len(sys.argv)!=2:
        sys.exit("python check.py lineage.json")
    try:
        d = read(sys.argv[1])
    except (OSError, ValueError) as err:
        sys.exit(str(err))
    print("结构通过，事实仍需复核。对象 %d，记录 %d，来源 %d" % tuple(len(d[x]) for x in ("nodes","claims","sources")))
