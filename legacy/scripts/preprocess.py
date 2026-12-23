from datasets import load_dataset
import re, json, os

ds = load_dataset('nyu-mll/multi_nli')

def clean_text(s):
    s = s.strip()
    s = re.sub(r'\s+',' ',s)
    s = s.replace(chr(8217),chr(39)).replace(chr(8220),chr(34)).replace(chr(8221),chr(34))
    return s

before = {'chars':0,'words':0,'rows':0}
after = {'chars':0,'words':0,'rows':0}
changed=0
samples=[]
for split in ds:
    for x in ds[split]:
        before['rows']+=1
        before['chars']+=len(x['premise'])+len(x['hypothesis'])
        before['words']+=len(x['premise'].split())+len(x['hypothesis'].split())
        p0,h0=x['premise'],x['hypothesis']
        p1,h1=clean_text(p0),clean_text(h0)
        if p1!=p0 or h1!=h0: changed+=1
        after['rows']+=1
        after['chars']+=len(p1)+len(h1)
        after['words']+=len(p1.split())+len(h1.split())
        if len(samples)<5:
            samples.append((p0,h0,p1,h1))

print('before', before)
print('after', after)
print('rows changed', changed, 'of', before['rows'])
print()
for p0,h0,p1,h1 in samples:
    print('P before:', repr(p0[:120]))
    print('P after :', repr(p1[:120]))
    print('H before:', repr(h0[:120]))
    print('H after :', repr(h1[:120]))
    print()

out='C:/Users/eibar/Documents/TALN PROJET/cleaned'
os.makedirs(out, exist_ok=True)
for split in ['validation_matched','validation_mismatched']:
    rows=[]
    for x in ds[split]:
        rows.append({'pairID':x['pairID'],'genre':x['genre'],'label':x['label'],
                     'premise':clean_text(x['premise']),'hypothesis':clean_text(x['hypothesis'])})
    with open(os.path.join(out, split+'.jsonl'),'w',encoding='utf-8') as f:
        for r in rows:
            f.write(json.dumps(r,ensure_ascii=False)+'\n')
    print('wrote', split, len(rows))
