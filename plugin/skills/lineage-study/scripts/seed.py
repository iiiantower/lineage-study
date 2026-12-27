"""Create a single small editable worksheet. Never overwrite completed work."""
import sys
from project import safe,read,write,require,Path
kind,k=sys.argv[1:]
safe(k)
require(Path('project.json').is_file(),'在项目根目录运行')
if kind=='chapter':
    f=Path('story',k+'.json')
    content=dict(type='chapter',title='',branch='',opener='',scenes=[['',[''],[]]],sceneClaims=[[]],question='',answer='',bridge='',images=[],evidence=[],main=[])
elif kind=='review':
    f=Path('reviews',k+'.json')
    content=dict(hash=read('reviews/acceptance.json')['versions'][k],method='',basis='',test='',finding='',result='fail',repair='')
elif kind=='branch':
    f=Path('packets',k+'.json')
    content=dict(id=k,group='',core=[],main=[],reason='',refs=[],gap='',turn='',cross='',reverse='')
elif kind=='round':
    f=Path('packets',k+'.json')
    content=dict(entry='',origin='',branches=[],found='',comparison='',changed=None,refs=[])
else:
    folder,sections={
      'person':('research/people','当时的处境与选择|训练与工作内容|前辈、同辈、后继者|作品和方法|保留、改变与证据边界|说法ID和反查入口'),
      'work':('research/works','版本与分工|常规做法及限制|图片中能观察什么|作品怎样解决问题|后来的变化|说法ID和异议'),
      'org':('research/organizations','子类型及时间|谁决定什么|角色与人员流动|证据和未知'),
      'brief':('story','这一章的问题和读者能复述的答案|上章留下什么|人物处境与选择|作品细节和配图|分场与证据ID|结尾与下章')}[kind]
    f=Path(folder,k+'.md')
    content='\n\n'.join('## '+s for s in sections.split('|'))+'\n'
require(not f.exists(),'已有文件，请编辑 '+str(f))
write(f,content)
print(f)
