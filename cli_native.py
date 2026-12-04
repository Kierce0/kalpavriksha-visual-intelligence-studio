"""Native Tk contact sheet. Launch with python cli_native.py."""
import tkinter as tk
from tkinter import ttk
from PIL import Image,ImageTk
from engine import Engine

class Gallery:
    def __init__(self,root):
        self.e=Engine();self.root=root;root.title("Kalpavriksha · Indian folk art archive")
        self.i=0;self.seed=0;self.page=0;self.images=[]
        self.layout=tk.StringVar(value="Raster");self.metric=tk.StringVar(value="CLIP");self.k=tk.IntVar(value=5)
        top=ttk.Frame(root,padding=8);top.pack(fill="x")
        for label,var,values in [("Arrangement",self.layout,["Raster","Random","Similarity"]),("Representation",self.metric,["CLIP","Baseline"]),("Top K",self.k,[3,5,8])]:
            ttk.Label(top,text=label).pack(side="left")
            b=ttk.Combobox(top,textvariable=var,values=values,state="readonly",width=11);b.pack(side="left",padx=3)
            b.bind("<<ComboboxSelected>>",self.reset)
        ttk.Button(top,text="Reshuffle",command=self.shuffle).pack(side="left")
        self.sheet=ttk.Frame(root,padding=5);self.sheet.pack(side="left",anchor="n")
        self.side=ttk.Frame(root,padding=5);self.side.pack(side="left",anchor="n");self.render()
    def reset(self,*args):self.page=0;self.render()
    def shuffle(self):self.seed+=1;self.layout.set("Random");self.reset()
    def pick(self,i):self.i=i;self.render()
    def step(self,d):self.page+=d;self.render()
    def photo(self,i,size):
        with Image.open(self.e.image(i)) as f:
            f.thumbnail(size);p=ImageTk.PhotoImage(f)
        self.images.append(p);return p
    def render(self):
        for frame in [self.sheet,self.side]:
            for w in frame.winfo_children():w.destroy()
        self.images=[];e=self.e;ids=e.order(self.layout.get(),self.metric.get(),self.seed)
        for j,i in enumerate(ids[self.page*12:self.page*12+12]):
            ttk.Button(self.sheet,image=self.photo(i,(100,100)),text=e.rows[i]["id"],compound="top",command=lambda i=i:self.pick(i)).grid(row=j//4,column=j%4)
        for col,(label,d,off) in enumerate([("Previous",-1,self.page==0),("Next",1,(self.page+1)*12>=len(ids))]):
            ttk.Button(self.sheet,text=label,state="disabled" if off else "normal",command=lambda d=d:self.step(d)).grid(row=3,column=col)
        r=e.rows[self.i];ttk.Label(self.side,image=self.photo(self.i,(255,170))).pack()
        for key in ["title","tradition","artist","date_display","id","motifs"]:
            ttk.Label(self.side,text=f'{key.replace("_"," ").title()}: {r[key]}',wraplength=280).pack(anchor="w")
        if r["source_url"]:
            import webbrowser
            ttk.Button(self.side,text="Open source record",command=lambda:webbrowser.open(r["source_url"])).pack(anchor="w")
        ttk.Label(self.side,text="Visually similar").pack(anchor="w",pady=4)
        for j,v in e.neighbors(self.i,self.metric.get(),self.k.get()):
            ttk.Button(self.side,text=f'{e.rows[j]["title"]} · {v:.3f}',command=lambda j=j:self.pick(j)).pack(anchor="w")
if __name__=="__main__":
    root=tk.Tk();Gallery(root);root.mainloop()
