import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings("ignore")

# ── LOAD DATA ────────────────────────────────────────────
df = pd.read_csv(r"C:\Users\arjun\OneDrive\Desktop\arjun project\arjun project\main folder\cleaned_data.csv")

print("=" * 55)
print("   STEP 4 — FEATURE ENGINEERING + REGRESSION MODEL")
print("=" * 55)

# ════════════════════════════════════════════════════════
# PART A — FEATURE ENGINEERING
# ════════════════════════════════════════════════════════
print("\n[1/5] Engineering features...")

# Sort so lag features are computed correctly
df = df.sort_values(["Country Name", "Year"]).reset_index(drop=True)

# Feature 1 — Lagged Debt (debt from previous year affects growth this year)
df["Debt_to_GDP_Lag1"] = df.groupby("Country Name")["Debt_to_GDP"].shift(1)

# Feature 2 — Debt change year over year (is debt rising or falling?)
df["Debt_Change"] = df.groupby("Country Name")["Debt_to_GDP"].diff()

# Feature 3 — High debt flag (commonly used threshold in economics literature)
df["High_Debt_Flag"] = (df["Debt_to_GDP"] > 90).astype(int)

# Feature 4 — Debt service burden category
df["Debt_Service_Flag"] = (df["Debt_Service"] > 10).astype(int)

# Feature 5 — Decade grouping (to capture structural shifts)
df["Decade"] = pd.cut(df["Year"],
                      bins=[1999, 2009, 2019, 2023],
                      labels=["2000s", "2010s", "2020s"])

# Encode income group as numeric
income_map = {
    "Low income"         : 1,
    "Lower middle income": 2,
    "Upper middle income": 3,
    "High income"        : 4
}
df["Income_Numeric"] = df["IncomeGroup"].map(income_map)

print("   New features created:")
new_features = ["Debt_to_GDP_Lag1", "Debt_Change",
                "High_Debt_Flag", "Debt_Service_Flag", "Income_Numeric"]
print("  ", new_features)

# ════════════════════════════════════════════════════════
# PART B — PREPARE DATA FOR REGRESSION
# TARGET: GDP_Growth
# FEATURES: debt indicators + income level
# ════════════════════════════════════════════════════════
print("\n[2/5] Preparing regression dataset...")

features = [
    "Debt_to_GDP",
    "Debt_to_GDP_Lag1",
    "Debt_Change",
    "Debt_Service",
    "High_Debt_Flag",
    "Debt_Service_Flag",
    "Income_Numeric"
]
target = "GDP_Growth"

# Drop rows with any missing value in features or target
model_df = df[features + [target]].dropna()
print(f"   Rows available for modeling: {len(model_df)}")

X = model_df[features]
y = model_df[target]

# ── SCALE FEATURES ───────────────────────────────────────
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)
X_scaled = pd.DataFrame(X_scaled, columns=features)

# ── TRAIN / TEST SPLIT ───────────────────────────────────
X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y, test_size=0.2, random_state=42
)
print(f"   Train size: {len(X_train)} | Test size: {len(X_test)}")

# ════════════════════════════════════════════════════════
# PART C — MODEL 1: LINEAR REGRESSION
# ════════════════════════════════════════════════════════
print("\n[3/5] Training Linear Regression...")

lr = LinearRegression()
lr.fit(X_train, y_train)
y_pred_lr = lr.predict(X_test)

r2_lr  = r2_score(y_test, y_pred_lr)
mae_lr = mean_absolute_error(y_test, y_pred_lr)
rmse_lr = np.sqrt(mean_squared_error(y_test, y_pred_lr))
cv_lr  = cross_val_score(lr, X_scaled, y, cv=5, scoring="r2").mean()

print(f"   R²        : {r2_lr:.4f}")
print(f"   MAE       : {mae_lr:.4f}")
print(f"   RMSE      : {rmse_lr:.4f}")
print(f"   CV R² (5-fold): {cv_lr:.4f}")

# ════════════════════════════════════════════════════════
# PART D — MODEL 2: RANDOM FOREST REGRESSOR
# ════════════════════════════════════════════════════════
print("\n[4/5] Training Random Forest...")

rf = RandomForestRegressor(n_estimators=200, random_state=42, n_jobs=-1)
rf.fit(X_train, y_train)
y_pred_rf = rf.predict(X_test)

