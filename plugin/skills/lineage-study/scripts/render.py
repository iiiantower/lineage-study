"""Write one portable HTML file. Only local trusted template code runs."""
import sys
import json
from pathlib import Path
from check import read
from reader import prepare

if __name__=="__main__":
    if len(sys.argv)!=3:
        sys.exit("python render.py lineage.json output.html")
    try:
        src, dst = map(Path, sys.argv[1:])
        template = Path(__file__).resolve().parent.parent / "assets" / "atlas.html"
        if dst.suffix.lower()!=".html" or dst.resolve() in (src.resolve(),template.resolve()):
            sys.exit("请指定独立 HTML 输出文件")
        source = read(src)
        scope = next((p for p in (src.parent/"scope.json",src.parent/"research"/"scope.json",src.parent.parent/"research"/"scope.json") if p.is_file()),None)
        if scope:
            plan=json.loads(scope.read_text(encoding="utf-8-sig"))
            source.update(scale=plan.get("scale"),powerMode=plan.get("power","off"))
        data = prepare(source)
        data["scale"] = source.get("scale")
        raw = json.dumps(data, ensure_ascii=True, allow_nan=False).replace("<",r"\u003c")
        page = template.read_text(encoding="utf-8").replace("/*LINEAGE_DATA*/null",raw)
        dst.write_text(page, encoding="utf-8")
        print(dst)
    except (ValueError,OSError,KeyError,TypeError,IndexError) as err:
        sys.exit(str(err))

