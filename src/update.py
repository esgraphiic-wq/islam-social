#!/usr/bin/env python3
"""تحديث يومي لبيانات الداشبورد من نتائج Metricool الخام.
الاستخدام: python3 update.py <مجلد>   والمجلد فيه أي من:
  ig.json fb.json tk.json  = رد getAnalyticsDataByMetrics زي ما هو ({"rows":[...]})
     ig: IGRE02,IGRE03,IGRE06,IGRE07,IGRE10,IGRE11,IGRE21,IGRE23,IGRE24,IGRE30
     fb: FBRE02,FBRE05,FBRE06,FBRE08,FBRE10,FBRE13
     tk: TKPO02,TKPO03,TKPO05,TKPO06,TKPO07,TKPO08,TKPO09,TKPO10,TKPO11,TKPO15
  yt.json      = {"<videoId>": views, ...}  (اختياري؛ القيمة ممكن [views, true] لو متقرّبة)
  meta.json    = {"now":"YYYY-MM-DD HH:MM","follow":{"ig":1,"fb":13,"tk":21,"yt":33},
                  "scheduled":[["YYYY-MM-DD HH:MM","العنوان","المنصات"]],"drafts":[["YYYY-MM-DD HH:MM","العنوان"]]}
كل الملفات اختيارية ما عدا meta.json. اللي مش موجود بيفضل زي ما هو."""
import json,sys,os,re
here=os.path.dirname(os.path.abspath(__file__)); src=sys.argv[1]
D=json.load(open(os.path.join(here,'data.json'),encoding='utf8')); V=D['videos']
def load(n):
    p=os.path.join(src,n)
    return json.load(open(p,encoding='utf8')) if os.path.exists(p) else None
num=lambda x:0 if x in(None,'') else float(x)
def key(k,u):
    u=(u or '').split('?')[0].rstrip('/')
    return u.split('/')[-1]
def clean(t):
    t=(t or '').strip().split('\n')[0]
    t=re.sub(r'#\S+','',t); t=re.sub(r'[^\w\s؀-ۿ؟،:.!-]','',t)
    return re.sub(r'\s+',' ',t).strip()[:60]
def dt(s):
    s=str(s); return f"{s[0:4]}-{s[4:6]}-{s[6:8]} {s[8:10]}:{s[10:12]}" if len(s)>=12 else s
idx={}
for v in V:
    for k in('ig','fb','tk','yt'):
        if v.get(k) and v[k].get('u'): idx[(k,key(k,v[k]['u']))]=v
rep={'updated':0,'new':[],'attached':[]}
def put(k,url,when_utc,text,vals,dur=None):
    kk=(k,key(k,url)); v=idx.get(kk)
    if not v:
        t=clean(text); day=dt(when_utc)[:10]
        v=next((x for x in V if t and clean(x.get('caption') or x['t'])[:18]==t[:18] and abs((int(x['d'][8:10])-int(day[8:10])))<=2 and x['d'][:7]==day[:7] and not x.get(k)),None)
        if v: rep['attached'].append(f"{k}: {v['t']}")
        else:
            # Metricool بيرجّع الوقت UTC؛ القاهرة +2
            h=int(dt(when_utc)[11:13])+2; d=dt(when_utc)
            v={"id":"n"+d[:10].replace('-','')+k+str(len(V)),"t":t or "فيديو جديد","d":f"{d[:10]} {h%24:02d}:{d[14:16]}","type":"غير مصنّف","line":"","dur":int(dur or 0),"hook":t,"hookType":"غير مصنّف","nothumb":True,"caption":text,"ig":None,"fb":None,"tk":None,"yt":None}
            V.insert(0,v); rep['new'].append(f"{k}: {t}")
        idx[kk]=v
    old=v.get(k) or {}
    v[k]={"v":0,"l":0,"c":0,"s":0,"aw":None,"r":None,"skip":None,"approx":False,"note":None,**old,**vals,"u":url.split('?')[0]}
    rep['updated']+=1
r=load('ig.json')
for x in (r or {}).get('rows',[]):
    put('ig',x[2],x[0],x[1],{"c":int(num(x[3])),"l":int(num(x[4])),"r":int(num(x[5])),"s":int(num(x[6])),"v":int(num(x[7])),"aw":round(num(x[8]),1) if x[8] is not None else None,"skip":round(num(x[9]),1) if x[9] is not None else None})
r=load('fb.json')
for x in (r or {}).get('rows',[]):
    put('fb',x[2],x[0],x[1],{"l":int(num(x[3])),"v":int(num(x[4])),"aw":num(x[5]) if x[5] is not None else None})
r=load('tk.json')
for x in (r or {}).get('rows',[]):
    put('tk',x[1],x[0],x[2],{"v":int(num(x[4])),"l":int(num(x[5])),"c":int(num(x[6])),"s":int(num(x[7])),"r":int(num(x[8])),"aw":num(x[9]) if x[9] is not None else None},dur=x[3])
r=load('yt.json')
for vid,val in (r or {}).items():
    ap=False
    if isinstance(val,list): val,ap=val[0],bool(val[1])
    v=idx.get(('yt',vid))
    if v: v['yt'].update({"v":int(val),"approx":ap}); rep['updated']+=1
    else: rep['new'].append('yt بدون مطابقة: '+vid)
V.sort(key=lambda v:v['d'],reverse=True)
M=load('meta.json') or {}
if 'follow' in M:
    for k,n in M['follow'].items():
        if n is not None: D['follow'][k]['to']=int(n)
    day=M['now'][:10]; row={"d":day,**{k:D['follow'][k]['to'] for k in('ig','fb','tk','yt')}}
    D['followHist']=[h for h in D['followHist'] if h['d']!=day]+[row]; D['followHist'].sort(key=lambda h:h['d'])
if 'scheduled' in M: D['scheduled']=M['scheduled']
if 'drafts' in M: D['drafts']=M['drafts']
if 'now' in M: D['updated']=M['now']
json.dump(D,open(os.path.join(here,'data.json'),'w',encoding='utf8'),ensure_ascii=False,indent=1)
print(json.dumps(rep,ensure_ascii=False,indent=1)); print('videos',len(V),'total views',sum((v[k]['v'] if v.get(k) else 0) for v in V for k in('ig','fb','tk','yt')))
