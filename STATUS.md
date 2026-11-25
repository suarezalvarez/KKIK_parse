# KKIK_parse: project status

Last updated: 2026-11-25. Update this file when a step is re-run, an annotation changes or a finding is added.

## Dataset

- Parse scRNA-seq (split-pool), 27 colon biopsies from 8 ulcerative colitis patients (KS2015, KS2102, KS2104, KS2107, KS2110, KS2201, KS2208, KS2209), several timepoints per patient (T1-T4).
- Sample metadata in obs: `condition` (Inflamed / Non-inflamed), `patient_outcome` (responder / non-responder), `timepoint`, `date_of_collection`, `colon_anatomic_region`.
- **Clinical metadata source of truth: `../../KKIK_crossmodalities/metadata/KKIK_samples_all_modalities.csv`** (all modalities; Mayo per visit and per segment, albumin, CRP, colectomy flags, admission date). Read `../../KKIK_crossmodalities/CLAUDE.md` before using it. Days are counted from admission (recompute `visit_date - baseline_date`; the `days_from_baseline` column has errors). The Parse sample `KS2015_T3` is `KS2015_T3_1` there.
- **Colectomy.** KS2015, KS2107 and KS2201 had a colectomy; KS2208 and KS2209 did not. Responders: not applicable.

  | Patient | Pre-colectomy | Colectomy specimen | Post-colectomy (rectal stump) |
  |---|---|---|---|
  | KS2015 | T1, T2 | T3, T3_2 (cecum, same day) | T4 |
  | KS2107 | T2_2 | – | T3 |
  | KS2201 | T1, T2 | – | T3 |

  - From `colectomy_specimen_master` / `after_colectomy` in the cross-modality table (corrected 2026-11-25: KS2107_T3 and KS2201_T3 had been coded as colectomy specimens).
  - **Biopsy-level analyses exclude the colectomy specimens and the stump samples** (cross-modality rule), leaving 22 biopsies from 8 patients, all sigmoid.
  - The coding lives in `colectomy_status` in `8_composition.qmd` and is saved as the `colectomy` column of `8_composition/outputs/files/samples.csv`. The step 8 composition plots still show all 27 samples, with the markers.
- Low depth: median about 1,200 counts per stromal cell. Lowly expressed transcripts such as cytokines are detected in few cells.
- The data will be complemented with Xenium, so the annotation is kept coarse. Spatial or positional questions (colonocyte crypt position, IAF niche) are deferred to Xenium.

## Working conventions