r2_rf  = r2_score(y_test, y_pred_rf)
mae_rf = mean_absolute_error(y_test, y_pred_rf)
rmse_rf = np.sqrt(mean_squared_error(y_test, y_pred_rf))
cv_rf  = cross_val_score(rf, X_scaled, y, cv=5, scoring="r2").mean()

print(f"   R²        : {r2_rf:.4f}")
print(f"   MAE       : {mae_rf:.4f}")
print(f"   RMSE      : {rmse_rf:.4f}")
print(f"   CV R² (5-fold): {cv_rf:.4f}")

# ════════════════════════════════════════════════════════
# PART E — PLOTS
# ════════════════════════════════════════════════════════
print("\n[5/5] Generating plots...")
sns.set_theme(style="whitegrid")

# -- Plot 1: Actual vs Predicted (both models side by side)
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle("Actual vs Predicted GDP Growth", fontsize=15, fontweight="bold")

for ax, y_pred, title, color in zip(
    axes,
    [y_pred_lr, y_pred_rf],
    ["Linear Regression", "Random Forest"],
    ["steelblue", "coral"]
):
    ax.scatter(y_test, y_pred, alpha=0.4, s=20, color=color)
    mn = min(y_test.min(), y_pred.min())
    mx = max(y_test.max(), y_pred.max())
    ax.plot([mn, mx], [mn, mx], "k--", linewidth=1.5, label="Perfect fit")
    ax.set_xlabel("Actual GDP Growth (%)")
    ax.set_ylabel("Predicted GDP Growth (%)")
    ax.set_title(f"{title}\nR² = {r2_score(y_test, y_pred):.3f}")
    ax.legend()

plt.tight_layout()
plt.savefig("plot6_actual_vs_predicted.png", dpi=150)
plt.show()

# -- Plot 2: Feature Importance (Random Forest)
fig, ax = plt.subplots(figsize=(10, 6))
importances = pd.Series(rf.feature_importances_, index=features).sort_values()
colors_bar = ["#e74c3c" if i == importances.idxmax() else "steelblue"
              for i in importances.index]
importances.plot(kind="barh", ax=ax, color=colors_bar, edgecolor="white")
ax.set_title("Feature Importance — Random Forest\n(Which debt indicators matter most for GDP Growth?)",
             fontsize=13, fontweight="bold")
ax.set_xlabel("Importance Score")
plt.tight_layout()
plt.savefig("plot7_feature_importance.png", dpi=150)
plt.show()

# -- Plot 3: Model Comparison Bar Chart
fig, ax = plt.subplots(figsize=(8, 5))
metrics = ["R²", "MAE", "RMSE"]
lr_scores = [r2_lr, mae_lr, rmse_lr]
rf_scores = [r2_rf, mae_rf, rmse_rf]

x = np.arange(len(metrics))
width = 0.35
ax.bar(x - width/2, lr_scores, width, label="Linear Regression", color="steelblue")
ax.bar(x + width/2, rf_scores, width, label="Random Forest",      color="coral")
ax.set_xticks(x)
ax.set_xticklabels(metrics)
ax.set_title("Model Comparison", fontsize=14, fontweight="bold")
ax.legend()
plt.tight_layout()
plt.savefig("plot8_model_comparison.png", dpi=150)
plt.show()

# ════════════════════════════════════════════════════════
# FINAL SUMMARY
# ════════════════════════════════════════════════════════
print("\n" + "=" * 55)
print("              MODEL COMPARISON SUMMARY")
print("=" * 55)
print(f"{'Metric':<20} {'Linear Reg':>15} {'Random Forest':>15}")
print("-" * 55)
print(f"{'R²':<20} {r2_lr:>15.4f} {r2_rf:>15.4f}")
print(f"{'MAE':<20} {mae_lr:>15.4f} {mae_rf:>15.4f}")
print(f"{'RMSE':<20} {rmse_lr:>15.4f} {rmse_rf:>15.4f}")
print(f"{'CV R² (5-fold)':<20} {cv_lr:>15.4f} {cv_rf:>15.4f}")
print("=" * 55)

# Save model-ready data for next step (clustering)
df.to_csv("featured_data.csv", index=False)
