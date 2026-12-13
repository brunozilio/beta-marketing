import json,re,functools,unicodedata
@functools.lru_cache(None)
def words(t):
    d=json.load(open(f"transcripts/{t}.json",encoding="utf-8"))
    return [w for w in d["words"] if w["type"]=="word"]
def norm(s):   # accents folded first, so Portuguese "é"/"à" stay a token (PT shorts: Rickson Amorim)
    return re.sub(r"[^a-z0-9']", "", unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode())
def find(t, phrase, near, win=15, last=False):
    ws=words(t); toks=[norm(x) for x in phrase.split() if norm(x)]
    hits=[]
    for i in range(len(ws)-len(toks)+1):
        if abs(ws[i]["start"]-near)>win: continue
        if all(norm(ws[i+k]["text"])==toks[k] for k in range(len(toks))): hits.append(i)
    if not hits: raise ValueError(f"not found {t} '{phrase}' near {near}")
    h=min(hits,key=lambda i:abs(ws[i]["start"]-near))
    return h+len(toks)-1 if last else h
def span(t, a, b, near_a, near_b=None):
    i=find(t,a,near_a); j=find(t,b,near_b if near_b is not None else near_a+30,win=60,last=True)
    assert j>=i,(t,a,b)
    return i,j
def text(t,i,j): return " ".join(w["text"] for w in words(t)[i:j+1])
