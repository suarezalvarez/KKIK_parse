# Annotation figures for all cells (cell_type_1) and the Immune, Stromal and Epithelial compartments
# (cell_type_2): UMAP next to a marker dot plot, and the first marker of each cell type projected on
# the UMAP. Two PDFs: presentation/annotation.pdf (one page per level) and
# presentation/annotation_A4_x2.pdf (paper figure at 2x A4: page 1 UMAPs + dot plots, page 2 markers).
# Vector friendly: UMAP points are rasterised (300 dpi), text, axes, dot plots and colour bars are vectors.
# Markers from the Human Gut Cell Atlas v1.0 (metadata/gca_annotation.xlsx), completed with
# the markers used in the annotation (config/annotation/*.yaml). Text at 16 pt: export at 2x,
# scale to 50%. Run from the project root (optional argument: folder for PNG previews):
#   ~/minstallation/.venvs/KKIK_parse/bin/python presentation/annotation_figure.py
import re
import sys
import numpy as np
import matplotlib.pyplot as plt
import scanpy as sc

# vector friendly: scanpy rasterises the scatter points of embeddings (text and axes stay vector);
# called first because it resets the matplotlib settings
sc.set_figure_params(vector_friendly=True, dpi_save=300, frameon=False)
plt.rcParams.update({"font.sans-serif": "Nimbus sans", "font.family": "sans-serif", "font.size": 16, "pdf.fonttype": 42})
tab10 = list(plt.cm.tab10.colors)
out = "presentation"

# known markers per cell type (HGCA / annotation). Kept when detected in at least 15% of the cells of
# the type; each type is then completed up to 4 markers with its top data-driven markers (t-test
# within the level, detected in at least 30% of the type, log fold change > 1, no Ig, MT, ribosomal,
# unnamed or lncRNA genes), because several textbook markers are poorly detected at Parse depth (e.g. CD3E, CD14, DES).
# The first marker of each type is projected on the UMAP.
markers = {
    "cell_type_1": {
        "Epithelial": ["EPCAM", "KRT19", "KRT20", "ELF3"],
        "Immune": ["PTPRC", "CD52", "CORO1A", "LCP1", "CD3E", "MS4A1", "JCHAIN"],
        "Stromal": ["COL3A1", "LUM", "PECAM1", "PLVAP"],
    },
    "Immune": {
        "B_cells": ["MS4A1", "CD79A", "CD19"],
        "Mast_cells": ["TPSAB1", "CPA3", "KIT"],
        "Myeloid": ["C1QB", "C1QA", "CD14", "LYZ", "CSF1R", "HLA-DRA"],
        "PC_IgA": ["IGHA1", "IGHA2", "JCHAIN", "MZB1"],
        "PC_IgG": ["IGHG1", "IGHG3"],
        "PC_IgM": ["IGHM"],
        "T_ILC_NK": ["CD3E", "TRAC", "KLRD1", "IL7R", "CD247", "SKAP1"],
    },
    "Stromal": {
        "Endothelial_cells": ["PECAM1", "CDH5", "PLVAP"],
        "Fibroblasts": ["ADAMDEC1", "LUM", "COL3A1"],
        "Glia": ["NRXN1", "S100B", "SOX10", "PLP1"],
        "Lymphatic_endothelium": ["PROX1", "MMRN1", "LYVE1"],
        "Pericytes": ["RGS5", "PDGFRB", "NOTCH3"],
        "Smooth_muscle_cells": ["DES", "TAGLN", "MYH11", "ACTG2"],
    },
    "Epithelial": {
        "Colonocytes": ["CA1", "SLC26A3", "CEACAM7"],
        "Enteroendocrine_cells": ["CHGA", "CHGB", "NEUROD1"],
        "Epithelial_other": ["FOS", "JUN", "EGR1"],  # Stress_IEG_high
        "Goblet_cells": ["MUC2", "TFF3", "SPINK4", "CLCA1"],
        "Stem_TA": ["LGR5", "OLFM4", "ASCL2", "MKI67"],
    },
}

merged = sc.read_h5ad("7_merge/outputs/files/sc.h5ad")
objects = {"cell_type_1": (merged, "cell_type_1", "All cells")}
for comp in ["Immune", "Stromal", "Epithelial"]:
    a = sc.read_h5ad(f"6_annotation/outputs/{comp}/files/sc.h5ad")
    a = a[a.obs_names.isin(merged.obs_names)].copy()  # cells kept in 7_merge
    a.obs["cell_type_2"] = merged.obs.loc[a.obs_names, "cell_type_2"].astype(str).values  # final labels
    objects[comp] = (a, "cell_type_2", comp)