- Activate the environment with `source init.sh` (uv venv at `~/minstallation/.venvs/KKIK_parse`, Jupyter kernel `kkik_parse`).
- Every step is a Quarto notebook rendered from the project root. Parameterised steps take `-P compartment:<Name>`, and the html is renamed to `<step>_<Name>.html`.
- Long renders run detached, because the user closes the connection: `setsid nohup <step>/run_<X>.sh > <step>/nh_<X>.out 2>&1 & disown`. Each `run_*.sh` prints `EXIT: <code>` at the end.
- Clusters are removed in step 5 (`remove` in the config). Labels are assigned in step 6.
- Contamination and doublet clusters are removed in step 5 like the low-quality ones, because they distort the clustering. Removal can take several rounds.
- Cell type names follow the Human Gut Cell Atlas (HGCA) v1.0 taxonomy. Markers are in `metadata/gca_annotation.xlsx`. Each annotation is justified with HGCA markers (`evidence` in the config) and HGCA module scores in step 6. The user dropped correlation heatmaps in favour of module scores.
- Figures: font `Nimbus sans` (`plt.rcParams["font.sans-serif"]`, and `text=gg.element_text(family="Nimbus sans")` in plotnine themes). Palette: tab10 when a plot has up to 10 categories, tab20 when it has more (`palette_for(n)` in `8_composition`). Condition colours: Inflamed = tab10 red (`tab10[3]`), Non-inflamed = tab10 blue (`tab10[0]`). Older reports (5, 6, 7) still use tab20. Plot theme: `theme_bw() + my_theme` (Python translation of the user's R `my_theme`, defined in the figure settings of `8_composition`: no grid, black panel border 0.5 mm, no panel background or axis line, all text 16 pt, black axis text); faceted plots add `strip_background=element_blank()`. Reports 5–7 do not use it yet.
- IDE "missing module" diagnostics come from the wrong interpreter and can be ignored.
- Nothing has been committed since `7550f31`. The config split (`config/annotation.yaml` → `config/annotation/*.yaml`), steps 7 and 8, and `5_subclustering/iaf_check.qmd` are uncommitted. Commit only when the user asks.

## Pipeline

| Step | What it does | Main output |
|---|---|---|
| `0_QC` | QC; scDblFinder doublet scores | `0_QC/outputs/files/scDblFinder.csv` (index `barcode`) |
| `1_normalization`, `2_integration`, `3_clustering` | global processing | |
| `4_annotation` | global compartments (`cell_type_1`): Epithelial, Stromal, Immune | `4_annotation/outputs/files/{sc,Epithelial,Stromal,Immune}.h5ad` |
| `5_subclustering` | per compartment: removal rounds, then re-processing (HVG per sample, PCA, harmony, UMAP `umap_harmony`, Leiden 0.2-1.2, wilcoxon markers) | `5_subclustering/outputs/<C>/files/sc.h5ad` |
| `6_annotation` | per compartment: labels, HGCA evidence and module scores | `6_annotation/outputs/<C>/files/sc.h5ad` |
| `7_merge` | merges the three compartments into one object (T_ILC_NK labels replace the parent's); per-sample removal QC | `7_merge/outputs/files/sc.h5ad`, `annotation.csv`, `removed_per_sample.csv` |
| `8_composition` | cell fractions per sample (by patient/timepoint and by days from first biopsy), with a cell-number plot above each barplot (`RatioStack`, plotnine stack with panel height ratios 1:3.5; needs the patched `RowsTree.resize` in the figure settings, because plotnine 0.15.8 otherwise forces equal panel heights); CLR (pseudocount 0.5) and PCA at `cell_type_2` / `cell_type_3`, all cells and per compartment; publication figure panels (cell_type_1 bars, cell_type_2 bars per compartment, CLR PCA of cell_type_2 per compartment with patient trajectories: light grey arrows from every sample of a date to every sample of the next date, dashed undirected lines between same-day samples (KS2102_T3_1/T3_2, KS2110_T1_1/T1_2, KS2015_T3/T3_2); point colour = patient (tab10 minus blue/red), shape = condition) | `8_composition/outputs/files/`, pdf panels in `8_composition/outputs/figures/` (`composition_figure.pdf` = all panels, one per page; `composition_A4_x2.pdf` = all panels on one page at 2x print size, 360 x 490 mm with 16 pt text, to be scaled to 50% = 180 x 245 mm, 8 pt; panels A-D barplots sharing the sample axis, E-G PCAs with one legend and no timepoint labels) |
| `9_mcastra` | mc-ASTRA MOFA (tutorial GetStarted_MOFA): pseudobulk per sample and `cell_type_1` view (raw `counts`), 22 pre-colectomy biopsies (specimens and stump samples excluded), Ig genes removed from the Epithelial and Stromal views, 5 factors, unsupervised. Factors tested with a mixed model, patient as random effect: **Factor2 rises with the sigmoid Mayo sub-score** (t 3.6, adj. p 0.001); **Factor3 rises with albumin** (t 4.7, adj. p < 0.001; up with albumin in all 6 patients with an albumin range) but is also a patient / outcome factor; no factor follows condition or days from admission. Wald p-values from 22 samples / 8 patients are optimistic; not yet checked by leaving one patient out. The coordination network runs without random effect (mc-astra 0.1.0 fails with one). mc-astra 0.1.0 and mofaflex (git main) installed with `uv pip install`, not in `pyproject.toml`/`uv.lock`; liana not installed | `9_mcastra/9_mcastra_mofa.html` |
| `9_mcastra` (immune) | exploration, same settings on immune cells only, `cell_type_2` views (`9_mcastra_mofa_immune.qmd`): views B_cells (19 samples, 353 genes), Myeloid (17, 145), PC_IgA (20, 871), PC_IgG (21, 1,205), PC_IgM (17, 340), T_ILC_NK (21, 1,134); Mast_cells dropped (< 20 cells). Ig genes removed from all non-PC views. Factor3 falls with albumin (t −3.0, adj. p 0.012) and tends to rise with Mayo (adj. p 0.08) and fall with days (adj. p 0.08), but it is also a patient / outcome factor and its within-patient albumin trend rests mainly on KS2102 and KS2104 (down in 4 of 6 patients with an albumin range). Factor1 is mostly PC_IgA. Weaker than the compartment model | `9_mcastra/9_mcastra_mofa_immune.html` |

Configs live in `config/annotation/{epithelial,stromal,immune,t_ilc_nk}.yaml`. Keys:

- `remove`: one dict or a list of rounds, each with `resolution`, `clusters`, `reasons` and optional `labels`.
- `first_pass`, `resolution`, `clusters`, `cell_type_2`, `exclude`, `subcluster`.
- `hvg_exclude`, `input`, `lineage_markers`, `hgca_lineages`, `evidence`.

## Annotation status

Merged object (re-run 2026-11-24 after the glia rescue): 87,359 cells (Immune 62,471, Stromal 20,533, Epithelial 4,355) and 33 `cell_type_3` labels. The flagged samples (more than 50% removed) are the same six as before.

- **Epithelial (final).** Removed at resolution 0.6: clusters 0, 1, 10 (low quality), 11 (stromal contamination) and 12 (immune contamination). Annotated at resolution 0.4:

  | Label | Cells |
  |---|---|
  | Stem_TA | 1357 |
  | Crypt_top_colonocytes | 1118 |
  | Lower_crypt_colonocytes | 800 |
  | Goblet_cells | 547 |
  | Stress_IEG_high | 252 |
  | Colonocytes_inflamed | 141 |
  | Enteroendocrine_cells | 78 |
  | BEST4_colonocytes | 62 |

  Cluster 3 (Unresolved) is excluded. "Regenerative epithelium" was rejected because the signature was not supported by HGCA or the literature.
- **Stromal (final, re-annotated 2026-11-24 with the glia rescue).**
  - Round 1, resolution 1.0: clusters 0-7 removed as low quality (46,142 cells). Glia (cluster 8) are kept.
  - Round 2, resolution 1.0: cluster 0 (low quality kept with the glia, 1,075 cells), cluster 3 (endothelial–fibroblast doublets, 103 cells) and cluster 9 (immune contamination, 662 cells).
  - Annotated at resolution 1.2; the cluster → label mapping is in `stromal.yaml`. Counts:

  | Label | Cells |
  |---|---|
  | Lamina_propria_fibroblasts | 5159 |
  | Capillary_endothelium | 3400 |
  | Subepithelial_fibroblasts | 2668 |
  | Crypt_support_fibroblasts | 1988 |
  | Venous_endothelium | 1893 |
  | Lamina_propria_fibroblasts_NRG1 | 1532 |
  | Fibroblasts_ECM_high | 1295 |
  | Smooth_muscle_cells | 1001 |
  | Pericytes | 690 |
  | Arteriolar_endothelium (new) | 581 |
  | Glia (new; 21 samples) | 196 |
  | Lymphatic_endothelium | 130 |

  Crypt_support_fibroblasts is not FRC: CCL19, CCL21 and CXCL13 are detected in only 2-4% of cells, and only GREM1 and C7 of the HGCA S3 set are enriched. The call rests on GREM1, RSPO3, SFRP1/2, C3, OGN, IGF1 and CXCL12.
- **Immune (provisional).** Resolution 0.8. Plasma cells are split by isotype, alongside B cells, Myeloid and Mast cells. T, ILC and NK cells are subclustered as `T_ILC_NK` at resolution 1.0. Immune and T_ILC_NK have not yet had the HGCA evidence and module-score pass.

## QC findings

- **Sample loss in stromal round 1.** 48k stromal cells were removed, mostly in stromal round 1, and concentrated in a few samples. The % removed per sample correlates with sample depth (Spearman rho −0.65).
- **Flagged samples.** Six samples lost more than 50% of their cells: KS2015_T1, KS2102_T2, KS2102_T3_2, KS2104_T3_2, KS2107_T3 and KS2201_T2. Their kept cells are 30-50% shallower. They do not drive the composition PCA, which also has a sensitivity run without them.
- **Composition.** Patient drives PC1 overall and in immune cells: IgA vs IgG3/IgG4 plasma cells, and mast cells. In epithelium, condition is associated with the goblet/EEC vs colonocyte axis.
- **Ambient RNA.** About 1-5% ambient signal; COL1A2 is the exception at about 20%. decontX is not needed for clustering. Recommended option, not done: run it once on the merged object as a `decontX_counts` layer for DE.

## Inflammation-associated fibroblasts (IAFs), 2026-11-24

Report: `5_subclustering/iaf_check.html`, from `iaf_check.qmd` and `run_iaf_check.sh`. It plots IL11, IL6 and CXCL5 before and after the stromal removals. It rebuilds the intermediate object (after round 1, before round 2), and the rebuild matches the saved 20,507 cells exactly.

Findings:

- **No discrete IAF cluster** before or after removal.
- **The doublet removal (round 2) did not remove IAFs.** Only 3 IL11+, 10 IL6+ and 3 CXCL5+ cells were among the 749 removed cells.
- **Round 1 removed 360 CXCL5+ cells** (0.8%, the same rate as kept cells) from the low-quality population. CXCL5 is also epithelial, so these are not treated as lost IAFs.
- **Kept fibroblasts show a weak program.** Each gene is detected in under 1% of fibroblasts. IL11 is highest in Fibroblasts_ECM_high (1.9%) and Lamina_propria_fibroblasts_NRG1 (1.5%). Co-expression is above chance: IL11 with CXCL5 about 11 times the expected rate, and 25-30% of IL11+ cells also express MMP3, MMP1, CHI3L1 and CXCL1. Only 25 fibroblasts express two or more of the three genes.
- **IL6+ and CXCL5+ cells are called doublets slightly more often** (19-23% vs 13%).
- **Not tied to the condition label.** The cells with the highest IAF score come from KS2015_T3_2, KS2015_T1 and KS2107_T2_2. Two of these are labelled Non-inflamed: KS2015_T3_2 has IL11 in 10% of fibroblasts (330 fibroblasts), and KS2107_T2_2 has CXCL5 in 11% and IL6 in 8% (256 fibroblasts). The condition labels or histology of these two samples could be checked.
- **Conclusion.** Rare IAF-like cells spread across fibroblast clusters and limited by depth. No IAF label was added. Validate in Xenium if IL11, IL6, CXCL5, MMP3 and IL13RA2 are on the panel.

## Removed stromal cells (round 1), 2026-11-24

Report: `5_subclustering/removed_stromal.html`, from `removed_stromal.qmd` and `run_removed_stromal.sh`. Outputs are in `5_subclustering/outputs/Stromal/files/`: `removed_round1.h5ad`, `removed_round1_predictions.csv` and `removed_round1_summary.csv`.

The report re-clusters the 47,259 round 1 cells. A logistic regression trained on the annotated `cell_type_3` labels was tested on held-out annotated cells downsampled to the depth of the removed cells (median about 540 counts). The probability threshold that keeps 90% accuracy at that depth is 0.95. Fibroblasts_ECM_high has the weakest precision at that depth (78%).

Findings:

- **The bulk of the removed cells can't be recovered.** The four large clusters at resolution 0.4 look alike:
  - median about 450-600 counts and 7-8% mitochondrial reads (annotated cells: 3%);
  - a fibroblast marker is detected in only 55-62% of cells (annotated fibroblasts: 96-98%);
  - top genes are nuclear or stress transcripts (NEAT1, TALAM1, 7SK, MT2A, DST);
  - 31-39% of each cluster comes from KS2107_T3.
- **The classifier calls don't follow the cluster structure.** 61% of the cells are unassigned and 35% are called Fibroblasts_ECM_high, which is defined by the ambient collagen genes. Every cluster at resolution 0.8 gets the same mix of calls. The few confident calls to other types (about 4%) come mostly from flagged samples (KS2107_T3, KS2015_T1, KS2201_T2). Details below.

### Classification of the removed cells

Setup:

- Logistic regression (scikit-learn, L2, C = 0.1) on 1,217 stromal HVGs.
- Counts were re-normalised to 10,000 per cell, log1p-transformed and scaled to the training cells (clipped at ±10).
- Training: 80% of the annotated stromal cells, stratified by `cell_type_3`.

Calibration on the held-out 20%:

| Test set | Median counts | Accuracy | Median max probability |
|---|---|---|---|
| Held-out annotated cells | 1,032 | 0.83 | 0.998 |
| Held-out, downsampled to the depth of the removed cells | 506 | 0.79 | 0.994 |
| Removed cells | 538 | - | 0.892 |

- The probability threshold for 90% accuracy on the downsampled cells is 0.95. Calls below it are "Unassigned".
- The removed cells have a lower median max probability (0.89) than annotated cells at the same depth (0.99). They are less like any annotated type, and depth alone doesn't explain it.

Downsampled held-out cells at threshold 0.95:

| Type | % called | Accuracy of calls |
|---|---|---|
| Capillary_endothelium | 86 | 98% |
| Pericytes | 79 | 97% |
| Subepithelial_fibroblasts | 80 | 96% |
| Lamina_propria_fibroblasts | 60 | 92% |
| Venous_endothelium | 74 | 91% |
| Smooth_muscle_cells | 70 | 90% |
| Crypt_support_fibroblasts | 65 | 86% |
| Fibroblasts_ECM_high | 48 | 78% |
| Lamina_propria_fibroblasts_NRG1 | 46 | 66% |
| Lymphatic_endothelium | 54 | 64% (26 cells) |

Calls on the 47,259 removed cells:

| Call | Cells | % |
|---|---|---|
| Unassigned | 28,895 | 61.1 |
| Fibroblasts_ECM_high | 16,415 | 34.7 |
| Crypt_support_fibroblasts | 1,054 | 2.2 |
| Subepithelial_fibroblasts | 372 | 0.8 |
| Capillary_endothelium | 234 | 0.5 |
| Lamina_propria_fibroblasts | 111 | 0.2 |
| Smooth_muscle_cells | 79 | 0.2 |
| Lamina_propria_fibroblasts_NRG1 | 58 | 0.1 |
| Pericytes | 35 | 0.1 |
| Venous_endothelium | 4 | 0.0 |
| Lymphatic_endothelium | 2 | 0.0 |

How to read these calls:

- **Calls don't follow clusters.** Every removed cluster at resolution 0.8 gets the same mix: 25-37% Fibroblasts_ECM_high (51% in cluster 6), about 2% Crypt_support_fibroblasts and about 1% Subepithelial_fibroblasts. The clusters reflect quality and stress, not identity.
- **The Fibroblasts_ECM_high calls aren't trusted.** It is the least precise class at this depth, and its markers are collagens (COL1A1, COL3A1, COL1A2, COL6A3), which are the most ambient genes (COL1A2 about 20%). The calls are most likely ambient collagen on low-quality cells.
- **Confident calls aren't better cells.** Their median depth (582 counts for ECM_high, 574 for other types) is close to that of unassigned cells (511). Their mitochondrial fraction is the same (7.6%). ECM_high calls have more doublets (18% vs 11%).
- **Other confident calls come from flagged samples.** Crypt_support and Subepithelial calls are 32-34% from KS2107_T3, 16% from KS2015_T1 and 8-12% from KS2201_T2. Capillary calls are 23% from KS2107_T3.
- **Module scores** (top 25 markers per annotated type) don't single out any removed cluster for any type either.
- **Conclusion:** no annotated stromal program can be recovered from the round 1 cells, apart from the glia below. The classifier had no glia class.
- **Exception: enteric glia.** Resolution 0.4 cluster 4 (204 cells) has detection rates of NRXN1 96%, CDH19 76%, PLP1 27%, SOX10 20% and S100B 10%, with no neuronal genes. Its QC is better than the rest: 910 counts, 3% mitochondrial reads, 11% doublets. It comes from 22 samples. The annotated stromal object has no glia at all: no cell has SOX10 together with PLP1 or S100B. The classifier has no glia class, so it couldn't call them. HGCA lineage "Neurons" includes glia.
- **Rescue plan.** The user chose option 1: raise the resolution of round 1 and remove only the low-quality clusters, keeping the glia. The first pass was repeated at all resolutions (scratch script, not in the repo). Glia never form a pure cluster.
  - Best split is at **resolution 1.0**. Cluster 8 (1,096 cells) holds 177 of the 204 glia; top markers are KIRREL3, NRXN1, XKR4, CDH19 and SCN7A. Only about 15% of its cells express glial markers.
  - Proposed round 1: remove clusters 0-7 (46,142 cells; about 500 counts, 7-8% mitochondrial reads, TALAM1/NEAT1/FN1/UACA/DST, 0% in the current kept set). Keep cluster 8 (glia) and clusters 9-13 (pericytes, endothelium, LP fibroblasts, subepithelial fibroblasts, smooth muscle).
  - 27 glia are lost in clusters 3 and 7.
  - The roughly 900 low-quality cells kept with cluster 8 should be removed in round 2. Round 2 cluster numbers will change and need re-checking.
  - **Waiting for the user to confirm the cluster list** before `config/annotation/stromal.yaml` is edited and step 5 is re-run. After that comes re-annotation of the stromal dataset.

## Open items (offered, not yet approved by the user)

- Enteric glia rescue: **done** (steps 5-8 re-run 2026-11-24). History: round 1 was done first; the config is now resolution 1.0, removing clusters 0-7, and step 5 Stromal was re-run with round 1 only (2026-11-24). Result: 22,373 cells, with the glia (177 cells) in the new cluster 13 at resolution 1.0.
  - Round 2 at resolution 1.0: remove clusters 0 (low quality, 1,075 cells), 3 (endothelial–fibroblast doublets, 103 cells) and 9 (immune contamination, 662 cells). Confirmed by the user and added to the config. Step 5 Stromal was re-run with both rounds: 20,533 cells, including the 177 glia. 20,203 of the 20,507 old annotated cells are kept.
  - Re-annotation at **resolution 1.2**, the lowest at which lymphatic endothelium (cluster 12) and glia (cluster 13) both form their own cluster; at 1.0 the lymphatic cells merge into the low-depth capillary cluster. Confirmed by the user.
    - 0 and 3: Capillary_endothelium (0 is the low-depth version).
    - 1: Venous_endothelium.
    - 2: **Arteriolar_endothelium** (new): SEMA3G 24%, EFNB2, IGFBP3, HEY1. It was called capillary before.
    - 4: Pericytes.
    - 5 and 7: Lamina_propria_fibroblasts (5 is the low-depth version).
    - 6: Fibroblasts_ECM_high.
    - 8: Lamina_propria_fibroblasts_NRG1.
    - 9: Crypt_support_fibroblasts.
    - 10: Subepithelial_fibroblasts.
    - 11: Smooth_muscle_cells.
    - 12: Lymphatic_endothelium.
    - 13: **Glia** (new; the HGCA Stromal → Glia name).
  - `cell_type_2`: Arteriolar_endothelium is grouped under Endothelial_cells. Glia is its own group.
  - `Venous_endothelium` was kept as the name, although HGCA calls it Venular.
  - Step 6 Stromal → 7_merge → 8_composition is running as one detached chain: `6_annotation/run_Stromal_merge_composition.sh`, log `6_annotation/nh_Stromal_chain.out`.
  - Then: re-run step 5, re-annotate Stromal in step 6 (new cluster numbers; add Enteric_glia under HGCA lineage Neurons), and re-run steps 7 and 8.
  - The chain finished (2026-11-24), and `Annotation status` above is updated. The 8_composition report now includes Arteriolar_endothelium and Glia. The composition findings listed under QC came from the old annotation and were not re-checked.

- Immune and T_ILC_NK step 6 re-render with HGCA evidence and module scores (refine B, Myeloid and Mast), then re-run 7_merge and 8_composition.
- decontX layer on the merged object.
- Differential composition with patient as a random effect (mixed models, scCODA or sccomp), since patient dominates the composition.
- Commit the uncommitted work.
