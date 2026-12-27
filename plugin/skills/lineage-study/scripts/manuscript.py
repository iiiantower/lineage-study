"""Write prose before annotation. Run from project root."""
import re,sys,json
from pathlib import Path

def parse(text):
    blocks=re.split(r'\n\s*\n',text.strip())
    if len(blocks)<3 or not blocks[0].startswith('# '):
        raise ValueError('首行 # 标题，空行后为导语，再空行写正文')
    scenes=[]
    for part in blocks[2:]:
        if part.startswith('## '):
            head,_,rest=part.partition('\n')
            scenes.append([head[3:].strip(),[]])
            if not rest:continue
            part=rest
        if not scenes:scenes.append(['',[]])
        scenes[-1][1].append(part.strip())
    if any(not v for _,v in scenes):raise ValueError('空场景')
    return blocks[0][2:].strip(),blocks[1],scenes

if __name__=='__main__':
    from project import write,read,safe,digest
    k=safe(sys.argv[1])
    src=Path('story/drafts',k+'.md')
    title,opener,scenes=parse(src.read_text(encoding='utf-8-sig'))
    dst=Path('story',k+'.json')
    old=read(dst,{})
    if old:
        write('snapshots/'+k+'-'+digest(old)+'.json',old)
    if scenes!=[a[:2] for a in old.get('scenes',[])]:
        old.update(scenes=scenes,sceneClaims=[],uses=[])
    old.update(title=title,opener=opener)
    write(dst,old)
    print('检查分节出处、图片位置、人物素材和主线，再做读者试读。')
