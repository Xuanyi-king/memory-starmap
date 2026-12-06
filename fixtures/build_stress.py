"""500 节点/800 边压力夹具；明示合成，不代表学习成果。"""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from graph_core import blank_workspace,atomic_json,validate_workspace
w=blank_workspace('stress-500');w['title']='500 实体压力夹具';w['demo']=True
w['sources']=[{'id':'src-stress','title':'合成压力数据','kind':'model_synthesis','verification':'unverified'}]
for i in range(500):
    w['nodes'].append({'id':f'n-{i}','type':'concept','title':f'压力实体 {i}','domain':f'stress.domain-{i%10}','summary':'仅用于渲染与可达性测试，不是知识断言。','blocks':[],'source_refs':['src-stress'],'status':'active'})
for i in range(800):
    w['edges'].append({'id':f'e-{i}','from':f'n-{i%500}','to':f'n-{(i*7+13+(i//500)*37)%500}','type':'explains','predicate':'用于压力测试','reason':'合成关系','status':'confirmed','source_refs':['src-stress']})
w['revision']=1
validate_workspace(w);atomic_json(ROOT/'fixtures'/'stress-500.json',w)
print('500 nodes / 800 edges validated')
