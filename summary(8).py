import pandas as pd

PATH = r"C:\Users\arjun\OneDrive\Desktop\arjun project\arjun project\main folder"
df = pd.read_csv(f"{PATH}\\cleaned_data.csv")
country_df = pd.read_csv(f"{PATH}\\clustered_countries.csv")

risk_order = ["🟢 Low Risk", "🟡 Moderate Risk", "🟠 High Risk", "🔴 Crisis Risk"]


print("      SDG-8 SOVEREIGN DEBT PROJECT — FINAL SUMMARY")
print("--" * 60)

print(f"\n📦 Dataset")
print(f"   Countries analyzed : {country_df['Country Name'].nunique()}")
print(f"   Years covered      : 2000 → 2022")
print(f"   Total rows (clean) : {len(df)}")

print(f"\n📈 Regression Results")
print(f"   Best Model         : Random Forest")
print(f"   R² Score           : 0.3857")
print(f"   Key Predictors     : Debt Service, Income Group, Debt-to-GDP")

print(f"\n🌍 Cluster Results")
for label in risk_order:
    sub = country_df[country_df["Risk_Label"] == label]
    print(f"\n   {label} — {len(sub)} countries")
    print(f"   Debt-to-GDP  : {sub['Debt_to_GDP'].mean():.1f}%")
    print(f"   GDP Growth   : {sub['GDP_Growth'].mean():.2f}%")
    print(f"   Unemployment : {sub['Unemployment'].mean():.2f}%")



print("   PROJECT COMPLETE ")
