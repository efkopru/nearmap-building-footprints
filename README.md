# Building footprints from aerial imagery

[![CPU tests](https://github.com/efkopru/nearmap-building-footprints/actions/workflows/cpu-tests.yml/badge.svg)](https://github.com/efkopru/nearmap-building-footprints/actions/workflows/cpu-tests.yml)
![Python 3.12 | 3.13 | 3.14](https://img.shields.io/badge/Python-3.12%20%7C%203.13%20%7C%203.14-3776AB?logo=python&logoColor=white)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://github.com/efkopru/nearmap-building-footprints/blob/main/LICENSE)

`nbf` is a Python command-line tool for GIS work. It runs two deep learning models, Meta's SAM 3 and Esri's Mask R-CNN building model, on the same imagery, cleans up their outlines with the same rules, and scores them against the same reference outlines.

## Results: Lewisville, Texas

Both models ran on Nearmap's May 2026 imagery of Lewisville, Texas, at 10 cm per pixel.

### Accuracy on a reviewed test area

Esad, the project's author, checked the building outlines of one 700 m test square by hand against the 2026 imagery, without looking at either model's output. Scores for its 468 buildings of 20 m² and up:

| Method | Precision | Recall | F1 |
| --- | ---: | ---: | ---: |
| Esri, city run | 0.965 | 0.951 | **0.958** |
| Esri, local raw run | 0.936 | 0.904 | **0.920** |
| SAM 3 | 0.828 | 0.923 | **0.873** |

Small structures are mostly missed: of the 132 reviewed outlines under 20 m², SAM 3 and the local Esri run each found 4, and the city's Esri run found none. This is one test square checked by one person, starting from the city's older outlines, so it is not a city-wide accuracy figure.

### Agreement with the city's older map

Scores against 38,882 outlines of the city's building inventory, which dates mostly from 2015 or earlier, show how well each model agrees with that map, not how accurate it is on the 2026 imagery. Both models find about 9 in 10 of the inventory's buildings of 100 m² and up, and few of the small ones.

## Try it in five minutes

The demo makes a small synthetic scene, so no GPU, model or real imagery is needed. On Windows, in PowerShell:

```powershell
git clone https://github.com/efkopru/nearmap-building-footprints.git
cd nearmap-building-footprints
.\scripts\setup_cpu.ps1
.\.venv\Scripts\Activate.ps1
```

Then make the demo data, clean it and score it:

```bash
nbf demo --output data/demo
nbf clean --input data/demo/perfect_predictions.gpkg --output outputs/demo/cleaned.gpkg --metric-crs EPSG:32614
nbf evaluate --predictions outputs/demo/cleaned.gpkg --predictions-layer cleaned --reference data/demo/reference.gpkg --aoi data/demo/aoi.geojson --metric-crs EPSG:32614 --output-json outputs/demo/scores.json --independent-holdout
```

The demo's "predictions" are copies of its reference outlines, so the perfect score only shows that the steps work.

## More detail

One task is open: [fine-tuning SAM 3 so that it finds small buildings](https://github.com/efkopru/nearmap-building-footprints/issues/4), with no result yet. [DETAILS.md](DETAILS.md) has the full write-up, including Linux setup, and the [PDF report](https://github.com/efkopru/nearmap-building-footprints/blob/main/results/lewisville/Lewisville_building_footprint_comparison.pdf) shows both models on the imagery.

## License

The code is MIT licensed. Source rasters, label datasets, model weights and vector outputs stay local; the PDF contains credited Nearmap imagery screenshots. The tool never downloads imagery or calls paid APIs. This is an independent project, not affiliated with or endorsed by Nearmap, Meta, Esri or the SamGeo project.
