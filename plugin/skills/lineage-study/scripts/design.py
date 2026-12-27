"""Constrained art direction for offline publications."""
import re
from check import require
def design(src):
    extra=src.get('extra',{})
    opts=extra.get('design',{})
    name=src['scope']+' '+extra.get('title','')
    style=opts.get('style') or next((v for pattern,v in [
        ('服装|时装|衣服|织物|fashion','atelier'),('灯具|照明|建筑|工业|机械|工程|技术|钢索灯|architecture','studio'),('植物|生态|自然|地理|botany','field')] if re.search(pattern,name,re.I)),'archive')
    presets={
     'atelier':['#f6f0e8','#fffdf8','#322824','#853e36','serif',19,'column','wash','read'],
     'studio':['#edf1f4','#ffffff','#152636','#185779','sans',17,'aside','draft','trace'],
     'field':['#eff2e6','#fffef7','#21382b','#316242','serif',18,'aside','wash','trace'],
     'archive':['#f5f3ee','#ffffff','#292b2b','#385550','sans',18,'column','line','read']}
    require(style in presets,'未知设计起点')
    out=dict(zip('paper sheet ink accent font size layout drawing interaction'.split(),presets[style]))
    out.update({k:opts[k] for k in out if k in opts})
    for k,values in dict(font=['serif','sans','rounded'],layout=['column','aside'],drawing=['wash','draft','line'],interaction=['read','trace']).items():
        require(out[k] in values,'无效设计选项 '+k)
    require(type(out['size'])==int and 16<=out['size']<=22,'正文字号须为 16–22')
    def lum(c):
        require(re.fullmatch('#[0-9A-Fa-f]{6}',c),'使用六位色值')
        rgb=[int(c[i:i+2],16)/255 for i in [1,3,5]]
        return sum(w*(u/12.92 if u<=.04045 else ((u+.055)/1.055)**2.4) for u,w in zip(rgb,[.2126,.7152,.0722]))
    for bg in ('paper','sheet'):
        for fg in ('ink','accent'):
            require(lum(out[bg])>.6 and (lum(out[bg])+.05)/(lum(out[fg])+.05)>=4.5,'使用明亮底色并保证正文与强调色对比度')
    for c in extra.get('chapters',[]):
        for g in c.get('diagrams',[]):
            kind=g.get('kind')
            require(kind in ('lineage','fork','merge','space','process','compare','time'),'图例类型无效')
            require(0<=g['scene']<len(c['scenes']) and g.get('caption') and g.get('title'),'检查配图位置和说明')
            require(2<=len(g['items'])<=8 and all(isinstance(t,str) and 0<len(t)<=16 for t in g['items']),'图示需 2–8 个简短标签')
            require(kind not in ('fork','merge') or len(g['items'])>=3,'分叉和汇合至少三项')
            if g.get('claims'):
                require(set(g['claims'])<=set(c.get('evidence',[])),'图示证据须在本章')
    out['style']=style
    return out
