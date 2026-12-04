"""Gradio gallery with session-local selection and seeded arrangements."""
import gradio as gr
from engine import Engine

def make_app():
    e=Engine()
    def render(i,layout,metric,seed,page,k):
        ids=e.order(layout,metric,int(seed));page=max(0,min(int(page),(len(ids)-1)//24))
        shown=ids[page*24:page*24+24];i=int(i)
        gallery=[(str(e.image(j)),e.rows[j]["title"]) for j in shown]
        matches=e.neighbors(i,metric,int(k))
        return gallery,e.rows[i],[(str(e.image(j)),f'{e.rows[j]["id"]} · {v:.3f}') for j,v in matches],shown,[j for j,_ in matches],str(e.image(i))
    with gr.Blocks(title="Kalpavriksha") as app:
        gr.Markdown("# Kalpavriksha\nIndian folk art archive")
        selected=gr.State(0);seed=gr.State(0);visible=gr.State([]);hits=gr.State([])
        with gr.Row():
            layout=gr.Radio(["Raster","Random","Similarity"],value="Raster",label="Arrangement")
            metric=gr.Radio(["CLIP","Baseline"],value="CLIP",label="Representation")
            shuffle=gr.Button("Reshuffle")
            page=gr.Slider(1,max(2,(len(e.rows)+23)//24),value=1,step=1,label="Page")
            k=gr.Slider(1,15,value=6,step=1,label="Neighbours")
        grid=gr.Gallery(label="Artwork grid",columns=6,allow_preview=False)
        with gr.Row():
            preview=gr.Image(label="Selected artwork")
            details=gr.JSON(label="Catalogue record")
        nearest=gr.Gallery(label="Visually similar",columns=6,allow_preview=False)
        inputs=[selected,layout,metric,seed,page,k];outputs=[grid,details,nearest,visible,hits,preview]
        def update(i,l,m,s,p,k):return render(i,l,m,s,p-1,k)
        gr.on([app.load,layout.change,metric.change,page.change,k.change],update,inputs,outputs)
        def select(ids,evt:gr.SelectData):return ids[int(evt.index)]
        for gallery,ids in [(grid,visible),(nearest,hits)]:
            gallery.select(select,[ids],selected).then(update,inputs,outputs)
        shuffle.click(lambda s:(s+1,"Random",1),seed,[seed,layout,page]).then(update,inputs,outputs)
    return app
if __name__=="__main__":
    make_app().launch()
