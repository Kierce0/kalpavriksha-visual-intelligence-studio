from pathlib import Path
import sys, textwrap, json, argparse
from urllib.parse import urlparse
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
p=Path(__file__).resolve().parent;d=p/'docs';sys.path.insert(0,str(p))
from engine import Engine
e=Engine()
parser=argparse.ArgumentParser(description="Regenerate the report from the active cache")
parser.add_argument("--youtube", help="Published showcase URL to include in the report and README")
args=parser.parse_args()
if args.youtube and urlparse(args.youtube).hostname not in {"www.youtube.com","youtube.com","youtu.be"}:
    parser.error("Use a YouTube video URL.")
pdf=PdfPages(d/'Kalpavriksha-Report.pdf')
def page(n,title,kicker):
 global f
 f=plt.figure(figsize=(8.27,11.69),facecolor='#faf4e8')
 f.text(.085,.928,kicker.upper(),fontsize=10,color='#9e3259',weight='bold')
 f.text(.085,.869,title,fontsize=28,fontfamily='serif',color='#30261f')
 f.text(.085,.043,'KALPAVRIKSHA    /    VISUAL INTELLIGENCE STUDIO',size=8,color='#705e52')
 f.text(.90,.043,str(n).zfill(2),size=8)
def para(y,s):
 f.text(.085,y,textwrap.fill(s,88),va='top',fontsize=10,linespacing=1.52,color='#372e26')
def picture(path,box):
 ax=f.add_axes(box);ax.imshow(Image.open(path));ax.axis('off')
def save():pdf.savefig(f);plt.close(f)
page(1,'The archive as a tree','Field study · DATA434 / COMP434')
para(.82,'Can a viewer discover formal similarities across Indian painting traditions while seeing exactly where the historical record runs out? A Kalpavriksha gives each tradition its own bough. Each leaf opens a source image, its catalogue record and its neighbours.')
picture(d/'tree.png',[.075,.32,.85,.43])
para(.26,'The collection contains 1,031 images. The pinned Indian Painting Dataset supplied 957 decodable image files. Another 74 sourced Kalighat records came from the Cleveland Museum of Art via Wikimedia Commons. No synthetic samples enter the reported measurements.')
para(.15,'The timeline retains the precision of a source. Selecting dated works reveals a 19th-century Kalighat cluster. That tells us where this archive has dates. It cannot date the other traditions or place them in an evolutionary sequence.')
save()
page(2,'Two ways of seeing','Methods · reproducible experiment')
para(.82,'CLIP ViT-B/32 maps the image to a 512-dimensional vector. A classical baseline pairs a 64-bin colour histogram with 1,764 HOG components. Unit normalization makes an inner product equal cosine similarity. Both matrices and their rankings are computed once and shared by the three interfaces.')
picture(d/'grid.png',[.075,.39,.85,.35])
para(.35,'Three arrangements answer different questions. Raster order exposes the source organisation. Seeded permutations interrupt it. A greedy nearest-neighbour walk creates locally coherent runs; the final stretch has fewer candidates and depends on the starting image. The inspector ranks all other images independently for its current query.')
para(.21,'For each query, take the closest CLIP neighbour from a different tradition and draw one random cross-tradition control with seed 434. Record palette cosine, shared title-derived subject tags and overlapping source date intervals. Compute the fraction shared between the two cross-tradition top-five lists for each query.')
save()
page(3,'What matches across branches?','Results · 1,031 queries')
para(.82,'The nearest pairs have mean palette cosine 0.476, against 0.354 for random cross-tradition pairs. Colour is associated with retrieval in this sample. The average top-five overlap between CLIP and Color/HOG is only 3.2%, so a change of representation substantially changes the displayed neighbours.')
case=e.data['insights']['examples'][3]
for v,x in [('i',.09),('j',.51)]:
 i=case[v];picture(e.image(i),[x,.44,.39,.27]);f.text(x,.415,e.rows[i]['tradition']+'  /  '+e.rows[i]['id'],fontsize=10)
