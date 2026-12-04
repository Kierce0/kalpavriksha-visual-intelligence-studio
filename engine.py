"""Shared cosine retrieval, arrangements and cross-tradition experiments."""
import json
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parent
def current():
    base=ROOT/"cache"
    if not (base/"CURRENT").exists():raise RuntimeError("Build the collection with pipeline.py first.")
    return base/(base/"CURRENT").read_text().strip()

def traversal(matrix):
    n=len(matrix); used=np.zeros(n,bool);order=[];i=0
    for _ in range(n):
        order.append(i);used[i]=True
        if len(order)<n:i=int(np.argmax(np.where(used,-np.inf,matrix[i])))
    return order

def experiments(rows,scores,palette):
    labels=np.array([r["tradition"] for r in rows])
    rng=np.random.default_rng(434); pairs=[];overlaps=[]
    for i,r in enumerate(rows):
        valid=np.flatnonzero(labels!=r["tradition"])
        if not len(valid):continue
        near=valid[np.argmax(scores["CLIP"][i,valid])]
        control=int(rng.choice(valid))
        for j,kind in [(int(near),"nearest"),(control,"random")]:
            other=rows[j]
            period=None if r["start"] is None or other["start"] is None else (
                r["start"]<=other["end"] and other["start"]<=r["end"])
            motifs=None if not r["motifs"] or not other["motifs"] else bool(set(r["motifs"])&set(other["motifs"]))
            pairs.append(dict(i=i,j=j,kind=kind,clip=float(scores["CLIP"][i,j]),
                              palette=float(palette[i]@palette[j]),period=period,motifs=motifs))
        k=min(5,len(valid))
        a=valid[np.argsort(-scores["CLIP"][i,valid],kind="stable")[:k]]
        b=valid[np.argsort(-scores["Baseline"][i,valid],kind="stable")[:k]]
        overlaps.append(len(set(a)&set(b))/k)
    summary={}
    for kind in ("nearest","random"):
        g=[p for p in pairs if p["kind"]==kind]
        summary[kind]={}
        for field in ("palette","period","motifs","clip"):
            v=[p[field] for p in g if p[field] is not None]
            summary[kind][field]=dict(mean=float(np.mean(v)) if v else None,n=len(v))
    examples=[];seen=set()
    for p in sorted((p for p in pairs if p["kind"]=="nearest"),key=lambda p:p["clip"],reverse=True):
        if not {p["i"],p["j"]}&seen:
            examples.append(p);seen.update((p["i"],p["j"]))
        if len(examples)==6:break
    return dict(summary=summary,examples=examples,overlap=float(np.mean(overlaps)) if overlaps else None)

def finalize(directory,rows,features,palettes,sample):
    scores={};orders={};neighbors={}
    for name,vec in features.items():
        np.save(directory/f"{name}.npy",vec)
        sim=np.clip(vec@vec.T,-1,1);np.fill_diagonal(sim,1.)
        scores[name]=sim;np.save(directory/f"{name}-cosine.npy",sim)
        orders[name]=traversal(sim)
        neighbors[name]=[]
        for i,row in enumerate(sim):
            ids=np.argsort(-row,kind="stable");ids=ids[ids!=i][:20]
            neighbors[name].append([[int(j),round(float(row[j]),5)] for j in ids])
    rng=np.random.default_rng(434)
    data=dict(rows=rows,orders=orders,raster=list(range(len(rows))),
              shuffles=[rng.permutation(len(rows)).tolist() for _ in range(16)],
              neighbors=neighbors,insights=experiments(rows,scores,palettes),sample=sample)
    (directory/"metadata.json").write_text(json.dumps(rows,ensure_ascii=False))
    (directory/"site/catalog.js").write_text("const ARCHIVE="+json.dumps(data,ensure_ascii=False,separators=(",",":"))+";")

class Engine:
    def __init__(self):
        self.root=current()
        self.data=json.loads((self.root/"site/catalog.js").read_text().removeprefix("const ARCHIVE=")[:-1])
        self.rows=self.data["rows"]
    def order(self,layout,metric,seed=0):
        if layout=="Raster":return self.data["raster"]
        if layout=="Random":return self.data["shuffles"][seed%len(self.data["shuffles"])]
        return self.data["orders"][metric]
    def neighbors(self,i,metric,k=6):return self.data["neighbors"][metric][i][:k]
    def image(self,i):return self.root/"site/previews"/(self.rows[i]["id"]+".jpg")
