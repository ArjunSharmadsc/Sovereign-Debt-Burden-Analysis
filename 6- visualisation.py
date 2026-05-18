import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns
import warnings
warnings.filterwarnings("ignore")

df = pd.read_csv(r"C:\Users\arjun\OneDrive\Desktop\arjun project\arjun project\main folder\featured_data.csv")
country_df = pd.read_csv(r"C:\Users\arjun\OneDrive\Desktop\arjun project\arjun project\main folder\clustered_countries.csv")

print("=" * 55)
print("      STEP 6 — FINAL DASHBOARD VISUALIZATIONS")
print("=" * 55)

sns.set_theme(style="whitegrid", palette="muted")

# ════════════════════════════════════════════════════════
# DASHBOARD 1 — SDG-8 Debt Risk Overview (4-panel)
# ════════════════════════════════════════════════════════
fig = plt.figure(figsize=(18, 12))
fig.suptitle("SDG-8 Sovereign Debt Burden & Economic Growth Analysis\n(2000–2022)",
             fontsize=18, fontweight="bold", y=1.01)

gs = gridspec.GridSpec(2, 3, figure=fig, hspace=0.4, wspace=0.35)

# Panel 1 — GDP Growth by Risk Label (box plot)
ax1 = fig.add_subplot(gs[0, 0])
risk_order = ["🟢 Low Risk", "🟡 Moderate Risk", "🟠 High Risk", "🔴 Crisis Risk"]
colors_box = ["mediumseagreen", "gold", "darkorange", "crimson"]
data_box   = [country_df[country_df["Risk_Label"] == r]["GDP_Growth"].dropna()
              for r in risk_order]
bp = ax1.boxplot(data_box, patch_artist=True, notch=False)
for patch, color in zip(bp["boxes"], colors_box):
    patch.set_facecolor(color)
    patch.set_alpha(0.75)
ax1.set_xticklabels([r.split(" ", 1)[1] for r in risk_order], fontsize=7, rotation=15)
ax1.set_title("GDP Growth by Risk Group", fontweight="bold")
ax1.set_ylabel("GDP Growth (%)")
ax1.axhline(0, color="red", linestyle="--", linewidth=1)

# Panel 2 — Unemployment by Risk Label
ax2 = fig.add_subplot(gs[0, 1])
data_unem = [country_df[country_df["Risk_Label"] == r]["Unemployment"].dropna()
             for r in risk_order]
bp2 = ax2.boxplot(data_unem, patch_artist=True)
for patch, color in zip(bp2["boxes"], colors_box):
    patch.set_facecolor(color)
    patch.set_alpha(0.75)
ax2.set_xticklabels([r.split(" ", 1)[1] for r in risk_order], fontsize=7, rotation=15)
ax2.set_title("Unemployment by Risk Group", fontweight="bold")
ax2.set_ylabel("Unemployment Rate (%)")

# Panel 3 — Country count per risk group (bar)
ax3 = fig.add_subplot(gs[0, 2])
counts = country_df["Risk_Label"].value_counts().reindex(risk_order)
ax3.bar(range(len(risk_order)), counts.values,
        color=colors_box, edgecolor="white", alpha=0.85)
ax3.set_xticks(range(len(risk_order)))
ax3.set_xticklabels([r.split(" ", 1)[1] for r in risk_order], fontsize=7, rotation=15)
ax3.set_title("Countries per Risk Group", fontweight="bold")
ax3.set_ylabel("Number of Countries")
for i, v in enumerate(counts.values):
    ax3.text(i, v + 0.3, str(v), ha="center", fontsize=10, fontweight="bold")

# Panel 4 — Global Debt-to-GDP trend (2000–2022)
ax4 = fig.add_subplot(gs[1, :2])
trend = df.dropna(subset=["Debt_to_GDP"]) \
          .groupby("Year")["Debt_to_GDP"].mean()
ax4.fill_between(trend.index, trend.values, alpha=0.3, color="steelblue")
ax4.plot(trend.index, trend.values, color="steelblue", linewidth=2.5, marker="o", markersize=4)
ax4.axvline(2008, color="orange", linestyle="--", linewidth=1.5, label="2008 Financial Crisis")
ax4.axvline(2020, color="red",    linestyle="--", linewidth=1.5, label="COVID-19 (2020)")
ax4.set_title("Global Average Debt-to-GDP Ratio Over Time", fontweight="bold")
ax4.set_xlabel("Year")
ax4.set_ylabel("Debt-to-GDP (%)")
ax4.legend(fontsize=9)

# Panel 5 — Income group distribution per cluster (stacked bar)
ax5 = fig.add_subplot(gs[1, 2])
income_cluster = pd.crosstab(country_df["Risk_Label"], country_df["IncomeGroup"])
income_cluster = income_cluster.reindex(risk_order)
income_cluster.plot(kind="bar", stacked=True, ax=ax5,
                    colormap="Set2", edgecolor="white")
ax5.set_title("Income Groups per Risk Cluster", fontweight="bold")
ax5.set_xlabel("")
ax5.set_ylabel("Number of Countries")
ax5.set_xticklabels([r.split(" ", 1)[1] for r in risk_order],
                    rotation=15, fontsize=7)
ax5.legend(title="Income Group", fontsize=7, title_fontsize=8)

plt.savefig("dashboard_final.png", dpi=150, bbox_inches="tight")
plt.show()
print("✅ Final dashboard saved as dashboard_final.png")

# ════════════════════════════════════════════════════════
# DASHBOARD 2 — Top 20 Highest Debt Countries (bar chart)
# ════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(14, 8))

top20 = country_df.nlargest(20, "Debt_to_GDP")
bar_colors = top20["Risk_Label"].map({
    "🟢 Low Risk"      : "mediumseagreen",
    "🟡 Moderate Risk" : "gold",
    "🟠 High Risk"     : "darkorange",
    "🔴 Crisis Risk"   : "crimson"
})

bars = ax.barh(top20["Country Name"], top20["Debt_to_GDP"],
               color=bar_colors, edgecolor="white", alpha=0.9)
ax.axvline(90, color="red", linestyle="--", linewidth=1.5,
           label="90% Danger Threshold")
ax.set_title("Top 20 Countries by Average Debt-to-GDP (2000–2022)",
             fontsize=14, fontweight="bold")
ax.set_xlabel("Average Debt-to-GDP Ratio (%)")
ax.invert_yaxis()
ax.legend(fontsize=10)

# Add value labels
for bar, val in zip(bars, top20["Debt_to_GDP"]):
    ax.text(val + 1, bar.get_y() + bar.get_height()/2,
            f"{val:.1f}%", va="center", fontsize=9)

plt.tight_layout()
plt.savefig("dashboard_top20_debt.png", dpi=150)
plt.show()
print("✅ Top 20 debt chart saved")

# ════════════════════════════════════════════════════════
# FINAL FINDINGS PRINT
# ════════════════════════════════════════════════════════
print("\n" + "=" * 55)
print("         KEY FINDINGS — SDG-8 ANALYSIS")
print("=" * 55)

for label in risk_order:
    sub = country_df[country_df["Risk_Label"] == label]
    print(f"\n{label} ({len(sub)} countries)")
    print(f"   Avg Debt-to-GDP : {sub['Debt_to_GDP'].mean():.1f}%")
    print(f"   Avg GDP Growth  : {sub['GDP_Growth'].mean():.2f}%")
    print(f"   Avg Unemployment: {sub['Unemployment'].mean():.2f}%")