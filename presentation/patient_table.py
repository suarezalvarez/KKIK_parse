# Patient overview table of the Parse cohort: one row per patient, with the per-visit
# evolution of the inflammation status of the biopsies, the endoscopic Mayo sub-score, serum albumin
# and days from admission.
# Clinical values: ../../KKIK_crossmodalities/metadata/KKIK_samples_all_modalities.csv
# (sample metadata source of truth). Run from the project root:
#   ~/minstallation/.venvs/KKIK_parse/bin/python presentation/patient_table.py
import pandas as pd
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = "Nimbus sans"
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["pdf.fonttype"] = 42

parse_samples = pd.read_csv("8_composition/outputs/files/samples.csv", index_col=0).index
m = pd.read_csv("../../KKIK_crossmodalities/metadata/KKIK_samples_all_modalities.csv")
m = m[m["modality"] == "scRNAseq_PARSE"].copy()
m["sample"] = m["sample_id"].replace({"KS2015_T3_1": "KS2015_T3"})  # Parse sample name
m = m[m["sample"].isin(parse_samples)]
for col in ["visit_date", "baseline_date", "colectomy_date"]:
    m[col] = pd.to_datetime(m[col])
m["day"] = (m["visit_date"] - m["baseline_date"]).dt.days
# Mayo sub-score of the biopsied segment (sigmoid, or rectum for the post-colectomy stump);
# none for the colectomy specimen (no endoscopy)
m["mayo"] = m["endo_desc_sigmoid"].where(m["region"] == "sigmoid_colon", m["endo_rectum"])
m.loc[m["colectomy_specimen_master"], "mayo"] = None


def fmt(x):
    if pd.isna(x):
        return "–"
    try:
        return f"{float(x):g}"
    except ValueError:
        return str(x)


rows = []
for pid, d in m.groupby("patient_id"):
    visits = d.sort_values("visit_date").groupby("visit_date", sort=True).first()
    # inflammation status of the biopsies of each visit: I, N, or I+N when both were taken that day
    infl = d.groupby("visit_date", sort=True)["inflammation"].agg(
        lambda x: "+".join(sorted({"inflamed": "I", "non_inflamed": "N"}[i] for i in x)))
    tags = ["C" if s else ("P" if a else "") for s, a in zip(visits["colectomy_specimen_master"], visits["after_colectomy"])]
    days = [f"{v}{f' ({t})' if t else ''}" for v, t in zip(visits["day"], tags)]
    had_colectomy = d["colectomy_date"].notna().any()
    # colectomy day: the specimen visit when profiled (KS2015: colectomy_date differs from the
    # specimen date, see KKIK_crossmodalities/FINDINGS.md), otherwise colectomy_date
    if d["colectomy_specimen_master"].any():
        col_day = d.loc[d["colectomy_specimen_master"], "day"].iloc[0]
    elif had_colectomy:
        col_day = (d["colectomy_date"].iloc[0] - d["baseline_date"].iloc[0]).days
    rows.append({
        "Patient": pid,
        "Response": "Responder" if d["response_group"].iloc[0] == "responder" else "Non-responder",
        "Samples (visits)": f"{len(d)} ({len(visits)})",
        "Colectomy": f"Yes (day {col_day})" if had_colectomy else "No",
        "Inflammation": " → ".join(infl),
        "Mayo": " → ".join(fmt(x) for x in visits["mayo"]),
        "Albumin (g/L)": " → ".join(fmt(x) for x in visits["albumin"]),
        "Days from admission": " → ".join(days),
    })
table = pd.DataFrame(rows)
table = table.sort_values(["Response", "Patient"], ascending=[False, True], key=lambda s: s if s.name != "Response" else s.eq("Responder"))
table.to_csv("presentation/patient_table.csv", index=False)
table.to_excel("presentation/patient_table.xlsx", index=False)
print(table.to_string(index=False))

note = (
    "One value per visit (same-day biopsies pooled). Inflammation: I inflamed, N non-inflamed, I+N both biopsied that day. Mayo: endoscopic sub-score of the biopsied segment "
    "(sigmoid; rectum after colectomy).\nC: colectomy specimen; P: post-colectomy rectal stump. –: not available."
)
fig, ax = plt.subplots(figsize=(15, 0.42 * (len(table) + 1)))
ax.axis("off")
tab = ax.table(cellText=table.values, colLabels=table.columns, loc="upper center", cellLoc="center")
tab.auto_set_font_size(False)
tab.set_fontsize(12)
tab.scale(1, 1.6)
tab.auto_set_column_width(list(range(table.shape[1])))
for (r, c), cell in tab.get_celld().items():
    cell.set_edgecolor("lightgrey")
    if r == 0:
        cell.set_text_props(weight="bold")
# footnote right under the table, aligned with its left edge
fig.canvas.draw()
box = tab.get_window_extent().transformed(fig.transFigure.inverted())
fig.text(box.x0, box.y0 - 0.03, note, ha="left", va="top", fontsize=10)
fig.savefig("presentation/patient_table.pdf", bbox_inches="tight")
fig.savefig("presentation/patient_table.png", dpi=200, bbox_inches="tight")
