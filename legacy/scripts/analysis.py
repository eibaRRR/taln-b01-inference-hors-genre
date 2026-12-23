from datasets import load_dataset
import json, collections, re, statistics

ds = load_dataset('nyu-mll/multi_nli')
LABELS = {0:'entailment',1:'neutral',2:'contradiction'}

print('loaded')
from datasets import load_dataset
import json, collections, re, statistics

ds = load_dataset('nyu-mll/multi_nli')
LABELS = {0:'entailment',1:'neutral',2:'contradiction'}

print('loaded')
for split in ds:
    d = ds[split]
    emptyp = sum(1 for x in d['premise'] if not x.strip())
    emptyh = sum(1 for x in d['hypothesis'] if not x.strip())
    print(split, 'empty premise', emptyp, 'empty hyp', emptyh)
for split in ds:
    d = ds[split]
    emptyp = sum(1 for x in d['premise'] if not x.strip())
    emptyh = sum(1 for x in d['hypothesis'] if not x.strip())
    print(split, 'empty premise', emptyp, 'empty hyp', emptyh)
for split in ['train','validation_matched','validation_mismatched']:
    d = ds[split]
    pl = [len(x.split()) for x in d['premise']]
    hl = [len(x.split()) for x in d['hypothesis']]
    print(split, 'premise words mean/median/min/max', round(statistics.mean(pl),2), statistics.median(pl), min(pl), max(pl))
    print(split, 'hypothesis words mean/median/min/max', round(statistics.mean(hl),2), statistics.median(hl), min(hl), max(hl))
seen=set(); dup=0
for x in ds['train']:
    key=(x['premise'],x['hypothesis'])
    if key in seen: dup+=1
    seen.add(key)
print('train duplicate (premise,hyp) pairs:', dup)

print('\n=== matched label by genre ===')
for g in sorted(set(ds['validation_matched']['genre'])):
    sub=[x for x in ds['validation_matched'] if x['genre']==g]
    print(g, len(sub), collections.Counter(x['label'] for x in sub))

print('\n=== mismatched label by genre ===')
for g in sorted(set(ds['validation_mismatched']['genre'])):
    sub=[x for x in ds['validation_mismatched'] if x['genre']==g]
    print(g, len(sub), collections.Counter(x['label'] for x in sub))
print('\n=== SAMPLES ===')
samples = []
for lab in [0,1,2]:
    for x in ds['validation_matched']:
        if x['label']==lab:
            samples.append(x); break
longest = max(ds['validation_matched'], key=lambda x:len(x['premise']))
samples.append(longest)
ratio = min(ds['validation_matched'], key=lambda x: len(x['hypothesis'].split())/max(1,len(x['premise'].split())))
samples.append(ratio)

for i,x in enumerate(samples,1):
    print(f'\n--- Example {i} (genre={x["genre"]}, label={x["label"]}={LABELS[x["label"]]}) ---')
    print('P:', x['premise'])
    print('H:', x['hypothesis'])
