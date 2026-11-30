# Heavy-chain constant gene counts per plasma cell from the 10X 1R1C immune object
# (../../KKIK_scRNAseq_1R1C, read only), for the plasma cell isotype comparison in
# 8_composition.qmd. Counts are the SoupX-corrected `counts` layer of the RNAqc assay.
# Run from the project root with the conda env `multiome`:
#   Rscript 8_composition/extract_1r1c_heavy_chains.R
suppressMessages(library(Seurat))
obj <- readRDS("../../KKIK_scRNAseq_1R1C/results/immune/02_clustering_annotation/immune.rds")
obj <- subset(obj, cells = colnames(obj)[startsWith(obj$CellType_2, "PC")])
genes <- c("IGHA1", "IGHA2", "IGHG1", "IGHG2", "IGHG3", "IGHG4", "IGHM")
cnt <- LayerData(obj, assay = "RNAqc", layer = "counts")[genes, ]
out <- cbind(obj@meta.data[, c("sample_id", "patient_timepoint", "region", "CellType_2", "CellType_2_isotype")],
             as.data.frame(t(as.matrix(cnt))))
dir.create("8_composition/outputs/files", recursive = TRUE, showWarnings = FALSE)
write.csv(out, "8_composition/outputs/files/1r1c_plasma_cell_heavy_chains.csv")
