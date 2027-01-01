# Rongorongo

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25842354.svg)](https://doi.org/10.5281/zenodo.25842354)

![Rongorongo · Rapa Nui · Ancient Scripts lab 05](assets/collection.png)

[All five labs](https://github.com/KubaFracek/ancient-scripts-decipherment-lab) · [Illustrated guide](assets/rongorongo_script_primer_plates.png) · [Research report](REPORT.md) · [Tablet split](data/processed/splits.json) · [Run locally](#run-locally)

## What changes between parallel passages on tablets H and P?

Line up two passages and look for a sign that changes while its neighbours stay in place. The lab found seven high-scoring matches between H and P. A substitution might reflect a different way of writing the same sign, or a difference in the words themselves.

**25 transcribed tablets** · [Study notes](experiments/exp02_structural_analysis/notes.md) · [Study files](experiments/exp02_structural_analysis/) · [Experiments](experiments/) · [Cite this lab](CITATION.cff)

## What the evidence shows

The [passage study](experiments/exp02_structural_analysis/notes.md) reports 55 high-scoring matches across the corpus. It uses sign order without assigning sounds. In the [corpus audit](experiments/exp00_corpus_audit/notes.md), a joined sign can count as one token or as several components. This explains why the totals differ.

The [report](REPORT.md) also examines crescent signs on the Mamari tablet and groups of three on the Santiago Staff. Their distribution is measurable. Individual sound values remain uncertain.

## Illustrated guide

[![Rongorongo sign forms and examples](assets/rongorongo_script_primer_plates.png)](assets/rongorongo_script_primer_plates.png)

<details>
<summary>Explore the glyph atlas</summary>

![Rongorongo sign groups and candidate correspondences](assets/rongorongo_glyph_atlas_discoveries.png)

</details>

<details>
<summary>Experiment figures</summary>

- [Typology](experiments/exp01_script_typology/script_typology_phase_space.png)
- [Structure](experiments/exp02_structural_analysis/structural_analysis_overview.png)
- [Anchors](experiments/exp03_anchors_and_priors/anchors_and_priors_audit.png)
- [CV Solver](experiments/exp04_cv_grid_solver/cv_solver_calibration_and_results.png)
- [Hybrid](experiments/exp05_hybrid_logosyllabic_solver/hybrid_logosyllabic_and_boundary.png)
- [Frontier](experiments/exp06_boundary_and_anchors/information_theoretic_frontier.png)

</details>

## Run locally

Use Python 3.10 or later in a fresh virtual environment. Install the [dependencies](requirements.txt) and run the commands from the repository root. Some scripts regenerate tracked outputs, so use a separate clone for comparisons.

```bash
python -m pip install -r requirements.txt
python experiments/exp00_corpus_audit/run.py
python experiments/exp01_script_typology/run.py
python experiments/exp02_structural_analysis/run.py
python experiments/exp03_anchors_and_priors/run.py
python experiments/exp04_cv_grid_solver/run.py
python experiments/exp05_hybrid_logosyllabic_solver/run.py
python experiments/exp06_boundary_and_anchors/run.py
python src/render_visual_guides.py
```

<details>
<summary>Review the corpus with an agent</summary>

1. Give your agent read access to [this GitHub repository](https://github.com/KubaFracek/rongorongo-decipherment-lab) or open a local clone in its workspace.
2. Ask it to read [AGENTS.md](AGENTS.md). If your tool cannot open files, attach the instructions and the files needed for the task.
3. Try this read-only prompt.

```text
For KubaFracek/rongorongo-decipherment-lab, read AGENTS.md and limit this task to review only.
Read the exp00 corpus audit notes and metrics. Explain how the tablet split works using data/processed/splits.json. Cite file paths and flag any discrepancies. Make no changes.
```

</details>

---

[Ancient Scripts](https://github.com/KubaFracek/ancient-scripts-decipherment-lab) · [Jakub Frąckiewicz](https://github.com/KubaFracek/KubaFracek) · [Credits](NOTICE) · [Licence](LICENSE) · [Citation](CITATION.cff) · [Contribute](CONTRIBUTING.md)
