# Credit and reuse

*Building Footprints from Aerial Imagery* is by **[Esad Kopru](https://www.ekopru.com/)**. Copyright (c) 2026 Esad Kopru.

You may copy, share and build on it, and you must give credit when you do. The licenses ask for it:

| Part | License | What every copy needs |
| --- | --- | --- |
| **Documents, charts and score tables** | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | the name Esad Kopru, a link to this project, a link to the license, and a note of what you changed |
| **Code** | [MIT](LICENSE) | the line "Copyright (c) 2026 Esad Kopru" and the text of the license |

- **Documents, charts and score tables** are `README.md`, `DETAILS.md` and this file; everything in `docs/`, `portfolio/` and `results/`; the text of the notebooks; and the text, tables and charts of the PDF report. The four documents that were fixed with the results (`tuning_protocol.md`, `finetuning_protocol.md`, `scoring_audit.md` and `reviewed_2026/README.md`) and the tables (`.csv`) keep their exact content, so their credit is in this file and in [the results page](results/lewisville/README.md).
- **Code** is `src/`, `scripts/`, `tests/`, `configs/`, the code cells of the notebooks and the files that set the project up.

## The reference to use

> Kopru, Esad (2026). *Building Footprints from Aerial Imagery*. https://github.com/efkopru/nearmap-building-footprints. Licensed CC BY 4.0.

Under a single chart:

> Chart: Esad Kopru, CC BY 4.0, https://github.com/efkopru/nearmap-building-footprints.

In code that uses a part of this code:

```text
Copyright (c) 2026 Esad Kopru, MIT license
from https://github.com/efkopru/nearmap-building-footprints
```

Keep the credit where a reader sees it: beside the chart, in the list of references or on the page itself. If you changed something, say so ("adapted from"). Do not suggest that Esad Kopru endorses you or what you made of it.

[CITATION.cff](CITATION.cff) holds the same reference for programs. On GitHub, "Cite this repository" gives it in APA and BibTeX form.

## Work by others

The licenses above cover this project's own work. These parts belong to others and keep their own terms. Crediting Esad Kopru does not replace crediting them:

| Material | Where it is used | Credit |
| --- | --- | --- |
| Aerial imagery of Lewisville, May 2026 | The eight screenshots in the [PDF report](results/lewisville/Lewisville_building_footprint_comparison.pdf) | Imagery: Nearmap, May 2026. It is licensed imagery: the license above does not cover it, so ask Nearmap before you reuse a screenshot |
| Building inventory | The reference behind the agreement scores | The city's public GIS; the [source record](results/lewisville/reference_provenance.json) has the address |
| SAM 3, run through SamGeo | The SAM 3 outlines behind the scores; installed separately | Meta (SAM 3) and the SamGeo project, under their own licenses |
| Building Footprint Extraction - USA model | The Esri outlines behind the scores; installed separately | Esri, under its own terms |
