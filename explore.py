from datasets import load_dataset
import json, collections

ds = load_dataset('nyu-mll/multi_nli')
print(ds)
for split in ds:
    d = ds[split]
    print(split, len(d))
    print('genres:', collections.Counter(d['genre']))
    print('labels:', collections.Counter(d['label']))

ex = ds['train'][0]
print(json.dumps(ex, indent=2, default=str)[:2000])
