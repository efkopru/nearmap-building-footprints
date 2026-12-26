# Methodology

By [Esad Kopru](https://www.ekopru.com/). © 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): if you copy or use any part of this document, [credit it](../CREDITS.md).

How to compare ways of extracting building outlines fairly, how the code enforces it, and what has been tested. The commands are in the [usage guide](USAGE.md).

A model's confidence score, a vendor's benchmark or a passing synthetic test is not accuracy on your imagery. Only outlines scored against independent reference outlines are.

## Common pitfalls

| Pitfall | How this project handles it |
| --- | --- |
| Tiles cut buildings at their edges, and overlapping tiles see them twice. | Full-size overlapping tiles, flags on cut outlines, and cleanup that prefers complete copies and never merges neighbours. |
| Random tile splits put the same building in training and test data. | Training, validation and test areas are separate regions, checked for overlap, distance and buildings crossing them. |
| Greedy matching undercounts correct outlines, and edge handling quietly shifts scores. | Optimal one-to-one matching, and a recorded rule for buildings on the area's edge. |
| Confidence scores and vendor benchmarks are taken as accuracy. | Every method is scored against the same reference outlines, and reports with different references refuse to be compared. |
| A roof outline is treated as a ground footprint. | The outline convention is recorded per experiment; smoothing never claims to turn one into the other. |

## 1. Decide what counts as an outline

Pick one convention per experiment and write it down:

- **Roof outline:** the roof edge visible in the image, with an agreed treatment of overhangs, carports, sheds and attached structures.
- **Ground footprint:** where the building meets the ground. A roof mask alone cannot show this.

Off-nadir lean, overhangs, shadows, trees and changes since the reference was made all cause honest disagreement between the two. Also write down how to handle courtyards, partly hidden buildings, the smallest building to include and uncertain cases. Never use the model being tested to draw reference outlines. Nearmap's documentation describes its Building Footprints generations 1 to 5 as roof outlines, and its fidelity score as agreement with its own prediction, not with ground truth.

## 2. Fix the areas before tuning

An area of interest (AOI) is the boundary within which results are scored. Use several separate AOIs that cover dense and sparse development, large and small roofs, different materials, trees and shadows, plus some areas with no buildings, so false detections show up.

Outline **every** building inside an evaluation AOI; scattered examples are not a reference. Decide in advance how to treat buildings crossing the AOI's edge, and record any area left out and why.

Split the AOIs by region into training, validation and test sets, and record the split before tuning. Training changes model weights; validation picks prompts, confidence thresholds, tile sizes and cleanup settings; the test set is scored once, with everything frozen. For a fair comparison every method uses the same imagery, bands, resolution, AOIs and outline convention. A vendor layer from another survey date is a different comparison and should be reported as one.

Review held-out labels against the imagery without viewing predictions, agreement layers or model-selected candidates. Check the entire AOI, record coverage and uncertain or excluded areas, then freeze the reviewed file before scoring. Candidate layers can support a separate investigation after the blind review; using them to select or correct held-out labels would bias the evaluation.

For Lewisville, Esad confirmed completion of both reviews on October 15, 2026 (America/Chicago), following the documented rules with no unresolved cases. The reviewer attested that the test-area review used only the aerial imagery and historical outlines, with no exposure to SAM 3 or Esri predictions before or during that review. The reviewed reference inherits the historical inventory's geometry and building identities; it is not a second independently drawn annotation set. The [reviewed results](../results/lewisville/reviewed_2026/README.md) apply to one 700 m test square. Settings were selected against the historical Old Town inventory and remained frozen for this evaluation.

Those test results are now published, so they can no longer serve as an unseen test for later work. The planned fine-tuning experiment therefore needs fresh test areas, and the completed test labels must stay out of training and setting selection. Its [protocol](../results/lewisville/finetuning_protocol.md) fixes the new areas, the labeling rules and the comparison in advance.

## 3. Record the human input for each method

| Method | Input beyond the image | Comparison group |
| --- | --- | --- |
| SAM 3 text | A fixed phrase such as `building` | Automatic, after picking the phrase on validation data |
| SAM 3 image exemplars | Positive and negative exemplar boxes | Guided; report how many exemplars |
| SAM 3 box or point prompts | A box or points for each chosen building | Assisted; report selection and correction effort |
| Fine-tuned SAM 3 | A locally trained checkpoint | A separate trained experiment |
| Esri Mask R-CNN | A fixed model package and settings | Automatic |
| Imported layer, such as Nearmap AI | An existing export | Imported product; no local model run |

- **Text prompts.** Choose the phrase and confidence threshold on validation areas, then freeze them. Each tile starts fresh. Running several phrases or combining text with exemplars would be a different experiment.
- **Image exemplars** are concept prompts: boxes that show the model what to look for in their own tile. They can affect predictions anywhere in it and don't restrict output to the boxed object. Tiles without a complete positive exemplar are logged as skipped, and skipped areas must not count as processed.
- **Box and point prompts** are visual prompts that segment one chosen building, through SAM 3's interactive (SAM-style) path. If they come from the reference outlines, call the result *oracle-prompted*: it measures outline quality given the location, not detection. For a full assisted workflow, also count missed buildings and correction time.
- **Fine-tuning** is a separate experiment. Run the pretrained model first, keep it as a control, choose the checkpoint on validation data and score once on the untouched test areas. Fine-tuning the concept detector does not adapt the box and point path. Native SAM 3 training needs Linux or WSL2 with an NVIDIA GPU.
- **Esri's model.** Record the package version and hash and every setting (padding, confidence threshold, tile size, batch size, non-maximum suppression). Its published benchmark is not a result on your areas.
- **Imported layers.** Keep the original file and its IDs, survey date, AI generation and scores, kept apart from scores of locally run models. Report it as an import, not a model run.

## 4. Tile without losing the georeferencing

Keep the original raster and record its CRS, transform, size, valid-data mask, bands, capture date, resolution and hash. Tile size and overlap are in pixels, so their ground size depends on the resolution: pick them on validation areas so that large roofs fit whole with some context. Too little overlap splits roofs; too much creates more duplicates and work. There is no universally right value.

Each tile keeps its own transform, and masks are turned into polygons through it, never through coordinates guessed from file names. Check an overlay on the imagery before scaling up.

## 5. Clean conservatively

Raw per-tile outlines, duplicate removal and geometric cleanup are separate, recorded stages. In overlaps, prefer the complete copy of a building over one cut by a tile edge; confidence alone can favour the cut copy. Never dissolve every touching polygon: neighbouring buildings touch. Repair invalid geometry deliberately and log what was removed or split. Measure areas and tolerances in metres in a suitable projected CRS. Keep courtyard holes and separate building identities. Regularization, which squares off outlines, is an opt-in treatment to test, not a default: curved and angled buildings are real.

## 6. Score detection, shape and effort separately

Freeze confidence thresholds, matching rules and cleanup settings before looking at test results. Match outlines to reference buildings one to one at a fixed IoU (intersection over union) threshold such as 0.5. Unmatched outlines are false positives (FP) and unmatched reference buildings false negatives (FN):

- precision = TP / (TP + FP), the share of outlines that are right
- recall = TP / (TP + FN), the share of buildings found
- F1 = 2TP / (2TP + FP + FN), which balances the two

Report the IoU of matched pairs for shape, alongside recall so that missed buildings stay visible, and mark undefined ratios rather than treating them as perfect. Report merges, splits and area bias, and break errors down by area and difficulty. Keep assisted and oracle-prompted results in their own groups, with their prompting effort, and record the time each stage took and on what hardware.

An area summary and a filtered evaluation are different experiments. `--size-bins-m2` summarizes one global matching by each object's own area; a matched pair can cross a bin boundary. `--min-area-m2 20` removes predictions and reference polygons below 20 m² after AOI handling and before matching. Use the latter to reproduce a protocol that filters both sets before matching, and keep the all-size run separate. Reports record the area filter and its exclusions so comparisons cannot silently mix these policies.

The [Lewisville scoring audit](../results/lewisville/scoring_audit.md) also distinguishes the historical ≥20 m² rows, which can be reconstructed by retaining only global matched pairs whose two objects meet the threshold. That numerical reconstruction does not prove the historical execution order and differs from independently summarizing each side's global matches.

With an older inventory, FP and FN describe disagreement with that inventory. Two models agreeing on an unmatched outline produces a review candidate, not proof of a new or changed building. Inventory omissions, roof-versus-ground conventions, registration differences and shared model errors are alternatives. A footprint over an apparently empty area is an observation requiring review; imagery from one date does not establish when or whether a demolition occurred.

**Record for every run:** run ID, method and repository commit; input hashes, capture date, CRS, resolution and AOI; reference version, outline convention and reviewer; model file, hash and upstream commit; environment, GPU and drivers; prompts, confidence thresholds, tile size and overlap; cleanup settings; and scoring settings and timings. Report a method that was not run as "Not run", never as a zero, and add rows for new variants instead of replacing poor results.

## How the code enforces this

- **Optimal one-to-one matching.** Outlines and reference buildings are matched for the most matches above the IoU threshold, then the highest total IoU, with SciPy's `linear_sum_assignment` on each group of overlapping shapes rather than one city-sized matrix. A test pins a case where greedy matching finds fewer. ([`evaluation.py`](../src/nearmap_buildings/evaluation.py))
- **Georeferencing end to end.** Tiles keep the source CRS, transform and valid-data mask. Masks become polygons through each tile's own transform, keeping holes and keeping touching buildings apart. ([`preprocessing.py`](../src/nearmap_buildings/preprocessing.py), [`inference.py`](../src/nearmap_buildings/inference.py))
- **Seam-aware duplicate removal.** Cleanup keeps outlines that touch neither a tile edge nor missing imagery before comparing scores, never merges neighbours, and records every removal. A building longer than a tile can be rejoined, but only where two cut pieces agree inside the strip both tiles saw. ([`postprocess.py`](../src/nearmap_buildings/postprocess.py))
- **Traceable, resumable runs.** Tile, prompt, manifest and checkpoint hashes form a run signature. `--resume` refuses to continue after any change, and per-tile receipts with atomic writes make an interrupted run safe to pick up. ([`inference.py`](../src/nearmap_buildings/inference.py))
- **Training data without leakage.** Splits come from drawn regions, never random tiles; overlapping or too-close splits and buildings crossing them are refused. Masks are COCO RLE, which keeps holes, plus `uint32` instance rasters that stay correct past 255 buildings per tile. ([`training.py`](../src/nearmap_buildings/training.py))
- **Comparable by construction.** Reports carry fingerprints of the predictions, reference and AOI, and `nbf compare` refuses reports that differ. The per-building view also checks the reference's row order, since a re-sorted file would put each method's results on the wrong buildings. ([`compare.py`](../src/nearmap_buildings/compare.py))
- **Review receipts for accuracy runs.** An optional `--review-receipt` binds an independent-holdout evaluation to a ready review record with matching reference and AOI fingerprints and the `exclude` edge policy. It preserves reviewer, review date, imagery date, label convention, coverage and independence attestations. These are human assertions; the software cannot perform or prove a blind review. The accuracy config requires this receipt. ([`review.py`](../src/nearmap_buildings/review.py), [`evaluation.py`](../src/nearmap_buildings/evaluation.py))
- **Safe defaults.** Model runs are dry runs until `--execute`, checkpoints load with `torch.load(weights_only=True)`, and commands never overwrite their inputs. Fine-tuned weights need an explicit export, because the inference loader would otherwise accept a training checkpoint while silently ignoring its weights.
- **Real GIS machines.** `nbf` clears inherited `PROJ_LIB`, `PROJ_DATA` and `GDAL_DATA` for its own process, so a PostGIS install cannot override the projection database bundled with the wheels, while ArcPy keeps its own settings. ([`cli.py`](../src/nearmap_buildings/cli.py))

## What has been tested

Last updated November 2026. Software checks and measured results are listed separately from work not yet run.

**Run and passing**

- The test suite, lint and a synthetic run of every CPU command, on Windows and Linux with Python 3.12, 3.13 and 3.14, on every push ([CI history](https://github.com/efkopru/nearmap-building-footprints/actions/workflows/cpu-tests.yml)). Package branch coverage was 86% when last measured. Deprecation warnings from this package fail the tests.
- Geometry and raster handling: transforms, CRS, nodata, courtyard holes, touching buildings, IDs above 255, duplicate removal, regularization limits, one-to-one matching, AOI edge rules, empty inputs and split leakage.
- All four SAM 3 modes against a fake model, which checks prompts, georeferencing and outputs but not the network itself.
- Checkpoint export and loading with real PyTorch 2.10 on CPU, using a small stand-in model in SAM 3's layout: its weights survive export and load strictly into a fresh model.
- Real imagery, held locally: SAM 3 with the official checkpoint (its published SHA-256 verified) on an RTX 4050 under WSL2, at a median 0.82 s per 1024 px tile and 5.8 GB peak memory, then across the whole of Lewisville; and Esri's model in ArcGIS Pro 3.7, on one area and then the whole city. The first real Esri run exposed a validation bug (multiband rasters were always rejected), now fixed and tested. The results are in [results/lewisville](../results/lewisville/README.md).
- Reviewed test-area accuracy on the May 2026 imagery, using frozen predictions and a receipt recording Esad's coverage and independence attestations. The reference has 640 outlines: 600 fully inside the AOI and 40 crossing its edge. The primary evaluation filters both sets to at least 20 m² before matching, leaving 468 reference buildings; a separate all-size run supplies size diagnostics. Results are limited to this single reviewed area and its inherited reference. [Scores and provenance](../results/lewisville/reviewed_2026/README.md) are separate from the historical inventory-agreement results.
- The [walkthrough notebooks](../notebooks/README.md), on the synthetic demo, with SAM 3 on the GPU and Esri's model in ArcGIS Pro.
- Esri's 0–100 confidence scale, confirmed in the arcgis 2.4.3 source.
- A fine-tuning pilot on real imagery, on the same 6 GB GPU: with the image and text backbones frozen, training ran for 20 epochs, and a real training checkpoint was exported and loaded for inference. Its outlines differ from the released model's, and both backbones in the export are bit-identical to the released weights. The pilot also showed that Meta's recipe as written stops on its first step at the pinned commit, which reading the code had missed. The fine-tuning protocol's steps were then rehearsed end to end on the same development area: tiles cut per square, training, four exported checkpoints, the choice on validation squares and the one-time test scoring with ranges.

**Not run yet**

- Accuracy evaluation across several independent geographic areas or an independently redrawn reference. City-wide results still measure agreement with an inventory dated primarily 2015 or earlier, with 33 undated source features; the [historical reference provenance](../results/lewisville/reference_provenance.json) distinguishes the 38,924 source features from the 38,882 evaluated city-wide outlines.
- A fine-tuning experiment with results ([issue #4](https://github.com/efkopru/nearmap-building-footprints/issues/4)). The pilot trained on development labels from Old Town, so it shows that training works, not that it helps. The experiment follows a [protocol fixed in advance](../results/lewisville/finetuning_protocol.md); its 38 areas are chosen and not yet reviewed.
- Seam merging, `nbf agree` and the chunked Esri commands on the Lewisville imagery; they are covered by synthetic tests.
- Any licensed Nearmap AI layer.

The demo's predictions copy its reference outlines, so its perfect scores are expected by construction and are not SAM 3, Esri or Nearmap accuracy.

## Sources

Checked 2026-09-20. They describe upstream tools and requirements, not this project's results. SAM 3 is pinned to Meta's commit [`2345a4ad109ac29c569da749c91d84f10dc08c40`](https://github.com/facebookresearch/sam3/tree/2345a4ad109ac29c569da749c91d84f10dc08c40), and SamGeo separately to 1.4.2; record the versions you actually install.

| Source | Used for |
| --- | --- |
| [Meta SAM 3 repository](https://github.com/facebookresearch/sam3) | Concept segmentation, model access, Python, PyTorch and CUDA requirements |
| [Meta image prompting example](https://github.com/facebookresearch/sam3/blob/main/examples/sam3_image_predictor_example.ipynb) | Text prompts and positive and negative image exemplars |
| [Meta image processor](https://github.com/facebookresearch/sam3/blob/main/sam3/model/sam3_image_processor.py) | Text and box prompt formats and prompt state |
| [Meta image model](https://github.com/facebookresearch/sam3/blob/main/sam3/model/sam3_image.py) and [instance predictor](https://github.com/facebookresearch/sam3/blob/main/sam3/model/sam1_task_predictor.py) | The interactive path for box and point prompts, and predicted mask quality |
| [SamGeo 3 reference](https://samgeo.gishub.org/samgeo3/) and [SamGeo 1.4.2](https://pypi.org/project/segment-geospatial/1.4.2/) | The geospatial wrapper the adapter uses |
| [Meta training guide](https://github.com/facebookresearch/sam3/blob/main/README_TRAIN.md) and [evaluation config](https://github.com/facebookresearch/sam3/blob/main/sam3/train/configs/eval_base.yaml) | Training setup, Hydra configs, CUDA and NCCL |
| [Triton compatibility](https://github.com/triton-lang/triton#compatibility) and [NVIDIA CUDA on WSL](https://docs.nvidia.com/cuda/wsl-user-guide/index.html) | Why training needs Linux or WSL2, and the WSL2 driver setup |
| [Esri Building Footprint Extraction – USA](https://doc.arcgis.com/en/pretrained-models/latest/imagery/introduction-to-building-footprint-extraction-usa.htm) | Model architecture and scope |
| [Esri Detect Objects Using Deep Learning](https://doc.esri.com/en/arcgis-pro/latest/tool-reference/image-analyst/detect-objects-using-deep-learning.html) | Tool settings, non-maximum suppression, append behaviour and licensing |
| [Nearmap AI building footprints](https://help.nearmap.com/kb/articles/787-ai-pack-building-footprints) | Roof-outline meaning and the fidelity score |
| [Rasterio transforms](https://rasterio.readthedocs.io/en/stable/topics/transforms.html) and [Shapely `make_valid`](https://shapely.readthedocs.io/en/stable/reference/shapely.make_valid.html) | Pixel-to-map transforms and geometry repair |
