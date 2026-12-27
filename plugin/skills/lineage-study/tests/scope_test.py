from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from scope import audit
from project import fields
d=dict(nodes=[dict(id='p',kind='person')],claims=[],sources=[dict(id=k,origin=k) for k in 'ab'])
s=dict(scale='S1',purpose='bio',entry='p',question='why',boundary='test',power='off',powerReason='no roster',candidates=[dict(kind='person',name='p',state='in',id='p',reason='test',ref='a')])
b=[dict(id=i,core=['p']) for i in 'xy']
r=[]
def run():
 issues=[]
 audit(s,d,b,r,lambda key,*args:issues.append(key),fields)
 return set(issues)
assert not run()
s.update(scale='S2')
assert 'frontier' in run()
s.update(scale='S4')
assert {'field','scope-map','saturation'}<=run()
s.update(periods='early late',roles='roles',languages='languages',regions='regions')
for i,k in zip('xy','ab'):
 s['candidates'].append(dict(kind='branch',name=i,state='in',id=i,reason='external',ref=k))
 r.append(dict(branches=[i],challenge='alternative',newCore=0,newBranch=0,holdout=i=='y'))
assert not run()
s['candidates'].append(dict(name='unseen',kind='work',state='open'))
assert 'candidate-3' in run()
r[0]['newCore']=1
s.update(scale='S5',power='on')
assert {'saturation','volumes','scope-power'}<=run()
print('S1-S5 checks OK')
