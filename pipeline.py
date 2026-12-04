"""Generate an immutable cache. Published builds are selected by an atomic pointer."""
import argparse
import hashlib
import json
import re
import tempfile
from pathlib import Path
from urllib.parse import quote, urlparse
import numpy as np
from PIL import Image, ImageDraw, ImageOps
from skimage.feature import hog

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "cache"
STYLES = ["Gond","Kalighat","Kangra","Kerala mural","Madhubani","Mandana","Pichwai","Warli"]
REV = "9c39c42e13b35b49b4d069d95e86bf316d8a2a56"
REPO = "https://github.com/anjalig117/indian_painting_dataset"
MODEL = "openai/clip-vit-base-patch32"

def unit(a):
    a = np.asarray(a, dtype=np.float32)
    return a / np.maximum(1e-12,np.linalg.norm(a,axis=-1,keepdims=True))

def provenance(url):
    return isinstance(url,str) and urlparse(url).scheme in ("https","http") and bool(urlparse(url).netloc)

def dates(meta):
    label=meta.get("date_display","Undated")
    if label=="Undated":return label,None,None,None
    if not provenance(meta.get("date_source")): raise ValueError("A dated work requires date_source")
    if re.fullmatch(r"\d{3,4}",label): lo=hi=int(label)
    elif m:=re.fullmatch(r"(\d{1,2})(?:st|nd|rd|th) century",label,re.I):
        hi=int(m[1])*100;lo=hi-99
    elif m:=re.fullmatch(r"(\d{3,4})\s*[-–]\s*(\d{3,4})",label):
        lo,hi=map(int,m.groups())
    else: raise ValueError(f"Unsupported date {label!r}; use year, year range or century")
    if hi<lo:raise ValueError("Inverted date range")
    return label,(lo+hi)/2,lo,hi

def sample(i):
    rng=np.random.default_rng(i)
    im=Image.new("RGB",(384,384),"#eddfbe");d=ImageDraw.Draw(im)
    palette=["#923e2e","#ac792d","#30382c","#375f68","#925065"]
    for j in range(24):
        x,y=rng.integers(20,360,2);s=int(rng.integers(7,32))
        d.regular_polygon((int(x),int(y),s),3+i%6,rotation=j*11,fill=palette[j%5],outline="#38291e")
    return im

def collect(folder):
    if folder is None:return [(s,f"sample/{s}/{i:03d}",None) for s in STYLES for i in range(12)]
    if not folder.is_dir():raise FileNotFoundError(folder)
    entries=[]
    for p in sorted(folder.rglob("*"),key=lambda p:p.as_posix().casefold()):
        if p.suffix.lower() not in (".jpg",".png",".jpeg",".webp",".bmp",".jfif",".gif",".ppm",".jpg_large",""):continue
        for parent in p.parents:
            if parent==folder.parent:break
            style=next((s for s in STYLES if parent.name.lower()==s.lower() or
                        parent.name.lower().startswith(s.lower()+" ")),None)
            if style:
                entries.append((style,(Path(parent.name)/p.relative_to(parent)).as_posix(),p));break
    if not entries:raise ValueError("No supported images found under tradition folders")
    return sorted(entries,key=lambda r:(STYLES.index(r[0]),r[1]))

def describe(im):
    rgb=np.asarray(im.resize((96,96),Image.Resampling.BILINEAR))
    hist=np.histogramdd(rgb.reshape(-1,3),bins=4,range=((0,256),)*3)[0].ravel()
    edges=hog(rgb,orientations=9,pixels_per_cell=(12,12),cells_per_block=(2,2),channel_axis=-1)
    return unit(hist),unit(np.r_[unit(hist),unit(edges)])

