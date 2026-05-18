import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings("ignore")

# ── LOAD CLEANED DATA ────────────────────────────────────
df = pd.read_csv(r"C:\Users\arjun\OneDrive\Desktop\arjun project\arjun project\main folder\cleaned_data.csv")

# For EDA we work with rows that have at least debt + one outcome variable
df_eda = df.dropna(subset=["Debt_to_GDP", "GDP_Growth"]).copy()
df_eda2 = df.dropna(subset=["Debt_Service", "Unemployment"]).copy()

print(f"Rows available for Debt vs GDP analysis     : {len(df_eda)}")
print(f"Rows available for DebtService vs Unemployment: {len(df_eda2)}")

sns.set_theme(style="whitegrid", palette="muted")

# ════════════════════════════════════════════════════════
# PLOT 1 — Distribution of all 4 indicators
# ════════════════════════════════════════════════════════
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle("Distribution of Key Indicators (2000–2022)", fontsize=16, fontweight="bold")

indicators = ["Debt_to_GDP", "Debt_Service", "GDP_Growth", "Unemployment"]
colors     = ["steelblue", "coral", "mediumseagreen", "mediumpurple"]

for ax, col, color in zip(axes.flatten(), indicators, colors):
    data = df[col].dropna()
    ax.hist(data, bins=40, color=color, edgecolor="white", alpha=0.85)
    ax.axvline(data.mean(),   color="black", linestyle="--", linewidth=1.5, label=f"Mean: {data.mean():.1f}")
    ax.axvline(data.median(), color="red",   linestyle=":",  linewidth=1.5, label=f"Median: {data.median():.1f}")
    ax.set_title(col.replace("_", " "), fontsize=13)
    ax.set_xlabel("Value")
    ax.set_ylabel("Frequency")
    ax.legend(fontsize=9)

plt.tight_layout()
plt.savefig("plot1_distributions.png", dpi=150)
plt.show()
print("✅ Plot 1 saved")

# ════════════════════════════════════════════════════════
# PLOT 2 — Debt to GDP vs GDP Growth (Scatter)
# ════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(10, 6))

# Color by income group if available
if "IncomeGroup" in df_eda.columns:
    groups = df_eda["IncomeGroup"].dropna().unique()
    palette = sns.color_palette("Set2", len(groups))
    for grp, color in zip(groups, palette):
        subset = df_eda[df_eda["IncomeGroup"] == grp]
        ax.scatter(subset["Debt_to_GDP"], subset["GDP_Growth"],
                   alpha=0.4, s=15, color=color, label=grp)
    ax.legend(title="Income Group", fontsize=8, title_fontsize=9)
else:
    ax.scatter(df_eda["Debt_to_GDP"], df_eda["GDP_Growth"],
               alpha=0.4, s=15, color="steelblue")

# Trend line
m, b = np.polyfit(df_eda["Debt_to_GDP"], df_eda["GDP_Growth"], 1)
x_line = np.linspace(df_eda["Debt_to_GDP"].min(), df_eda["Debt_to_GDP"].max(), 200)
ax.plot(x_line, m * x_line + b, color="red", linewidth=2, label=f"Trend (slope={m:.3f})")

ax.set_title("Sovereign Debt-to-GDP vs GDP Growth Rate", fontsize=14, fontweight="bold")
ax.set_xlabel("Debt-to-GDP Ratio (%)")
ax.set_ylabel("GDP Growth Rate (%)")
ax.axhline(0, color="black", linewidth=0.8, linestyle="--")
ax.legend()
plt.tight_layout()
plt.savefig("plot2_debt_vs_gdp.png", dpi=150)
plt.show()
print("✅ Plot 2 saved")

# ════════════════════════════════════════════════════════
# PLOT 3 — Debt Service vs Unemployment (Scatter)
# ════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(10, 6))

ax.scatter(df_eda2["Debt_Service"], df_eda2["Unemployment"],
           alpha=0.4, s=15, color="coral")

m2, b2 = np.polyfit(df_eda2["Debt_Service"], df_eda2["Unemployment"], 1)
x_line2 = np.linspace(df_eda2["Debt_Service"].min(), df_eda2["Debt_Service"].max(), 200)
ax.plot(x_line2, m2 * x_line2 + b2, color="darkred", linewidth=2, label=f"Trend (slope={m2:.3f})")

ax.set_title("Debt Service (% of GNI) vs Unemployment Rate", fontsize=14, fontweight="bold")
ax.set_xlabel("Debt Service (% of GNI)")
ax.set_ylabel("Unemployment Rate (%)")
ax.legend()
plt.tight_layout()
plt.savefig("plot3_debtservice_vs_unemployment.png", dpi=150)
plt.show()
print("✅ Plot 3 saved")

# ════════════════════════════════════════════════════════
# PLOT 4 — Average Debt-to-GDP over time by Income Group
# ════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(12, 6))

if "IncomeGroup" in df.columns:
    trend = df.dropna(subset=["Debt_to_GDP", "IncomeGroup"]) \
              .groupby(["Year", "IncomeGroup"])["Debt_to_GDP"] \
              .mean().reset_index()

    for grp in trend["IncomeGroup"].unique():
        subset = trend[trend["IncomeGroup"] == grp]
        ax.plot(subset["Year"], subset["Debt_to_GDP"], marker="o", markersize=3, label=grp)

ax.set_title("Average Debt-to-GDP Ratio Over Time by Income Group", fontsize=14, fontweight="bold")
ax.set_xlabel("Year")
ax.set_ylabel("Average Debt-to-GDP (%)")
ax.legend(title="Income Group", fontsize=9)
ax.axvline(2020, color="red", linestyle="--", linewidth=1.5, label="COVID-19 (2020)")
plt.tight_layout()
plt.savefig("plot4_debt_trend_by_income.png", dpi=150)
plt.show()
print("✅ Plot 4 saved")

# ════════════════════════════════════════════════════════
# PLOT 5 — Correlation Heatmap
# ════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(8, 6))

corr = df[indicators].corr()
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm",
            linewidths=0.5, ax=ax, annot_kws={"size": 12})
ax.set_title("Correlation Matrix — Key Indicators", fontsize=14, fontweight="bold")
plt.tight_layout()
plt.savefig("plot5_correlation_heatmap.png", dpi=150)
plt.show()
print("✅ Plot 5 saved")

# ════════════════════════════════════════════════════════
# SUMMARY STATISTICS
# ════════════════════════════════════════════════════════
print("\n📊 Summary Statistics:")
print(df[indicators].describe().round(2))