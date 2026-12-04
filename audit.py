import json
from pathlib import Path

def coverage(rows):
    from pipeline import STYLES
    out={}
    for style in STYLES:
        group=[r for r in rows if r["tradition"]==style]
        n=len(group); dated=sum(r["date_sort_key"] is not None for r in group)
        out[style]=dict(total=n,dated=dated,undated=n-dated,credited=sum(r["artist"]!="Unknown" for r in group),
                        motif_tagged=sum(bool(r["motifs"]) for r in group))
    return out

if __name__=="__main__":
    root=Path(__file__).resolve().parent/"cache"
    print((root/(root/"CURRENT").read_text().strip()/"audit.json").read_text())