from matplotlib.backends.backend_pdf import PdfPages

preview = sys.argv[1] if len(sys.argv) > 1 else out  # optional folder for low-resolution PNG previews

# marker selection, once per level
marker_genes = {}
for key, (a, level, title) in objects.items():
    a.obs[level] = a.obs[level].astype("category")
    a.uns[f"{level}_colors"] = [plt.matplotlib.colors.to_hex(c) for c in tab10[: len(a.obs[level].cat.categories)]]
    sc.tl.rank_genes_groups(a, level, method="t-test", layer="lognorm", use_raw=False, pts=True)
    genes = {}
    for ct, known in markers[key].items():
        in_ct = (a.obs[level] == ct).values
        detected = np.asarray((a[in_ct, [g for g in known if g in a.var_names]].layers["counts"] > 0).mean(axis=0)).ravel()
        keep = [g for g, f in zip([g for g in known if g in a.var_names], detected) if f >= 0.15][:4]
        top = sc.get.rank_genes_groups_df(a, group=ct)
        top = top[(top["pct_nz_group"] >= 0.3) & (top["logfoldchanges"] > 1)
                  & ~top["names"].str.match(r"^(IG[HKL]|JCHAIN|MT-|RP[SL]|ENSG|LINC)|-AS\d")]
        for g in top["names"]:
            if len(keep) >= 4:
                break
            if g not in keep and not any(g in v for v in genes.values()):
                keep.append(g)
        genes[ct] = keep
    marker_genes[key] = genes
    print(key, genes)


def draw_umap(ax, a, level, title, labelsize=13, size=6, wrap=False):
    if wrap:  # on-data labels broken at the underscores, so that they stay narrow
        a.obs["umap_label"] = a.obs[level].cat.rename_categories(lambda c: c.replace("_", "\n"))
        a.uns["umap_label_colors"] = a.uns[f"{level}_colors"]
        level = "umap_label"
    sc.pl.embedding(a, basis="umap_harmony", color=level, ax=ax, show=False, frameon=False, size=size,
                    title=title, legend_loc="on data", legend_fontsize=labelsize, legend_fontoutline=3)
    ax.set_aspect("equal")


def draw_dotplot(ax, a, level, genes, legend_width=1.8, legend=True):
    dp = sc.pl.DotPlot(a, genes, groupby=level, layer="lognorm", standard_scale="var", ax=ax)
    dp.legend(show=legend, colorbar_title="mean expression\n(scaled per gene)",
              size_title="fraction of cells\nexpressing (%)", width=legend_width)
    dp.make_figure()


def draw_marker(ax, a, gene, title=None):
    sc.pl.embedding(a, basis="umap_harmony", color=gene, layer="lognorm", ax=ax, show=False, frameon=False,
                    cmap="magma", size=4, title=title or gene, colorbar_loc=None)
    ax.set_aspect("equal")


