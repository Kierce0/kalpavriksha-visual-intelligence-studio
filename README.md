# Kalpavriksha · Visual Intelligence Studio

DATA434 / COMP434 · Option B · Indian painting traditions  
Prepared for Jetti Eeshwar Kaartikeya Reddy, Krea University

Explore 1,031 artwork images as leaves on eight branches, inspect a catalogue record, and compare each image's nearest neighbours under two representations. The packaged cache works offline. Open the site/index.html inside the active cache folder for the standalone browser edition. All interactive views also work inside Streamlit.

![Collection and artwork inspector](docs/tree.png)

## Run the three interfaces

From the extracted Kalpavriksha directory on macOS or Linux, use Python 3.10+ with Tk support. Tested with Python 3.12 for the web apps. On Debian/Ubuntu the system Tk package is python3-tk. On macOS use a Python.org installation with Tk or the matching Homebrew python-tk package.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python audit.py
```

Run each interface separately, stopping it with Ctrl+C.

```bash
python cli_native.py
python app_gradio.py
python -m streamlit run app_streamlit.py
```

## Rebuild the cached dataset

The shared pipeline is only needed for a rebuild. The first build downloads OpenAI CLIP ViT-B/32 through Hugging Face unless a local checkpoint directory is supplied. CUDA, Apple Silicon MPS and CPU are supported.

```bash
git clone https://github.com/anjalig117/indian_painting_dataset.git data
git -C data checkout 9c39c42e13b35b49b4d069d95e86bf316d8a2a56
python prepare_museum.py data
python pipeline.py --images data --metadata museum/metadata.json
python audit.py
```

A single pinned snapshot yields reproducible IDs. Paths are sorted first by the eight traditions, then lexically within a tradition. IDs follow successful decodes. Adding or renaming files can change IDs between snapshots. Original source paths remain in metadata. The pipeline builds a new cache directory and switches CURRENT only after completion. A failed build leaves the previous version usable. Running `python pipeline.py` without image input deliberately activates a separately labelled, 96-pattern synthetic sample. Re-run the real build to switch back. For offline builds add `--clip-model /path/to/CLIP-checkpoint`.

## Collection and attribution

957 source images decoded from Anjali Goel's Indian Painting Dataset. The dataset description advertises 2,249 images. This download contains fewer. The other 74 are Cleveland Museum of Art Kalighat catalogue images from Wikimedia Commons, deduplicated by museum accession identifier; some accession records describe different sides of one object. The dataset unit is an image record. Cross-source duplicates and inherited folder label errors remain possible. The two sources were combined without augmentation or generated padding.

The original source is credited in each record and its repository licence is retained in DATASET-LICENSE.txt. Rights to individual third-party photographs and paintings may differ from the repository licence. Consult the linked source and per-file terms before public redistribution. Museum catalogue URLs and Commons file pages appear in museum/metadata.json. The museum supplement uses gallery thumbnails; the inspector links to the source for larger reproductions.

- [Indian Painting Dataset release](https://github.com/anjalig117/indian_painting_dataset/tree/9c39c42e13b35b49b4d069d95e86bf316d8a2a56)
- [Kaggle dataset description](https://www.kaggle.com/datasets/ajg117/indian-paintings-dataset)
- [Wikimedia Commons Kalighat painting category](https://commons.wikimedia.org/wiki/Category:Kalighat_painting)
- [OpenAI CLIP ViT-B/32 model](https://huggingface.co/openai/clip-vit-base-patch32)

## What the tree encodes

A tile represents one source image. The branch records its dataset tradition. Moving outwards along a branch orders documented dates by their midpoint. The display preserves the original precision. The 74 dated records in this release all share the 19th-century interval (1801–1900), so their internal tie order is catalogue order. Undated records form a labelled outer group. The toggle reveals which branches have historical coverage. Source files without individual titles receive local study labels. Artist defaults to Unknown. Subject tags for the museum supplement come from literal names in record titles. No directed historical influences are documented in this release.

Hover or focus a leaf to open its nearby cluster. Click a thumbnail to lock the inspector. Use wheel or +/− to zoom and drag to pan. Arrow keys step through the visible collection. The grid supports text search and paging. Resemblance arcs connect the selected tile to its top-K neighbours; filtered-out targets remain available in the inspector. Increase zoom to read edge scores. Directional influence buttons require a curated target and citation.

## Representations and retrieval

CLIP uses the model's RGB image preprocessor, projected 512-dimensional image features, and L2 normalization. The baseline resizes to 96×96 and joins two equally weighted unit vectors: a joint RGB histogram (4 bins/channel, 64 dimensions) and HOG (9 orientations, 12×12 pixel cells, 2×2 blocks, 1,764 dimensions). The concatenation is normalized again. The separate 64-bin histogram measures palette agreement in the experiment.

For vectors u and v, cosine = (u · v)/(‖u‖₂ ‖v‖₂). The cached normalized matrix E yields S = E Eᵀ. Each representation has its own float32 embeddings, full pairwise matrix, top 20 neighbours and greedy traversal. The query is excluded from its hit list. Equal scores are resolved by source order. The raster view uses stable image order. The random control cycles 16 cached permutations generated with seed 434. Similarity layout begins at the first item and repeatedly picks the closest unused item. Individual nearest-neighbour retrieval always uses the selected work.

The catalogue stores bounded 64×64 square crops in a single JPEG atlas, aspect-preserving inspection images up to 1024 px, portable JSON metadata, and the browser index. Each app reads the same build and performs zero feature extraction on launch. Browser rendering caches the tree into an offscreen canvas and schedules pan and zoom redraws with requestAnimationFrame. Achieved frame rate depends on hardware and viewport.

![Grid](docs/grid.png)

## Experiments and submission

For each query, compare the closest cross-tradition CLIP image to one reproducibly sampled cross-tradition control. The report and discovery view show mean palette agreement, period overlap and motif agreement with their eligible pair counts. Baseline and CLIP rankings can also be compared visually. Missing metadata is excluded per measurement. These are descriptive comparisons across image records. Repeated targets and possible duplicate images preclude treating every pair as independent.

![Experiments](docs/insights.png)

[Five-page project report](docs/Kalpavriksha-Report.pdf) · [Three-minute captioned walkthrough](docs/Kalpavriksha-Showcase.mp4)

ChatGPT/Codex assisted with code, source inspection, interface design, report drafting and verification. The user originated the Kalpavriksha concept, branch chronology and representation of archival uncertainty. Verification included decoding the collection, recomputing cosine checks, checking permutations and top-K for every record, and exercising the three interfaces. The author's personal reflection and any human collaboration disclosure require author review. The downloadable materials are local deliverables; GitHub and YouTube publication are pending.


## Submission files

| Deliverable | Location |
|---|---|
| Native desktop application | `cli_native.py` |
| Gradio application | `app_gradio.py` |
| Streamlit application and interactive tree | `app_streamlit.py` and `web/` |
| Shared processing, retrieval and coverage audit | `pipeline.py`, `engine.py`, `audit.py` |
| Download instructions and dataset attribution | Collection and attribution section above, `museum/metadata.json`, `DATASET-LICENSE.txt` |
| Evidence | `docs/tree.png`, `docs/grid.png`, `docs/insights.png` |
| Five-page report and three-minute video | `docs/Kalpavriksha-Report.pdf`, `docs/Kalpavriksha-Showcase.mp4` |

### Publication

The local hand-in contains the real data cache. The Git repository excludes the bulk cache and original source download. A fresh source checkout must run the rebuild commands before launching the apps. The assignment also requires a GitHub repository accessible to the professor and a public or unlisted YouTube video. After uploading the included MP4, run the commands below to insert its actual URL into the README and report. Matplotlib is only needed to regenerate the report. The final report includes the four mandatory questions on page 5.

```bash
python -m pip install matplotlib
echo "Paste your YouTube video URL, then press Return"
read -r VIDEO_URL
python make_report.py --youtube "$VIDEO_URL"
```

The dataset size specified in the project concept was 2,249. This release contains 1,031 image records. The assignment permits suitable subsets and names cultural heritage collections as an Option B example. It invites students to consult the professor about self-proposed datasets.

## AI usage

I used ChatGPT to debug code for the Native Python, Gradio, and Streamlit apps. It helped me build the interactive tree in HTML and JavaScript and work through the Python code for the data pipeline and similarity engine.
