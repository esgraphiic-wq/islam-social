import json,sys
sys.path.insert(0,'.')
from data import DATA
t=open('template.html',encoding='utf8').read()
open('../index.html','w',encoding='utf8').write(t.replace('/*DATA*/',json.dumps(DATA,ensure_ascii=False,separators=(',',':'))))
open('../data.json','w',encoding='utf8').write(json.dumps(DATA,ensure_ascii=False,indent=1))