def build(args,tmp):
    import torch
    from transformers import CLIPImageProcessor,CLIPVisionModelWithProjection
    from engine import finalize
    from audit import coverage
    entries=collect(args.images)
    annotations=json.loads(args.metadata.read_text()) if args.metadata else {}
    unmatched=set(annotations)-{name for _,name,_ in entries}
    if unmatched:raise ValueError(f"Unmatched metadata paths: {sorted(unmatched)[:3]}")
    site=tmp/"site"; previews=site/"previews";previews.mkdir(parents=True)
    source=args.clip_model
    device="cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
    processor=CLIPImageProcessor.from_pretrained(source)
    model=CLIPVisionModelWithProjection.from_pretrained(source).eval().to(device)
    tiles=[];base=[];colors=[];rows=[];clip=[];batch=[];skipped=[]
    def encode():
        with torch.inference_mode():
            x=processor(images=batch,return_tensors="pt").pixel_values.to(device)
            clip.extend(unit(model(pixel_values=x).image_embeds.cpu().numpy()))
        batch.clear()
    for index,(style,key,path) in enumerate(entries):
        try:
            if path:
                with Image.open(path) as src: im=ImageOps.exif_transpose(src).convert("RGB")
            else: im=sample(index)
        except (OSError,ValueError,Image.DecompressionBombError) as exc:
            skipped.append([key,str(exc)]);continue
        i=len(rows); art=f"art_{i+1:04}"; meta=annotations.get(key,{})
        date,sort,lo,hi=dates(meta)
        influence=meta.get("documented_influences",[])
        for edge in influence:
            if not provenance(edge.get("citation")) or not edge.get("target_path") or not edge.get("note"):
                raise ValueError(f"Influence needs a target_path, note and scholarly citation: {key}")
        url=meta.get("source_url",f"{REPO}/blob/{REV}/{quote(key)}" if path else "")
        row=dict(id=art,path=key,tradition=style,title=meta.get("title") or
                 (f"{style} · study {i+1:04}" if path else f"Sample pattern {i+1:03}"),
                 artist=meta.get("artist") or "Unknown",date_display=date,date_sort_key=sort,
                 start=lo,end=hi,date_source=meta.get("date_source",""),source_url=url,
                 motifs=meta.get("motifs",[]),documented_influences=influence)
        if url and not provenance(url):raise ValueError(f"Invalid source URL: {key}")
        rows.append(row)
        im.thumbnail((1024,1024),Image.Resampling.LANCZOS)
        im.save(previews/f"{art}.jpg",quality=84,optimize=True)
        tile=ImageOps.fit(im,(64,64),method=Image.Resampling.LANCZOS);tiles.append(tile)
        c,b=describe(im);colors.append(c);base.append(b);batch.append(im)
        if len(batch)==args.batch: encode()
        if (i+1)%256==0:print(f"Processed {i+1} images",flush=True)
    if batch:encode()
    if not rows:raise ValueError("All images failed decoding")
    path_ids={r["path"]:r["id"] for r in rows}
    for row in rows:
        for edge in row["documented_influences"]:edge["target"]=path_ids[edge["target_path"]]
    atlas=Image.new("RGB",(64*48,64*((len(rows)+47)//48)))
    for i,tile in enumerate(tiles):atlas.paste(tile,((i%48)*64,(i//48)*64))
    atlas.save(site/"canopy.jpg",quality=89)
    (tmp/"audit.json").write_text(json.dumps(dict(coverage=coverage(rows),skipped=skipped),indent=2))
    finalize(tmp,rows,dict(CLIP=np.stack(clip),Baseline=np.stack(base)),np.stack(colors),args.images is None)
    import shutil
    shutil.copytree(ROOT/"web",site,dirs_exist_ok=True)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--images",type=Path,help="Dataset directory. Omit for a labelled 96-pattern sample.")
    p.add_argument("--metadata",type=Path,help="JSON object keyed by source-relative image path")
    p.add_argument("--clip-model",default=MODEL,help="CLIP checkpoint name or local directory")
    p.add_argument("--batch",type=int,default=16)
    a=p.parse_args()
    if a.batch<1:p.error("Batch size must be positive")
    CACHE.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=CACHE) as d:
        tmp=Path(d)/"build";tmp.mkdir();build(a,tmp)
        from uuid import uuid4
        name="collection-"+uuid4().hex[:12];tmp.rename(CACHE/name)
        pointer=Path(d)/"current";pointer.write_text(name);pointer.replace(CACHE/"CURRENT")
    print(f"Ready: {CACHE/name}")
if __name__=="__main__":main()
