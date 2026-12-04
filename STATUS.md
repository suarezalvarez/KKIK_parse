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
- **Presentation assets go in `presentation/`** (user request, 2026-11-26), each with the script that builds it. `presentation/patient_table.py` → `patient_table.{csv,xlsx,pdf,png}`: one row per Parse patient (response, samples and visits, colectomy day, per-visit Mayo sub-score of the biopsied segment, albumin and days from admission), from the cross-modality sample table. `presentation/annotation_figure.py` → `presentation/annotation.pdf`, one page per level (all cells `cell_type_1`, then Immune, Stromal, Epithelial `cell_type_2`): UMAP `umap_harmony` with labels on the data next to a marker dot plot, and the first marker of each type projected on the UMAP below (compartment UMAPs from `6_annotation`, cells and labels from `7_merge`). Also `presentation/annotation_A4_x2.pdf`: paper figure at 2x A4 (360 x 490 mm, 16 pt; scale to 50%), page 1 UMAP + dot plot per level (A-H, dot plot legend only once, no group headers), page 2 marker projections (I-L). Both PDFs vector friendly (`sc.set_figure_params(vector_friendly=True)`: UMAP points rasterised at 300 dpi, text and dot plots vector). Markers: HGCA / annotation markers detected in ≥ 15% of the type, completed to 4 with top t-test markers (≥ 30% detected, logFC > 1; no Ig, MT, ribosomal, unnamed or lncRNA genes).
- IDE "missing module" diagnostics come from the wrong interpreter and can be ignored.
- Nothing has been committed since `7550f31`. The config split (`config/annotation.yaml` → `config/annotation/*.yaml`), steps 7 and 8, and `5_subclustering/iaf_check.qmd` are uncommitted. Commit only when the user asks.

## Pipeline

