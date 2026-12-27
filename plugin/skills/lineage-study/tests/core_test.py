from pathlib import Path
import sys,json,copy
s=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(s/'scripts'))
from power import power, report
from core_metrics import pairs
d=json.loads((s.parent/'lineage-power/feature.json').read_text(encoding='utf8'))
def calc(d):return power(d)[0]['core']
def bad(d):
 try:report(d,power(d))
 except ValueError:return
 raise AssertionError('bad input accepted')
assert pairs([{'a':1},{'b':1}])==[0,0]
assert pairs([{'a':.5,'b':.5},{'a':1}])==[.5,.5]
assert pairs([{'a':.5},{'a':1}])==[.5,1]
assert pairs([{},{}])==[0,1] and pairs([{}]) is None
c=calc(d)
assert abs(c['same'][0]-1/9)<1e-10 and c['fresh'][0]==2/3 and c['shared']==[.2,.2]
assert len(report(d,power(d))['points'])==2
for k,v in [('brief','字'*301),('points',[]),('window','missing')]:
 t=copy.deepcopy(d);t['extra']['powerArticle'][k]=v;bad(t)
t=copy.deepcopy(d);w=t['extra']['power'][0];w['sampling']='sample';assert calc(t)['fresh'] is None
w['rows'][0]['weight']=2;assert calc(t)['same'] is None
w['rows'][0]['year']=2000;bad(t)
t=copy.deepcopy(d);r=t['extra']['power'][0]['rows'][0]
r['paths'][0].update(ids=['a',None,None],proof=[None,None],gap='missing');bad(t)
r['paths'][0]['ids'][0]=None
assert calc(t)['shared'] is None and calc(t)['fresh'] is None
print('core, article and missing-data tests OK')
import subprocess, tempfile
with tempfile.TemporaryDirectory(dir=Path.cwd()) as tmp:
 root=Path(tmp)
 def run(*args,ok=True):
    r=subprocess.run([sys.executable,'-B',str(s/'scripts/project.py'),'--root',tmp,*args],capture_output=True)
    assert (r.returncode==0)==ok,r.stderr
 def read(f):return json.loads((root/f).read_text(encoding='utf8'))
 run('init','--topic','test','--source',str(s.parent/'lineage-power/feature.json'))
 plan=root/'research/scope.json'
 for scale in ('S1','S2','S3','S4','S5'):
    plan.write_text(json.dumps(dict(scale=scale,entry='test',question='test',purpose='test',boundary='test')),encoding='utf8')
    run('status')
    q=read('reviews/acceptance.json')['queue']
    assert not any(k.startswith(('power-','analysis-','scope-power')) for k in q)
    assert {'prologue','review-book','editor-structure'}<=q.keys()
    if scale in ('S4','S5'):assert {'pyramid','review-pyramid'}<=q.keys()
 plan.write_text(json.dumps(dict(scale='S5',power='on',powerReason='explicit request',entry='test',question='test',purpose='test',boundary='test')),encoding='utf8')
 run('status')
 a=read('reviews/acceptance.json')
 assert {'power-plan','power-critic','power-reader','power-editor'}<=a['queue'].keys()
 for role in ('reader','critic','editor','plan'):run('packet','power-'+role)
 assert 'raw' not in read('packets/power-reader.json') and 'raw' in read('packets/power-critic.json')
 run('release',ok=False)
 print('packets and release block OK')

