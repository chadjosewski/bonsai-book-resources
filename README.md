# Bonsai for Blender: In Practice · downloads

The files readers need for the exercises in *Bonsai for Blender: In Practice* by Chad Josewski. Read the book at <https://bonsai-book.cjosewski.workers.dev>.

## What's here

| Folder | What it holds |
| --- | --- |
| [`project/first/`](project/first/) | The first small model |
| [`project/kmu/`](project/kmu/) | The KMU office, Karlsruhe: a model for each stage, with drawings, sheets, schedules and requirements (Parts 1–6) |
| `project/harbour*/` | The Rheinhafen Quarter, Karlsruhe: architecture in [`harbour`](project/harbour/), then structure, services, site, survey and details in folders of their own |
| [`project/gasplant/`](project/gasplant/) | The Moorbrück gas plant: models, line list, isometrics and the digital twin's files |
| [`drawings/C01/`](drawings/C01/) | The construction drawing sets as full-size PDFs |
| [`movies/`](movies/) | The four camera moves from Chapter 156 (MP4) |
| [`kits/chapter-109-kit.zip`](kits/chapter-109-kit.zip) | The rendering kit for Chapters 153–158 (75 MB). The name keeps its first chapter number |
| [`first-edition/`](first-edition/) | The files for the [first edition](https://bonsai-book.cjosewski.workers.dev/v1/) |

The chapters link straight to the file you need. To get everything, choose **Code › Download ZIP**.

## Python labs

The optional Python labs run the `.py` files here, such as [`project/harbour-mec/checks/airflow.py`](project/harbour-mec/checks/airflow.py). Each sits beside the models it reads, and its first lines say how to run it. Copy the whole `project` folder to a working folder first, because many scripts read files in the folders next to them. You need Python 3.13 with IfcOpenShell 0.9.0. The chapter names anything else to install.

The labs are optional. You can use the supplied result instead. A chapter number inside a script can be from an earlier edition: see [previous chapter numbers](https://bonsai-book.cjosewski.workers.dev/about/previous-numbers/).

Smaller practice packs are on the book's website, beside the exercises that use them.

## Using a file

1. Save a copy in a working folder. Keep the original.
2. Open an IFC with **File › Open IFC Project** in Bonsai. Open a `.blend` with Blender's **File › Open**.
3. Keep a folder's drawings, layouts and textures beside its models. The models refer to them.

The files are made for **Bonsai 0.9.0post1** on **Blender 5.2**. The projects are fictional and for teaching. They aren't for construction.

## Check a download

[`MANIFEST.json`](MANIFEST.json) lists every file with its size and SHA-256.

- Windows (PowerShell): `Get-FileHash .\ARC-33-construction-issue.ifc -Algorithm SHA256`
- macOS and Linux: `shasum -a 256 ARC-33-construction-issue.ifc`

## Sources for the camera moves

Building outlines, roads and track positions in moves F01–F03: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Terrain: Datenquelle: LGL, [www.lgl-bw.de](https://www.lgl-bw.de), [dl-de/by-2-0](https://www.govdata.de/dl-de/by-2-0). Both were changed for the scene. Façades and many heights are invented.

## Found a problem?

[Open an issue](../../issues) with the chapter, the file name and what you expected.

## Licence

[Creative Commons Attribution-NonCommercial-ShareAlike 4.0](LICENSE.md) (CC BY-NC-SA 4.0). The Python scripts, and the code in the rendering kit, are GPL-3.0-or-later: see [LICENSE-CODE](LICENSE-CODE).
