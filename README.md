# Kalpavriksha · An explorer of Indian painting traditions

**What makes two paintings look related when they come from different traditions?** Kalpavriksha lets you start with one image, follow its closest visual matches and decide what you see in them. Its canopy holds **1,031 images across eight traditions**. Each leaf opens a painting. Each branch identifies the tradition assigned to it in the source collection.

![The Kalpavriksha explorer with eight labelled branches and an artwork inspector](docs/tree.png)

[Watch the three-minute showcase](docs/Kalpavriksha-Showcase.mp4) · [Read the illustrated five-page report](docs/Kalpavriksha-Report.pdf) · [Install and run](#install-and-run)

## Why I chose these paintings

I wanted to make local Indian art traditions easier to discover. A gallery organised by name works well if you already know what to search for. I wanted someone to be able to begin with a painting they liked, follow a visual connection and discover the name of another tradition along the way.

I chose these eight because the source dataset already grouped images into these traditions, and together they made an interesting visual question possible. A photograph of a domestic floor design, a devotional cloth hanging and a painting made for a hill court can all become square thumbnails on a screen. What can a model still recognise after that transformation? What do we lose when the surface, physical scale and setting disappear? The inspector lets the viewer return to the fuller image and its source.

## Why a Kalpavriksha?

The Kalpavriksha is a wish-fulfilling tree in Indian art. A sandstone sculpture from Besnagar in the Indian Museum, Kolkata, gives the idea a tangible form. Its branches carry a lotus, a conch and a vessel overflowing with coins. In this explorer, the things a visitor discovers among the branches are paintings. [Indian Museum, accession 1795](https://museumsofindia.gov.in/repository/record/im_kol-1795-10377)

My original question was whether the branches could show what came earlier and what influenced what. The records shaped the design. Each tradition gets a branch. Dated works occupy the inner positions, followed by undated works further out. A pink line shows a computed resemblance. A historical influence would need its own cited record. The present collection contains no verified influence links.

> The roots mark the limits of our records. Some traditions and works predate the evidence shown here.

## The eight branches and their histories

The counts describe **this collection**. The questions in the last column are prompts for looking at individual works. They also give a visitor a way to challenge the model's choices.

| Tradition | Images | Historical context | Try looking for |
|---|---:|---|---|
| Gond | 100 | The Gond-Pardhan painting movement in Madhya Pradesh includes the work of Jangarh Singh Shyam, a pioneer of the form, and later artists such as Japani Shyam. [Museum of Art & Photography](https://map-india.org/map-events/stories-of-an-enchanted-jungle/) | Do two animals resemble one another through their silhouettes or through the marks filling their bodies? |
| Kalighat | 321 | In nineteenth-century Kolkata, painters known as *patuas* made works for sale near the Kali temple. Bold outlines and bright colours gave these images a distinctive presence. [Victoria and Albert Museum](https://www.vam.ac.uk/articles/kalighat-painting) | Does the model bring together figures with similar gestures, even when their subjects differ? |
| Kangra | 88 | A school of Pahari painting developed at the hill court of Guler in the eighteenth century. Court patronage helped establish the tradition associated with Kangra. [District Kangra](https://hpkangra.nic.in/gallery/kangra-paintings/) | When comparing two scenes, cover the figures for a moment. How much resemblance comes from the setting? |
| Kerala mural | 94 | Kerala's painters worked on architectural surfaces, including temple walls. Many prominent surviving murals date between the fifteenth and nineteenth centuries. Artists also work on canvas and paper. [Kerala Tourism](https://www.keralatourism.org/kerala-article/2015/mural-paintings-kerala/549) | Can a small crop preserve the arrangement of figures within a larger wall painting? |
| Madhubani | 95 | Also called Mithila painting, the tradition belongs to the Mithila region of Bihar and the adjoining Terai of Nepal. The two names help locate the same branch in different catalogues. [Development Commissioner for Handicrafts, p. 94](https://www.handicrafts.nic.in/CmsUpload/12222017102212GI%20BOOK%20FINAL%202-5-17_resized.pdf#page=94) | Do repeated interior marks or borders connect a work to an image on the Gond branch? |
| Mandana | 140 | In Rajasthan, Mandana includes ritual and festive designs made on walls and floors. White chalk against a red-ochre ground makes symmetry and repetition especially visible. [TribeX Digital Academy](https://repository.tribal.gov.in/course/mandana-painting-bhil-meena-tribe-rajasthan) | Does the colour-and-edge method pick up repeating geometry more readily than CLIP? |
| Pichwai | 96 | Also written *pichhwai*, these devotional textiles are associated with the shrine of Shrinathji at Nathdwara in Rajasthan. The hanging forms part of the setting in which the deity is seen. [Impart Encyclopedia of Art](https://imp-art.org/articles/pichhwai/) | Is a match driven by the central figure, the surrounding arrangement, or both? |
| Warli | 97 | Warli painting in Maharashtra includes works made with white rice paste on an earthen ground. A documented example preserves the materials in its catalogue title. [National Tribal Repository](https://repository.tribal.gov.in/repository/details/MTUw) | Do pale figures on a dark ground retrieve a Mandana design even when the depicted activity differs? |

## Install and run

Use **Python 3.12**. The project was tested on Apple Silicon. The following commands use a macOS or Linux shell. On a Homebrew Mac that needs Python or Tk, run `brew install python@3.12 python-tk@3.12`. Tk opens the native desktop window.

```bash
git clone https://github.com/Kierce0/kalpavriksha-visual-intelligence-studio.git
cd kalpavriksha-visual-intelligence-studio
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

**Prepare the full collection once after cloning.** The first build needs internet access for the source images, museum reproductions and pretrained model. The pipeline uses an available CUDA or Apple MPS device, with CPU support. For an existing local CLIP checkpoint, append `--clip-model /path/to/checkpoint` to the pipeline command.

```bash
git clone https://github.com/anjalig117/indian_painting_dataset.git data
git -C data checkout 9c39c42e13b35b49b4d069d95e86bf316d8a2a56
python prepare_museum.py data
python pipeline.py --images data --metadata museum/metadata.json
python audit.py
```

If you already have the assignment ZIP, its prepared `cache/` folder can be copied into this checkout in place of the build. For a smaller demonstration, `python pipeline.py` by itself builds 96 explicitly labelled synthetic patterns and still needs the CLIP checkpoint. The report uses the full collection.

**Launch one interface at a time.** Use the local URL printed in Terminal for either web app. Press Control+C to stop the server.

| Interface | Command | What opens |
|---|---|---|
| Streamlit | `python -m streamlit run app_streamlit.py` | Interactive tree, assignment grid and experiments |
| Gradio | `python app_gradio.py` | Alternative gallery with an inspector and neighbour retrieval |
| Native Python | `python cli_native.py` | Tk desktop window with all three arrangements |

## A first walk through the archive

1. **Start at *Annapurna and Shiva*.** Hover over its Kalighat branch. Six nearby tiles fan out to make selection easier. Click a tile to keep its record open.
2. **Follow the pink arcs.** The inspector lists the closest images under the selected metric. Change the neighbour count or switch from CLIP to Color/HOG. The ranking uses the entire collection, so a match can cross a branch.
3. **Turn on “Show dated works only.”** Only 74 records remain, all from the Kalighat museum supplement. They share the source precision “19th century.” Their internal display order is a catalogue tie-break.
4. **Open Assignment Grid.** Raster order follows stable IDs, random order follows a seeded permutation, and similarity order repeatedly visits the closest unused image. Click any painting to see its individual nearest neighbours.
5. **Open Insights & Experiments.** Compare a painting's closest CLIP match from another tradition with a seeded random cross-tradition match. Inspect the visual pairs alongside their statistics.

![The same catalogue in the assignment grid](docs/grid.png)

## How the comparison works

The pipeline decodes each image, corrects its orientation and creates a 64 × 64 canopy tile plus an aspect-preserving inspection preview. Stable IDs follow tradition and source-path order for a fixed dataset snapshot. Adding or renaming source files can change their numbers.

| Representation | What the program measures |
|---|---|
| CLIP ViT-B/32 | A pretrained visual encoder produces a 512-dimensional vector per image. |
| Color/HOG | A 64-bin joint RGB histogram captures colour distribution. A 1,764-component histogram of oriented gradients captures local edge directions. The two blocks receive equal weight. |
| Palette experiment | The standalone RGB histogram measures how similar the palettes are, independently of the edge descriptor. |

Cosine similarity is **(u · v) / (‖u‖₂ ‖v‖₂)**. Once every vector has unit length, a dot product gives the score. For each representation, the engine stores the embeddings, the complete score matrix, top neighbours and a greedy traversal. It excludes the query image from its own hit list. A score describes closeness under the selected representation. The three interfaces share these cached results.

## What the experiment found

- **The model changes what a visitor discovers.** CLIP and Color/HOG shared only **3.2%** of their cross-tradition top-five neighbours on average.
- **A close match can have very different colours.** The Gond image `art_0057` and Madhubani image `art_0671` scored **0.911** under CLIP and **0.072** under palette cosine. The report reproduces both images.
- **Arrangement changes the apparent strength of a cluster.** Across 1,030 adjacent positions, **1,023** pairs shared a tradition in raster order, **186** in the first seeded shuffle, and **784** in the CLIP traversal. Raster order inherits the source folders.
- **The archive sets a limit on historical interpretation.** Mean palette cosine was **0.476** for nearest cross-tradition pairs and **0.354** for the controls. Only one tradition supplied dated or motif-tagged records, leaving zero eligible pairs for testing period or motif agreement across traditions.

![Cross-tradition comparisons and metadata coverage in the experiments view](docs/insights.png)

## Data, attribution and reproducibility

The pinned Indian Painting Dataset release supplied **957 decodable images**. Its description advertises 2,249. The build adds **74 Kalighat catalogue records** from the Cleveland Museum of Art via Wikimedia Commons, deduplicated within the supplement by accession identifier. One record represents one image. Two records can show different sides of an object. Reproductions may also recur across sources.

Each record retains its source path or URL. Where a source lacks a title, the interface assigns a local study label. Artist defaults to “Unknown.” Museum subject tags come from words in catalogue titles. Source date ranges retain their original precision. The upstream repository licence is included in [DATASET-LICENSE.txt](DATASET-LICENSE.txt). Individual artwork and photograph rights may vary. The bulk collection is acquired from its sources during setup.

[Dataset snapshot](https://github.com/anjalig117/indian_painting_dataset/tree/9c39c42e13b35b49b4d069d95e86bf316d8a2a56) · [Museum records and per-image attributions](museum/metadata.json) · [Museum download manifest](museum/downloads.json) · [CLIP model](https://huggingface.co/openai/clip-vit-base-patch32)

## Project guide and submission

| File or folder | Purpose |
|---|---|
| `prepare_museum.py`, `museum/` | Acquire and attribute the dated supplement |
| `pipeline.py`, `audit.py` | Prepare images, extract representations and measure record coverage |
| `engine.py` | Produce rankings, arrangements and cross-tradition comparisons |
| `cli_native.py`, `app_gradio.py`, `app_streamlit.py` | Launch the three assignment interfaces |
| `web/` | Draw the tree, handle selection and render the grid and experiments |
| `docs/`, `make_report.py` | Project visuals, five-page report, three-minute MP4 and report regeneration |

**Course:** DATA434 / COMP434, Krea University · Visual Intelligence Studio, Option B, cultural heritage collections. **Student:** Jetti Eeshwar Kaartikeya Reddy.

The report answers the four assigned questions about discovery, changes under different representations, surprises and learning. The MP4 above is the repository copy. The course also asks for a public or unlisted **YouTube URL** in the README and report. Once the video is uploaded, install `matplotlib` and run `python make_report.py --youtube "YOUR_VIDEO_URL"` from a checkout with the full collection cache.

To regenerate the report locally:

```bash
python -m pip install matplotlib
python make_report.py
```

## AI usage

I used ChatGPT to debug code for the Native Python, Gradio, and Streamlit apps. It helped me build the interactive tree in HTML and JavaScript and work through the Python code for the data pipeline and similarity engine.
