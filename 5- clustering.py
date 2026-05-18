import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
import warnings
warnings.filterwarnings("ignore")

df = pd.read_csv(r"C:\Users\arjun\OneDrive\Desktop\arjun project\arjun project\main folder\cleaned_data.csv")

print("=" * 55)
print("      STEP 5 — COUNTRY RISK CLUSTERING")
print("=" * 55)

# ════════════════════════════════════════════════════════
# PART A — PREPARE COUNTRY-LEVEL SNAPSHOT
# We average each indicator per country across all years
# so each country becomes one row for clustering
# ════════════════════════════════════════════════════════
print("\n[1/5] Building country-level snapshot...")

cluster_cols = ["Debt_to_GDP", "Debt_Service", "GDP_Growth", "Unemployment"]

country_df = df.groupby(["Country Name", "Country Code", "IncomeGroup"])[cluster_cols] \
               .mean().reset_index()

country_df.dropna(subset=cluster_cols, inplace=True)
country_df.reset_index(drop=True, inplace=True)

print(f"   Countries available for clustering: {len(country_df)}")

# ════════════════════════════════════════════════════════
# PART B — SCALE FEATURES
# ════════════════════════════════════════════════════════
scaler = StandardScaler()
X = scaler.fit_transform(country_df[cluster_cols])

# ════════════════════════════════════════════════════════
# PART C — FIND OPTIMAL K (ELBOW + SILHOUETTE)
# ════════════════════════════════════════════════════════
print("\n[2/5] Finding optimal number of clusters...")

inertias    = []
sil_scores  = []
k_range     = range(2, 10)

for k in k_range:
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    km.fit(X)
    inertias.append(km.inertia_)
    sil_scores.append(silhouette_score(X, km.labels_))
    print(f"   k={k}  |  Inertia: {km.inertia_:.1f}  |  Silhouette: {silhouette_score(X, km.labels_):.4f}")

# Plot Elbow + Silhouette side by side
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle("Finding Optimal Number of Clusters", fontsize=14, fontweight="bold")

axes[0].plot(k_range, inertias, marker="o", color="steelblue", linewidth=2)
axes[0].set_title("Elbow Method")
axes[0].set_xlabel("Number of Clusters (k)")
axes[0].set_ylabel("Inertia")

axes[1].plot(k_range, sil_scores, marker="s", color="coral", linewidth=2)
axes[1].set_title("Silhouette Score")
axes[1].set_xlabel("Number of Clusters (k)")
axes[1].set_ylabel("Silhouette Score (higher = better)")

plt.tight_layout()
plt.savefig("plot9_elbow_silhouette.png", dpi=150)
plt.show()
print("✅ Plot 9 saved")

# ════════════════════════════════════════════════════════
# PART D — FIT FINAL K-MEANS (k=4)
# 4 clusters maps nicely to Low/Mid/High/Crisis risk
# ════════════════════════════════════════════════════════
print("\n[3/5] Fitting KMeans with k=4...")

km_final = KMeans(n_clusters=4, random_state=42, n_init=10)
country_df["Cluster"] = km_final.fit_predict(X)

# ── NAME THE CLUSTERS based on debt + growth profile ────
cluster_summary = country_df.groupby("Cluster")[cluster_cols].mean().round(2)
print("\n   Cluster Profiles (mean values):")
print(cluster_summary)

# Map cluster numbers to risk labels based on Debt_to_GDP ranking
debt_rank = cluster_summary["Debt_to_GDP"].rank().astype(int)
label_map = {
    debt_rank.idxmin(): "🟢 Low Risk",
    debt_rank.nsmallest(2).index[-1]: "🟡 Moderate Risk",
    debt_rank.nlargest(2).index[-1]: "🟠 High Risk",
    debt_rank.idxmax(): "🔴 Crisis Risk"
}
country_df["Risk_Label"] = country_df["Cluster"].map(label_map)

print("\n   Risk Label Mapping:")
for k, v in label_map.items():
    print(f"   Cluster {k} → {v}")

# ════════════════════════════════════════════════════════
# PART E — PCA VISUALIZATION (2D cluster plot)
# ════════════════════════════════════════════════════════
print("\n[4/5] Generating cluster plots...")

pca = PCA(n_components=2, random_state=42)
X_pca = pca.fit_transform(X)
country_df["PCA1"] = X_pca[:, 0]
country_df["PCA2"] = X_pca[:, 1]

explained = pca.explained_variance_ratio_ * 100

fig, ax = plt.subplots(figsize=(12, 8))
colors = {"🟢 Low Risk": "mediumseagreen",
          "🟡 Moderate Risk": "gold",
          "🟠 High Risk": "darkorange",
          "🔴 Crisis Risk": "crimson"}

for label, color in colors.items():
    subset = country_df[country_df["Risk_Label"] == label]
    ax.scatter(subset["PCA1"], subset["PCA2"],
               label=f"{label} (n={len(subset)})",
               color=color, s=80, alpha=0.8, edgecolors="white", linewidth=0.5)

# Annotate some notable countries
notable = ["United States", "Japan", "India", "China",
           "Greece", "Venezuela, RB", "Nigeria", "Germany"]
for _, row in country_df[country_df["Country Name"].isin(notable)].iterrows():
    ax.annotate(row["Country Name"],
                (row["PCA1"], row["PCA2"]),
                fontsize=7, alpha=0.85,
                xytext=(5, 5), textcoords="offset points")

ax.set_title("Country Debt-Risk Clusters (PCA Projection)",
             fontsize=14, fontweight="bold")
ax.set_xlabel(f"PCA Component 1 ({explained[0]:.1f}% variance)")
ax.set_ylabel(f"PCA Component 2 ({explained[1]:.1f}% variance)")
ax.legend(title="Risk Category", fontsize=9)
plt.tight_layout()
plt.savefig("plot10_pca_clusters.png", dpi=150)
plt.show()
print("✅ Plot 10 saved")

# ════════════════════════════════════════════════════════
# PART F — CLUSTER PROFILE HEATMAP
# ════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(10, 5))

heatmap_data = country_df.groupby("Risk_Label")[cluster_cols].mean().round(2)
sns.heatmap(heatmap_data, annot=True, fmt=".2f", cmap="RdYlGn_r",
            linewidths=0.5, ax=ax, annot_kws={"size": 11})
ax.set_title("Cluster Risk Profile Heatmap\n(Average indicators per risk group)",
             fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig("plot11_cluster_heatmap.png", dpi=150)
plt.show()
print("✅ Plot 11 saved")

# ════════════════════════════════════════════════════════
# PART G — TOP 10 CRISIS RISK COUNTRIES
# ════════════════════════════════════════════════════════
print("\n[5/5] Top countries by risk category:")

crisis = country_df[country_df["Risk_Label"] == "🔴 Crisis Risk"] \
         .sort_values("Debt_to_GDP", ascending=False)

print(f"\n🔴 Crisis Risk Countries (Top 15 by Debt-to-GDP):")
print(crisis[["Country Name", "IncomeGroup"] + cluster_cols]
      .head(15).to_string(index=False))

# Save for next step
country_df.to_csv("clustered_countries.csv", index=False)
print("\n💾 Saved clustered_countries.csv")

print("\n" + "=" * 55)
print("   CLUSTER SUMMARY")
print("=" * 55)
print(country_df.groupby("Risk_Label")[cluster_cols].mean().round(2))