| Step | What it does | Main output |
|---|---|---|
| `0_metadata` | `0_metadata.qmd` (`run_metadata.sh`): exploration of the hub sample table (`meta` all modalities, `parse`, `biop` = 23 pre-colectomy Parse biopsies in the hub table; the single-cell steps use 22 because KS2104_T3_1 is in the hub table but not in the Parse single-cell data, `visits` = one row per patient x visit). Clinical variables over time, Spearman between clinical variables on visits (BH; `clinical_spearman_visits.csv`), Mann-Whitney by response, IV betapred, inflammation. Visit level: Mayo (segment) up with calprotectin (rho 0.68, padj 0.047); overall Mayo down with albumin (rho −0.71, padj 0.02); Mayo vs days rho −0.55 (padj 0.08) | `0_metadata/0_metadata.html` |
| `0_QC` | QC; scDblFinder doublet scores | `0_QC/outputs/files/scDblFinder.csv` (index `barcode`) |
| `1_normalization`, `2_integration`, `3_clustering` | global processing | |
| `4_annotation` | global compartments (`cell_type_1`): Epithelial, Stromal, Immune | `4_annotation/outputs/files/{sc,Epithelial,Stromal,Immune}.h5ad` |
| `5_subclustering` | per compartment: removal rounds, then re-processing (HVG per sample, PCA, harmony, UMAP `umap_harmony`, Leiden 0.2-1.2, wilcoxon markers) | `5_subclustering/outputs/<C>/files/sc.h5ad` |
| `6_annotation` | per compartment: labels, HGCA evidence and module scores | `6_annotation/outputs/<C>/files/sc.h5ad` |
| `7_merge` | merges the three compartments into one object (T_ILC_NK labels replace the parent's); per-sample removal QC | `7_merge/outputs/files/sc.h5ad`, `annotation.csv`, `removed_per_sample.csv` |
| `8_composition` | cell fractions per sample (by patient/timepoint and by days from first biopsy), with a cell-number plot above each barplot (`RatioStack`, plotnine stack with panel height ratios 1:3.5; needs the patched `RowsTree.resize` in the figure settings, because plotnine 0.15.8 otherwise forces equal panel heights); CLR (pseudocount 0.5) and PCA at `cell_type_2` / `cell_type_3`, all cells and per compartment; publication figure panels (cell_type_1 bars, cell_type_2 bars per compartment, CLR PCA of cell_type_2 per compartment with patient trajectories: light grey arrows from every sample of a date to every sample of the next date, dashed undirected lines between same-day samples (KS2102_T3_1/T3_2, KS2110_T1_1/T1_2, KS2015_T3/T3_2); point colour = patient (tab10 minus blue/red), shape = condition); Spearman heatmaps of within-compartment CLR proportions (`cell_type_2`, `cell_type_3`) vs Mayo (sigmoid sub-score) and albumin, across samples and within patients (patient-centred), 22 pre-colectomy biopsies, clinical values from the cross-modality table (`clr_vs_mayo_albumin.csv`); repeated on the 16 inflamed biopsies only (one per visit, KS2107 drops out; `clr_vs_mayo_albumin_inflamed.csv`, `clr_vs_mayo_albumin_{level}_inflamed.pdf`, BH within biopsy set x level x variable x analysis). Rho of the two versions correlate 0.80-0.94. Holds or strengthens without the non-inflamed biopsies: colonocytes down with albumin within patients (rho −0.65 → −0.89, padj 0.001), Colonocytes_inflamed up with Mayo, ILC3 up and PC_IgA2 down with albumin, Crypt_top colonocytes and LP fibroblasts NRG1 down with albumin. Same direction but n too small (13 albumin values): PC_IgA, PC_IgM vs albumin. Weakens (rho drops, so partly driven by non-inflamed biopsies): pericytes and PC_IgG vs albumin, endothelial vs Mayo, Myeloid, Stem_TA | `8_composition/outputs/files/`, pdf panels in `8_composition/outputs/figures/` (`composition_figure.pdf` = all panels, one per page; `composition_A4_x2.pdf` = all panels on one page at 2x print size, 360 x 490 mm with 16 pt text, to be scaled to 50% = 180 x 245 mm, 8 pt; panels A-D barplots sharing the sample axis, E-G PCAs with one legend and no timepoint labels) |
| `OLD/9_mcastra` | mc-ASTRA MOFA (tutorial GetStarted_MOFA): pseudobulk per sample and `cell_type_1` view (raw `counts`), 22 pre-colectomy biopsies (specimens and stump samples excluded), Ig genes removed from the Epithelial and Stromal views, 5 factors, unsupervised. Factors tested with a mixed model, patient as random effect: **Factor2 rises with the sigmoid Mayo sub-score** (t 3.6, adj. p 0.001); **Factor3 rises with albumin** (t 4.7, adj. p < 0.001; up with albumin in all 6 patients with an albumin range) but is also a patient / outcome factor; no factor follows condition or days from admission. A Factor2–Factor3 scatter (patient trajectories, coloured by Mayo and albumin) shows the samples: KS2102 alone at low Factor2, high-albumin samples at high Factor3. Wald p-values from 22 samples / 8 patients are optimistic; not yet checked by leaving one patient out. The coordination network runs without random effect (mc-astra 0.1.0 fails with one). mc-astra 0.1.0 and mofaflex (git main) installed with `uv pip install`, not in `pyproject.toml`/`uv.lock`; liana not installed | `OLD/9_mcastra/9_mcastra_mofa.html` |
| `OLD/9_mcastra` (immune) | exploration, same settings on immune cells only, `cell_type_2` views (`9_mcastra_mofa_immune.qmd`): views B_cells (19 samples, 353 genes), Myeloid (17, 145), PC_IgA (20, 871), PC_IgG (21, 1,205), PC_IgM (17, 340), T_ILC_NK (21, 1,134); Mast_cells dropped (< 20 cells). Ig genes removed from all non-PC views. Factor3 falls with albumin (t −3.0, adj. p 0.012) and tends to rise with Mayo (adj. p 0.08) and fall with days (adj. p 0.08), but it is also a patient / outcome factor and its within-patient albumin trend rests mainly on KS2102 and KS2104 (down in 4 of 6 patients with an albumin range). Factor1 is mostly PC_IgA. Weaker than the compartment model | `OLD/9_mcastra/9_mcastra_mofa_immune.html` |
| `OLD/9_mcastra` (immune + composition) | `9_mcastra_mofa_immune_comp.qmd`: the immune model plus a composition view (CLR of immune `cell_type_2` proportions within the immune compartment, `mca.up.get_cell_props`, Mast_cells dropped for zeros, features scaled like the expression views; no patient centring). Factors classified by R² in the composition vs expression views. Factor1 (composition 15%, PC_IgA expression 20%) and Factor2 / Factor4 mix composition and expression; Factor3 and Factor5 are expression-specific (composition R² 0%). Factor3 spreads over all six cell types (6-11% each) and changes within patients with Mayo (t 2.0, p 0.04) and albumin (t −2.1, p 0.04), unadjusted, but is also a patient factor (ANOVA p 0.006): weak evidence. No factor carries the composition–albumin link | `OLD/9_mcastra/9_mcastra_mofa_immune_comp.html` |
| `OLD/9_mcastra` (immune + composition, patient-centred) | `9_mcastra_mofa_immune_comp_centred.qmd`: same as above with every view centred on the patient mean (and rescaled) before fitting; patients with one sample in a view dropped from it (7 patients). K = 8 (from the K scan; with K = 5 no factor followed Mayo or albumin). Factors 2, 5 and 6 are expression-specific (Factor2: PC_IgA 29%); the others mix composition and expression. **Factor7 rises with Mayo** (t 2.8, padj 0.04) and falls with albumin (t −2.4, p 0.017, padj 0.12) and with days from admission (p 0.03); it carries composition (15%) as well as expression in all views. Factor6 (expression-specific) follows condition (inflamed vs non-inflamed, padj 0.003) but not Mayo or albumin. Factor7 characterised in the report (2026-12-02): composition weights PC_IgM and PC_IgA up, B cells down; the association rests mainly on KS2102 and KS2209, whose highest scores are their first, low-albumin visits (both on IV betapred at collection), so steroid exposure is a likely confounder; NR3C1 is among the genes down with the factor in 3 views. Few enrichments pass padj < 0.05 (UPR up in T_ILC_NK, IL2-STAT5 down in myeloid, CREB1 and NRF1 targets down in PC_IgG). Factor6 characterised the same way: higher in non-inflamed biopsies, but only 5 non-inflamed samples (KS2102, KS2104, KS2110) and the association rests mostly on one sample (KS2110_T1_1, inflamed, score −1.5 vs its same-day non-inflamed biopsy +0.7); no genes shared across ≥ 3 cell types, almost no enrichment at padj < 0.05 (hypoxia in PC_IgM, KAT5 targets in T_ILC_NK); MHC-II genes (HLA-DRA, HLA-DPA1, CD74) among the top myeloid genes, higher in non-inflamed. Not a robust inflammation programme. Loadings in `OLD/9_mcastra/outputs/files/immune_comp_centred_{factor7,factor6}_loadings.csv`. Patient ANOVA is NaN for all factors (views are centred); one albumin test (Factor1) failed to fit | `OLD/9_mcastra/9_mcastra_mofa_immune_comp_centred.html` |
| `OLD/9_mcastra` (K scan) | `9_mcastra_mofa_immune_comp_k.qmd` (`run_mcastra_mofa_immune_comp_k.sh`): immune model with the CLR composition view refitted for K = 3-10, 3 seeds each (outputs `OLD/9_mcastra/outputs/files/immune_comp_r2_by_k.csv`, `outputs/figures/immune_comp_r2_*by_k.pdf`). Total R² per view rises almost linearly with K, with no clear bend; no factor is switched off by the spike-and-slab prior, even at K = 10. Each extra factor adds about 5% per view, which is about what a factor fitted to noise explains with about 21 samples (1/(n-1)), so R² alone does not identify K here. Composition R² jumps only at K = 8 (one composition-specific factor). Seeds give the same factors (abs r > 0.98) because of the PCA initialisation, so the seed check is not informative. Next: permutation null (refit on samples shuffled within each view) to set the noise level of R² per factor | `OLD/9_mcastra/9_mcastra_mofa_immune_comp_k.html` |
| `9_mcastra` (new start) | Earlier MOFA models moved to `OLD/9_mcastra`. `9_mcastra_mofa_horseshoe.qmd` (`run_mcastra_mofa_horseshoe.sh`): MOFA-FLEX `MofaFlex(n_factors=10, weight_prior="Horseshoe", init_factors="pca")`, one view per `cell_type_2` (all compartments, no composition view, not centred), 22 pre-colectomy biopsies, same view construction as before (pseudobulk counts, contaminant and Ig genes removed, HVGs). 12 views kept (Colonocytes, Stem_TA, B_cells, Myeloid, PC_IgA/IgG/IgM, T_ILC_NK, Endothelial, Fibroblasts, Pericytes, Smooth muscle). The horseshoe switched off no factor: all 10 explain 5-15% in several views (Factor10 near 0 except 22% in PC_IgA); total R² 53-84% per view, so with 22 samples K = 10 fits much of the noise. Next: K check by number of active factors (R² above noise level) at K = 10/15/20 and seeds | `9_mcastra/9_mcastra_mofa_horseshoe.html`, `9_mcastra/outputs/files/horseshoe_r2_per_factor_view.csv` |
| `10_programs` | `10_plasma_cell_albumin.qmd`: pseudobulk per pre-colectomy biopsy (≥ 20 cells) of all PCs, PC_IgA (without KS2208) and PC_IgG, Ig genes removed; PyDESeq2 `~ patient_id + albumin` and `~ patient_id + Mayo` (PyDESeq2 0.7.0 installed with `uv pip`, not in `pyproject.toml`); PROGENy on the Wald statistics and per-sample PROGENy vs albumin / Mayo within patients. **Since 2026-12-04 the non-inflamed biopsy of visits that also have an inflamed one is dropped (KS2102_T3_2, KS2110_T1_2; albumin loss comes from the inflamed mucosa).** **Current:** albumin (padj < 0.1): all PCs 9 genes (TBCEL, ITGA4, DCC, DGKI, MDM2, SMAP2, FKBP5 lower with higher albumin; RAPGEF5 higher); PC_IgG 4 (DCC, CREB3L2, TBCEL lower, RAPGEF5 higher); PC_IgA 1 (lncRNA). Mayo: no genes. PROGENy on statistics, with Mayo: NFkB (padj 0.001), EGFR, TNFa and JAK-STAT lower in all PCs; JAK-STAT lower in PC_IgA; NFkB, EGFR, MAPK, JAK-STAT weaker in PC_IgG (padj 0.05-0.09). Per-sample PROGENy: nothing at p < 0.05 (16 samples). **Before (all biopsies):** Albumin (padj < 0.1): all PCs 12 genes, mostly lower when albumin is higher (DCC, TBCEL, MDM2, ACOXL, SMAP2, CREB3L2, ZFP36L2); PC_IgG 3 (CREB3L2, DCC, FER1L4, all lower with higher albumin); PC_IgA none. Mayo: PC_IgA 1 (NSUN6), others none. PROGENy on statistics: EGFR and MAPK lower with Mayo in PC_IgG and all PCs. Per-sample PROGENy in PC_IgA (unadjusted p < 0.05): TNFa, hypoxia and VEGF up with Mayo, VEGF down with albumin. Exploratory: 15-21 samples, 6-7 patients | `10_programs/10_plasma_cell_albumin.html` |
| `10_programs` (immune) | `10_immune_albumin.qmd`: same design for B_cells, T_ILC_NK and Myeloid (outputs in `outputs/{files,figures}/immune/`), same paired non-inflamed biopsies dropped since 2026-12-04. **Current:** T_ILC_NK ~ albumin 7 genes (RBPJ, ITGAE, SLC7A5, MKI67 lower with higher albumin; RANBP2, RASGEF1B, YPEL5 higher; FKBP5 and TSC22D3 no longer at padj < 0.1); T_ILC_NK ~ Mayo: SLC7A5 up; B cells, myeloid: no genes. PROGENy on statistics: T_ILC_NK ~ albumin JAK-STAT down (padj 0.008), p53 up, EGFR and MAPK down; per sample within patients the same (EGFR rho −0.82, MAPK −0.81, p53 0.74, JAK-STAT −0.59; 14 samples). Myeloid ~ albumin: NFkB and TNFa up (padj < 0.003); the earlier NFkB/TNFa with Mayo is gone. **Before (all biopsies):** T_ILC_NK ~ albumin: 10 genes (padj < 0.1), lower with higher albumin: RBPJ, SLC7A5, ADAM19, FKBP5, TSC22D3, DTHD1; higher: RANBP2, EZR, YPEL5, RASGEF1B. T_ILC_NK ~ Mayo: SLC7A5, NLRC5, SNHG22, SRGAP3 up. B cells and myeloid: no genes. PROGENy on statistics: JAK-STAT down with albumin in T_ILC_NK (also per sample, rho −0.65), NFkB and TNFa up with Mayo in myeloid. **Confounder: FKBP5 and TSC22D3 (GILZ) are glucocorticoid-response genes, and the three biopsies on IV betapred (`on_iv_betapred_at_collection`: KS2102_T1, KS2104_T1_2, KS2209_T1) are low-albumin first visits (24-29 g/L), so part of the albumin signal can be steroid exposure.** Not yet checked by excluding them | `10_programs/10_immune_albumin.html` |
| `11_modules` | `11_modules.qmd` (`run_modules.sh`): the 9 bulk day-60 co-expression modules (`groups_day60.csv`, same as `groups_day60_relabeled.csv` in 10X/Multiome; 96-99% of genes present) scored per cell with `sc.tl.score_genes` on `lognorm`, 22 pre-colectomy biopsies. Outputs: UMAP projections (global and per compartment), dot plot of all cells (`cell_type_2` grouped by compartment, scaled across all), the same split into responders (3 patients, 11 biopsies) and non-responders (5 patients, 11 biopsies) with a colour scale shared by both groups (`module_dotplot_all_{responders,non_responders}.pdf`), and per compartment, mean score per sample x cell type (≥ 10 cells; csv) by days from admission per compartment and as centred heatmaps per module (`cell_type_2` x sample). Modules by compartment: M3, M4 epithelial; M6, M8 stromal; M5 immune and stromal (myeloid high). Epithelial M9 goes down in the first 2-4 weeks in most patients, and stays high in KS2015 and KS2107 colonocytes. Spearman vs Mayo / albumin per cell type (across samples and within patients, BH within each level x variable x analysis; `module_vs_mayo_albumin.csv`): within patients, M9 goes down with albumin in all three compartments (rho about −0.7, padj 0.01, 18 samples, 7 patients), M4 goes up in immune (padj 0.02) and M8 down in stroma (padj 0.03); at `cell_type_2` level nothing survives at padj < 0.05 for albumin (best padj 0.07: M8, M9 in fibroblasts, M4 in T_ILC_NK). Within-patient Mayo: only M7 in goblet cells and pericytes (rho −0.9, 10-12 samples, 4-5 patients). Across samples: M9 up with Mayo in epithelium and immune. Albumin rises with time, so time and albumin are not separated | `11_modules/11_modules.html` |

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

## KS2208 has almost no IgA plasma cells (checked 2026-11-26)

Not an annotation artefact. Checked on the merged object (`7_merge`), all 27 samples:
- Annotation: 91 PC_IgA vs 4,315 PC_IgG and 601 PC_IgM (IgA 0.6%, 1.6% and 2.7% of PCs at T1, T2, T3; other patients 31-78% per sample).
- Dominant heavy-chain gene per cell from raw counts (IGHA1/2 vs IGHG1-4 vs IGHM), independent of clustering: 2.6% of KS2208 PCs are IgA-dominant vs 45-81% in the other patients. The annotation agrees with it (4,120 of 4,315 KS2208 PC_IgG cells are IgG-dominant; only 40 IgA-dominant).
- IgA share of heavy-chain counts in all PCs: 2.8% vs 46-83%. IGHA2 almost absent (109 counts vs 4,000-66,000 in the other patients); IGHA1 9,917.
- Ambient heavy-chain RNA in epithelial and stromal cells (tissue-level Ig production, independent of the PC annotation): IgA is 7.5% (epithelial) and 12% (stromal) of the heavy-chain counts in KS2208 vs 32-80% in the other patients; IgG dominates instead.
- IgM PCs are slightly higher (11% of PCs, IgM 14% of heavy-chain counts, the highest share with KS2107).
- All Parse samples were barcoded in the same experiment, so a batch effect is unlikely. KS2208 has no other modality (Parse only) to confirm it.
- Interpretation: consistent with selective IgA deficiency (IgG/IgM plasma cells replacing IgA ones in the gut). Needs the clinical record (serum IgA). Until then, IgA-based composition results should be checked without KS2208.
- Effect on the composition correlations (within patients, CLR within immune, `cell_type_2`): without KS2208, albumin vs PC_IgA rho −0.82 (with: −0.72), PC_IgG −0.73, PC_IgM −0.67; Mayo vs PC_IgA becomes +0.64 (p 0.004; with KS2208: +0.34, p 0.13) and PC_IgM +0.66. KS2208 dilutes the Mayo–IgA link.
- Code: ad hoc script, not in the repo.
- Comparison with the 10X 1R1C samples (`8_composition.qmd`, section "Comparison with the 10X samples"; dominant heavy chain per PC in both datasets; 10X counts extracted by `8_composition/extract_1r1c_heavy_chains.R`, conda env `multiome`): the non-IBD control KS2204 (Lynch, non-inflamed sigmoid, CD45+ sorted) has 97% IgA PCs (IgA1 66%, IgA2 31%) and ~1% IgG; the 10X UC responder KS2103 has 54-58% IgA while inflamed (T1, T2) and 90% at T4 (non-inflamed); Parse UC samples 38-88%; KS2208 1-4%, below every other UC sample on either platform. The IgG1/2 vs IgG3/4 split differs between platforms (Parse mostly IgG3/4, 10X mostly IgG1/2): the IGHG genes are near-identical, so subclass calls depend on chemistry and mapping; compare IgA vs IgG vs IgM only.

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