# 1. presentation/annotation.pdf: one page per level, UMAP next to the dot plot, marker projections below
pdf = PdfPages(f"{out}/annotation.pdf")
for key, (a, level, title) in objects.items():
    genes = marker_genes[key]
    n_genes = sum(len(v) for v in genes.values())
    proj = [v[0] for v in genes.values() if v]  # first marker of each type
    ncol = 4
    nrow = int(np.ceil((len(proj) + 1) / ncol))  # + the cell type UMAP for reference
    umap_w, dot_w = 7.0, 0.5 * n_genes + 4.5  # dot plot width scales with the number of genes
    width = max(umap_w + dot_w, ncol * 4.2)
    fig = plt.figure(figsize=(width, 6.5 + 3.6 * nrow))
    outer = fig.add_gridspec(2, 1, height_ratios=[6.5, 3.6 * nrow], hspace=0.35)  # room for the gene labels
    top = outer[0].subgridspec(1, 2, width_ratios=[umap_w, dot_w], wspace=0.3)  # room for the dot plot row names
    draw_umap(fig.add_subplot(top[0]), a, level, f"{title} ({a.n_obs:,} cells)")
    draw_dotplot(fig.add_subplot(top[1]), a, level, genes)
    bottom = outer[1].subgridspec(nrow, ncol, wspace=0.05, hspace=0.25)
    for k, g in enumerate(proj):
        draw_marker(fig.add_subplot(bottom[k // ncol, k % ncol]), a, g)
    k = len(proj)  # last panel: cell types, for comparison with the markers
    draw_umap(fig.add_subplot(bottom[k // ncol, k % ncol]), a, level, "cell types", labelsize=10, size=4, wrap=True)
    pdf.savefig(fig, bbox_inches="tight", dpi=300)  # dpi of the rasterised points
    fig.savefig(f"{preview}/annotation_{key}.png", dpi=80, bbox_inches="tight")
    plt.close(fig)
    print(key, "done:", a.n_obs, "cells; projected:", proj)
pdf.close()

# 2. presentation/annotation_A4_x2.pdf: paper figure at twice the A4 print area (360 x 490 mm, 16 pt
# text), to be scaled to 50% (180 x 245 mm, 8 pt). Page 1: UMAP + dot plot for each level (A-H);
# page 2: marker projections (I-L)
mm = 1 / 25.4
a4_x2 = (2 * 180 * mm, 2 * 245 * mm)
letters = iter("ABCDEFGHIJKL")


def tag(ax, letter):
    ax.text(-0.02, 1.02, letter, transform=ax.transAxes, fontsize=22, fontweight="bold", va="bottom", ha="right")


pdf = PdfPages(f"{out}/annotation_A4_x2.pdf")
fig = plt.figure(figsize=a4_x2)
n_types = [len(marker_genes[k]) for k in objects]
rows = fig.add_gridspec(len(objects), 1, height_ratios=[3 + n for n in n_types], hspace=0.45)
for r, (key, (a, level, title)) in enumerate(objects.items()):
    row = rows[r].subgridspec(1, 2, width_ratios=[1, 3], wspace=0.55)
    ax_umap = fig.add_subplot(row[0])
    draw_umap(ax_umap, a, level, f"{title} ({a.n_obs:,} cells)", labelsize=11, size=3, wrap=True)
    tag(ax_umap, next(letters))
    ax_dot = fig.add_subplot(row[1])
    # same scales in every row (fraction 0-100%, scaled mean 0-1): legend only in the first row. Genes
    # as one list ordered by cell type, without the group headers (they repeat the row names)
    flat = list(dict.fromkeys(g for v in marker_genes[key].values() for g in v))
    draw_dotplot(ax_dot, a, level, flat, legend_width=2.2, legend=(r == 0))
    tag(ax_dot, next(letters))
pdf.savefig(fig, bbox_inches="tight", dpi=300)  # dpi of the rasterised points
fig.savefig(f"{preview}/annotation_A4_x2_p1.png", dpi=60, bbox_inches="tight")
plt.close(fig)

ncol = 7  # 7 columns: one row per level except Immune (7 markers + cell types)
proj = {key: [v[0] for v in marker_genes[key].values() if v] for key in objects}
nrows = {key: int(np.ceil((len(p) + 1) / ncol)) for key, p in proj.items()}  # + the cell type UMAP
# height from the content (equal-aspect panels are short), within the A4 print area
fig = plt.figure(figsize=(a4_x2[0], min(a4_x2[1], 2.6 * sum(nrows.values()) + 1)))
blocks = fig.add_gridspec(len(objects), 1, height_ratios=list(nrows.values()), hspace=0.3)
for b, (key, (a, level, title)) in enumerate(objects.items()):
    grid = blocks[b].subgridspec(nrows[key], ncol, wspace=0.1, hspace=0.3)
    for k, g in enumerate(proj[key]):
        ax = fig.add_subplot(grid[k // ncol, k % ncol])
        draw_marker(ax, a, g)
        if k == 0:
            tag(ax, next(letters))
            ax.text(-0.02, 1.25, title, transform=ax.transAxes, fontsize=18, ha="left", va="bottom")
    k = len(proj[key])  # last panel: cell types, for comparison with the markers
    draw_umap(fig.add_subplot(grid[k // ncol, k % ncol]), a, level, "cell types", labelsize=9, size=2, wrap=True)
pdf.savefig(fig, bbox_inches="tight", dpi=300)  # dpi of the rasterised points
fig.savefig(f"{preview}/annotation_A4_x2_p2.png", dpi=60, bbox_inches="tight")
plt.close(fig)
pdf.close()
