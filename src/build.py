import json
D=json.load(open('data.json',encoding='utf8'))
t=open('template.html',encoding='utf8').read()
open('../index.html','w',encoding='utf8').write(t.replace('/*DATA*/',json.dumps(D,ensure_ascii=False,separators=(',',':'))))
open('../data.json','w',encoding='utf8').write(json.dumps(D,ensure_ascii=False,indent=1))
print('built',len(D['videos']),'videos, updated',D['updated'])