para(.36,'This Gond–Madhubani pair scores 0.911 on CLIP and 0.072 on palette overlap. Shared colours alone cannot account for this ranking. The image pair gives a concrete example to inspect for subject matter, outline and surface treatment.')
para(.23,'Mean CLIP cosine is 0.832 for the selected neighbours and 0.656 for the controls. The selection rule favours high CLIP scores by construction. These descriptive results provide neither a causal attribution nor evidence of historical contact.')
save()
page(4,'The limits of the record','Interpretation · provenance')
para(.82,'Only the museum supplement has sourced dates, all in one tradition. Forty-five records have a subject tag derived from their museum title. No cross-tradition pair has two dated or two tagged records. Period and motif effects remain unmeasured. Recording the eligible denominator keeps missing evidence visible.')
cov=json.loads((e.root/'audit.json').read_text())['coverage']
ax=f.add_axes([.29,.41,.57,.29]);names=list(cov);ax.barh(names,[cov[n]['total'] for n in names],color='#d7c4a4',label='All images');ax.barh(names,[cov[n]['dated'] for n in names],color='#a63561',label='Dated');ax.invert_yaxis();ax.legend(frameon=False);ax.spines[['top','right']].set_visible(False);ax.set_facecolor('#faf4e8');ax.set_xlabel('Image records')
para(.34,'The archive overrepresents Kalighat. Folder labels can be noisy, and separate images may reproduce the same object. A stronger historical test would need attributed, dated records in multiple traditions, reviewed subject terms and controls matched on reproduction quality.')
para(.218,'Sources: Anjali Goel, Indian Painting Dataset (Git revision 9c39c42); Cleveland Museum of Art catalogue; Wikimedia Commons Kalighat painting files; OpenAI CLIP ViT-B/32. Clickable sources are in the README and individual records.')
para(.118,'ChatGPT/Codex assisted with implementation, analysis, testing and drafting. The tree concept and archival design direction came from the user. Cache checks verified the cosine matrices and neighbour rankings. The author should review interpretations and confirm any human collaboration before submission.')
save()
page(5,"Reading the grids","Four questions from the project brief")
labels=np.asarray([row["tradition"] for row in e.rows])
def adjacent(layout):
    ids=e.order(layout,"CLIP",0)
    return int(np.sum(labels[ids[1:]]==labels[ids[:-1]]))
def question(y, heading, body):
    f.text(.085,y,heading,fontsize=14,fontfamily="serif",weight="bold",color="#79314d")
    para(y-.028,body)
n=len(labels)-1
question(.81,"1. What did the explorer reveal?",
    "Across 1,031 queries, nearest cross-tradition CLIP pairs averaged 0.476 in palette cosine. The random comparison averaged 0.354. Palette similarity helps describe the typical match, but page 3 shows a counterexample.")
question(.655,"2. What changed under a different arrangement?",
    f"Count adjacent positions belonging to the same tradition. Raster order has {adjacent('Raster'):,} of {n:,}, the first seeded shuffle has {adjacent('Random'):,}, and the CLIP traversal has {adjacent('Similarity'):,}. Raster order inherits folder boundaries. The CLIP walk recovers groups using only image features.")
question(.50,"3. Which result was unexpected?",
    "The Gond image art_0057 and Madhubani image art_0671 reached 0.911 in CLIP cosine with only 0.072 in palette cosine. Their proximity would be easy to miss in the class-organised source folders. The scores alone cannot identify which feature produced it.")
question(.345,"4. What can this collection teach us?",
    "A retrieval score makes a claim about a chosen representation. Changing that representation changed nearly the entire cross-tradition top-five list. Historical influence needs independent evidence. The date filter exposed a gap that the full canopy concealed: only one branch has dated records.")
f.text(.085,.154,"Project showcase",fontsize=13,fontfamily="serif")
f.text(.085,.124,args.youtube or "Local video: docs/Kalpavriksha-Showcase.mp4",fontsize=10,url=args.youtube)
save()
pdf.close()
if args.youtube:
    readme=p/"README.md"
    lines=[x for x in readme.read_text().splitlines() if not x.startswith("YouTube showcase link")]
    lines.append("YouTube showcase link · "+args.youtube)
    readme.write_text("\n".join(lines)+"\n")
