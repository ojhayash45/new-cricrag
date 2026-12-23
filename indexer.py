import hashlib, json, re, subprocess
from pathlib import Path
import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

formats = ['ODI','T20','Test']
tok = Tokenizer.from_file('models/tokenizer.json')
tok.enable_padding()
tok.enable_truncation(max_length=512)
opts = ort.SessionOptions()
opts.intra_op_num_threads = 4
model = ort.InferenceSession('models/embed.onnx', opts, providers=['CPUExecutionProvider'])

def embed(lines):
    batch = tok.encode_batch(lines)
    attrs = dict(input_ids='ids',attention_mask='attention_mask',token_type_ids='type_ids')
    inputs = {x.name:np.array([getattr(t,attrs[x.name]) for t in batch],dtype=np.int64) for x in model.get_inputs()}
    v = model.run(None,inputs)[0][:,0,:]
    return v / np.linalg.norm(v,axis=1,keepdims=True)

def extract(fmt):
    pages = subprocess.check_output(['pdftotext','-raw','-enc','UTF-8','data/'+fmt+'.pdf','-']).decode().split('\f')
    rows = []
    law = section = title = ''
    for p,page in enumerate(pages[3:],4):
        for line in page.splitlines():
            line = ' '.join(line.split())
            if not line or line.startswith("ICC MEN") or line == str(p):
                continue
            a = re.match(r'APPENDIX ([A-Z])\b',line)
            h = re.match(r'^(\d{1,2})\.? ([A-Z][A-Z -]+)',line)
            new = False
            if a:
                law = section = 'Appendix '+a[1]
                title = line[:65]
                new = True
            elif not law.startswith('Appendix') and h and int(h[1])==int(law or 0)+1:
                law = section = h[1]
                title = line
                new = True
            m = re.match(r'(\d+(?:\.\d+)+)\.?(?:\s+|$)',line)
            if m and not law.startswith("Appendix") and m[1]==str(int(law or 0)+1)+".1":
                law = m[1].split(".")[0]
                title = "Clause "+law
            if m and (law.startswith('Appendix') or m[1].split('.')[0]==law):
                section = m[1]
                new = True
            if not law:
                continue
            if new or not rows or len(rows[-1]['text'])+len(line)>1150 or (law.startswith('Appendix') and rows[-1]['page']!=p):
                rows.append(dict(law=law,section=section,page=p,end=p,text='',title=title))
            r = rows[-1]
            r['text'] = (r['text']+' '+line).strip()
            r['end'] = p
    print(fmt,len(rows),'missing',set(map(str,range(1,43)))-{r['law'] for r in rows},flush=True)
    return rows

def index(fmt):
    key = hashlib.sha256(b''.join(Path(f).read_bytes() for f in ['indexer.py','data/'+fmt+'.pdf','models/embed.onnx','models/tokenizer.json'])).hexdigest()
    path = Path('data/'+fmt+'.npz')
    if path.exists():
        with np.load(path) as z:
            if str(z['key'])==key:
                return json.loads(str(z['rows'])),z['vectors']
    rows = extract(fmt)
    texts = [r['title']+' '+r['text'] for r in rows]
    order = sorted(range(len(rows)),key=lambda i:len(texts[i]))
    v = np.vstack([embed([texts[j] for j in order[i:i+12]]) for i in range(0,len(order),12)])[np.argsort(order)]
    np.savez(path,key=key,rows=json.dumps(rows),vectors=v)
    return rows,v

if __name__=='__main__':
    for fmt in formats:
        index(fmt)
        print(fmt,'ready',flush=True)



