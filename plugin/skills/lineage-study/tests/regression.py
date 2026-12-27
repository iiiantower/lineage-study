"""Entirely synthetic. No historical assertions or network requests."""
import json,tempfile,subprocess,sys,os
from pathlib import Path
from PIL import Image
sys.dont_write_bytecode=True
scripts=Path(__file__).resolve().parents[1]/'scripts'
sys.path.insert(0,str(scripts))
from project import read,write
def run(*args,code=0,script='project.py'):
    r=subprocess.run([sys.executable,'-B',str(scripts/script),*args],capture_output=True,encoding='utf8',env=dict(os.environ,PYTHONIOENCODING='utf8'))
    assert r.returncode==code,(args,r.returncode,r.stdout[:300],r.stderr)
    return r.stdout
def synthetic():
    run('init','--topic','虚构折纸工坊 · 测试数据')
    run('add','T-test','--brief','检查断点恢复','--priority','0')
    write('research/decisions.md','虚构案例。只核对折法变化。')
    run('complete','T-test','--files','research/decisions.md','--brief','测试结果')
    data=read('research/lineage.json')
    data.update(nodes=[dict(id=k,name=n,kind=t,extra=dict(group='g')) for k,n,t in [('p','纸匠甲','person'),('q','纸匠乙','person'),('w','纸鹤','work')]],
        claims=[dict(id=k,**{'from':a},to=b,text=text,verb=v,refs=['s','t'],note='仅作测试',year=y,status='verified') for k,a,b,text,v,y in [('c','p','q','甲向乙示范折法','示范',2001),('d','q','w','乙折出纸鹤','制作',2002)]],
        sources=[dict(id=k,title='测试记录'+k,locator='第一页',origin=k) for k in ['s','t']],main=['c','d'],key={'p':'演示折法'})
    data.setdefault('extra',{})['design']=dict(rationale='合成测试',references=[dict(url='https://'+x+'.example.org',authority='模拟',lesson='测试') for x in ('a','b')])
    write('research/lineage.json',data)
    write('research/coverage.json',[dict(id='b',group='g',core=['p','q','w'],refs=['s'],main=['c','d'],reason='唯一支系',gap='限测试',turn='折法',cross='无其他支系',reverse='s')])
    write('research/scope.json',dict(scale='S1',entry='纸鹤',question='怎折',purpose='溯源',boundary='单件',power='off',powerReason='无机会问题',candidates=[dict(name='纸鹤',kind='work',state='in',id='w',ref='s',reason='样本')]))
    for k in ['s','t']:
        write('round.json',dict(entry=k,origin=k,found='甲乙',comparison='一致',changed=False,branches=['b'],refs=[k]))
        run('round.json',script='record.py')
    for key in ['people/p','people/q','works/w']:
        write('research/'+key+'.md','演示折法见 c 和 d。')
    for key in ['cast','outline','continuity','middle']:
        write('story/'+key+'.md','甲教乙制作纸鹤。')
    Image.new('RGB',(80,80),'#8794a6').save('images/w.png')
    write('images/manifest.json',dict(w=dict(search='测试',file='images/w.png',rights='自制',caption='色样',credit='https://example.org'),p=dict(search='无',reason='虚构'),q=dict(search='无',reason='虚构')))
    run('audit',code=2)
    assert 'image-p' in read('reviews/acceptance.json')['queue']
    images=read('images/manifest.json')
    for person in ['p','q']:
        images[person].update(attempts=[dict(origin=o,query=person,result='虚构无肖像') for o in ('test-1','test-2')],next='测试对象无真人')
    write('images/manifest.json',images)
    order=['prologue','middle','epilogue']
    write('story/order.json',order)
    for key in order:
        write('story/'+key+'.json',dict(title=key,type=key,branch='g' if key=='middle' else '',opener='纸鹤从哪里来？',bridge='下一页',question='谁教的？',answer='甲',scenes=[['折痕',['甲示范，乙折鹤。']]],sceneClaims=[['c','d']],main=['c','d'],evidence=['c','d'],images=[['w','色样']]))
    run('audit',code=2)
    q=read('reviews/acceptance.json')['queue']
    assert {'bio-p','editor-options','intro-plan','backbone'}<=q.keys()
    profiles={n:dict(rank=rank,public='纸匠'+n+'学折纸',role='折纸',refs=['s'],formation='学徒',choice='教折法',action='示范',card='纸匠',early='入门',habits='折纸',change='转教',contrast='教与学',voice='口述',materials=[dict(id='one',event='示范折法',sourceType='模拟',limit='限测试',refs=['s'])]) for n,rank in [('p','A'),('q','B')]}
    profiles['q']['materials'][0]['omit']='本章聚焦甲'
    write('research/portraits.json',profiles)
    c=read('story/middle.json')
    c['uses']=[dict(person='p',material='one',scene=0,excerpt='甲示范',purpose='介绍甲')]
    write('story/middle.json',c)
    planning={k:k for k in 'history generations comparison surprises forks choices question decision'.split()}
    planning.update(proposals=[dict(axis=x,outline=x,gain='模拟优点',loss='模拟缺点') for x in ['history','people','theme']],discoveries=dict(first=dict(change='折法',hook='谁教',alternative='独立',claims=['c'])),parts=[dict(title='折法',question='谁教',transition='后记',stories=['first'],chapters=['middle'])])
    write('story/planning/development.json',planning)
    write('story/planning/prologue.json',dict(short='甲乙',stages='折纸',cast='纸匠'))
    run('audit',code=2)
    def readers(k):
        key='blind-'+k
        for slot in 'AB':
            name='blind-'+slot+'-'+k
            rec=dict(hash=read('reviews/acceptance.json')['versions'][name],method='independent-agent',fork='none',agent='fixture-'+slot,author='fixture-author',basis='测试',finding='测试',test='测试'+slot,confusion='模拟批注',result='pass')
            if slot=='B':
                write('test.json',dict(rec,agent='fixture-A'))
                run('review',name,'--source','test.json',code=1)
            write('test.json',rec)
            run('review',name,'--source','test.json')
    for k,h in read('reviews/acceptance.json')['versions'].items():
        if k.startswith('blind-'):continue
        if k.startswith('listen-'):
            readers(k[7:])
            h=read('reviews/acceptance.json')['versions'][k]
        review=dict(hash=h,basis='合成输入',method='自动化测试',finding='测试专用',test='比对',result='pass')
        if k=='editor-recall':
            write('test.json',review)
            run('review',k,'--source','test.json',code=1)
            run('packet',k)
            assert set(read('packets/editor-recall.json'))=={'hash','id','opener','body','bridge'}
        review.update({key:'模拟核对' for key in 'centralQuestion reverseOutline deletion recall orderTest deletionTest rejected timeline tree curiosity mismatch recognition omission'.split()})
        if k=='listen-middle':
            write('test.json',dict(review,result='fail',repair='重写开场'))
            run('review',k,'--source','test.json')
            assert '重写开场' in read('reviews/acceptance.json')['queue'][k]['title']
            review.update(reader='模拟外行',turningPoint='折纸',confusion='甲乙',edit='重写')
            write('test.json',review)
            run('review',k,'--source','test.json',code=1)
            c['opener']='纸匠为什么折鹤？'
            write('story/middle.json',c)
            run('status')
            assert {'blind-A-middle','blind-B-middle'}<=read('reviews/acceptance.json')['queue'].keys()
            readers('middle')
            review['hash']=read('reviews/acceptance.json')['versions'][k]
        if k.startswith('listen-'):
            review.update(reader='测试',turningPoint='折纸',confusion='甲乙',edit='重写')
        review['hash']=read('reviews/acceptance.json')['versions'][k]
        write('test.json',review)
        run('review',k,'--source','test.json')
    for key in read('reviews/acceptance.json')['queue']:
        assert key in ('facts-middle','editor-recall','editor-use','review-book','review-ui'),key
        review.update(hash=read('reviews/acceptance.json')['versions'][key])
        write('test.json',review)
        run('review',key,'--source','test.json')
    run('audit')
    run('release')
    assert 'data:image/png' in Path('outputs/lineage.html').read_text(encoding='utf8')
    assert read('outputs/lineage.json')['nodes'][0]['extra']['profile']['chapters']==[1]
    c['uses'][0]['excerpt']='不存在的句子'
    write('story/middle.json',c)
    run('release',code=1)
    assert 'usage-middle' in read('reviews/acceptance.json')['queue']
    data['claims'][0]['text']='甲重新示范'
    write('research/lineage.json',data)
    run('release',code=1)
    assert {'reverse','facts-middle','review-ui','review-proof'}<=read('reviews/acceptance.json')['queue'].keys()
    assert read('outputs/last-build.json')['stale']
    print('synthetic pass, failed review, release, stale, restart OK')
def negative(source):
    run('init','--topic','negative','--source',str(source))
    run('release',code=1)
    q=read('reviews/acceptance.json')['queue']
    assert {'no-images','coverage','prologue','tree-ch000','reverse'}<=q.keys()
    assert len([x for x in q if x.startswith('missing-work-')])>=7
    print('negative case blocked OK')
if __name__=='__main__':
    src=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).with_name('negative.json')
    root=Path.cwd()
    for f in [lambda:negative(src),synthetic]:
        with tempfile.TemporaryDirectory(dir=root) as temp:
            os.chdir(temp)
            try:f()
            finally:os.chdir(root)


