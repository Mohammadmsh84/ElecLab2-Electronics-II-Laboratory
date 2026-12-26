# Electronics II Laboratory

**Sharif University of Technology · Mohammad Mahdi Shamsaei**

Five laboratory experiments in one repository: BJT stages, multistage and power amplifiers, negative feedback, and Schmitt-trigger/PWM circuits. Each experiment keeps its original reports, prelabs, simulation projects, data archives, measurement records, figures, and detailed English explanations in a separate folder.

## Experiment index

| Experiment | English explanation and results | Complete report/prelab images | Original files |
| --- | --- | --- | ---: |
| 01 · BJT amplifiers | [Guide](Electronics-II-Lab-01-BJT-Amplifiers/README.md) | [All document pages and images](Electronics-II-Lab-01-BJT-Amplifiers/GALLERY.md) | 86 |
| 02 · Multistage amplifier | [Guide](Electronics-II-Lab-02-Multistage-Amplifier/README.md) | [All document pages and images](Electronics-II-Lab-02-Multistage-Amplifier/GALLERY.md) | 126 |
| 03 · Power amplifiers | [Guide](Electronics-II-Lab-03-Power-Amplifiers/README.md) | [All document pages and images](Electronics-II-Lab-03-Power-Amplifiers/GALLERY.md) | 186 |
| 04 · Negative feedback | [Guide](Electronics-II-Lab-04-Negative-Feedback/README.md) | [All document pages and images](Electronics-II-Lab-04-Negative-Feedback/GALLERY.md) | 212 |
| 05 · Feedback, oscillator, and PWM | [Guide](Electronics-II-Lab-05-Feedback-and-PWM/README.md) | [All document pages and images](Electronics-II-Lab-05-Feedback-and-PWM/GALLERY.md) | 210 |

The collection preserves **820 original files**, including **314 standalone images**. Complete galleries additionally render **401 PDF pages**, covering every page of the reports, prelabs, handouts, and their supplied revisions. PDF page galleries preserve diagrams and photographs embedded only in the documents. Original image galleries also show every standalone circuit capture, waveform, and measurement image.

## Read the work

Open an experiment's **Guide** for the purpose, circuit operation, equations, numerical results, and interpretation. Follow **All document pages and images** to inspect the supplied work page by page. Earlier revisions remain explicitly labeled. Original reports retain their original language; the experiment guides and gallery navigation are English.

| Record | Labs 01–04 | Lab 05 |
| --- | --- | --- |
| Illustrated prelab and calculations | Included | Included, with the additional final saved PDF |
| Separate bench report | Included | No separate bench report found in the supplied repository or ElecLab2 saved-file folder |
| Simulation schematics, captures, and data | Included | Included |
| Complete page and original-image galleries | Included | Included |

Lab 05's simulations are labeled as simulations. A missing physical measurement is never replaced with an invented one. The final saved prelab is kept as [a separate PDF revision](Electronics-II-Lab-05-Feedback-and-PWM/docs/prelab-library-final.pdf) alongside the original repository versions.

## Reproduce a circuit or analysis

1. Enter the experiment folder and follow its README. Keep the original subdirectories together so relative model and data paths work.
2. Open the appropriate LTspice or other simulator project. Check the stated device model, component revision, and feedback state before comparing results.
3. If a folder includes `restore.py`, use its documented verification/restoration commands before opening archived waveforms. The original lossless archives and extraction manifests remain intact.
4. Compare calculated, simulated, and measured results only within the circuit revision identified by the experiment guide.

To rebuild all document and original-image galleries from the preserved files:

```bash
python -m pip install PyMuPDF==1.26.6
python tools/rebuild_galleries.py
```

## Preservation and verification

[MIGRATION.json](MIGRATION.json) records the source commit, original tree, size, Git blob hash, SHA-256 digest, and destination of every original file. Each source default-branch history is retained through the consolidation commit's original source parents. [HISTORY.md](HISTORY.md) links those snapshots inside this repository, so they remain available after the separate repositories are removed.

[GALLERY-INVENTORY.json](GALLERY-INVENTORY.json) records the document/image counts for each experiment. [VERIFICATION.json](VERIFICATION.json) records the completed integrity checks. Use the gallery rebuild script for ordinary regeneration.

Authorship, acknowledgments, model conditions, and section-specific licenses in the original experiments continue to apply.
