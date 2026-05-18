import pandas as pd
import os

DATA_DIR = r"C:\Users\arjun\OneDrive\Desktop\arjun project\arjun project\main folder" # since script is inside the project folder
YEAR_START = 2000
YEAR_END = 2022

def load_wb_csv(filename, indicator_name):
    """
    World Bank CSVs have 4 junk header rows.
    This function skips them and extracts country + year columns cleanly.
    """
    path = os.path.join(DATA_DIR, filename)
    df = pd.read_csv(path, skiprows=4)

    # Keep only country name, country code, and year columns
    year_cols = [str(y) for y in range(YEAR_START, YEAR_END + 1)]
    keep_cols = ["Country Name", "Country Code"] + year_cols
    df = df[keep_cols]

    # Melt from wide format → long format
    # Before: one row per country, one column per year
    # After:  one row per country per year
    df = df.melt(
        id_vars=["Country Name", "Country Code"],
        value_vars=year_cols,
        var_name="Year",
        value_name=indicator_name
    )

    df["Year"] = df["Year"].astype(int)
    return df

# ── STEP 2: LOAD ALL 4 DATASETS ─────────────────────────
print("Loading datasets...")

debt_gdp   = load_wb_csv(r"C:\Users\arjun\OneDrive\Desktop\arjun project\arjun project\main folder\debt to gdp.csv",   "Debt_to_GDP")
debt_svc   = load_wb_csv(r"C:\Users\arjun\OneDrive\Desktop\arjun project\arjun project\main folder\debt service.csv",   "Debt_Service")
gdp_growth = load_wb_csv(r"C:\Users\arjun\OneDrive\Desktop\arjun project\arjun project\main folder\gdp growth.csv",     "GDP_Growth")
unemploy   = load_wb_csv(r"C:\Users\arjun\OneDrive\Desktop\arjun project\arjun project\main folder\unemployment.csv",   "Unemployment")

# ── STEP 3: MERGE ALL INTO ONE DATAFRAME ────────────────
print("Merging datasets...")

df = debt_gdp.merge(debt_svc,   on=["Country Name", "Country Code", "Year"]) \
             .merge(gdp_growth, on=["Country Name", "Country Code", "Year"]) \
             .merge(unemploy,   on=["Country Name", "Country Code", "Year"])

# ── STEP 4: LOAD COUNTRY METADATA (income groups) ───────
meta = pd.read_csv(os.path.join(DATA_DIR, "country_metadata.csv"))
meta = meta[["Country Code", "Region", "IncomeGroup"]].dropna()

df = df.merge(meta, on="Country Code", how="left")

# ── STEP 5: CLEAN ────────────────────────────────────────
print("Cleaning data...")

# Drop rows where ALL 4 indicators are missing (useless rows)
indicator_cols = ["Debt_to_GDP", "Debt_Service", "GDP_Growth", "Unemployment"]
df.dropna(subset=indicator_cols, how="all", inplace=True)

# Drop aggregates (World Bank includes regional/global aggregates we don't want)
aggregates = [
    "World", "High income", "Low income", "Middle income",
    "Lower middle income", "Upper middle income",
    "East Asia & Pacific", "Europe & Central Asia",
    "Latin America & Caribbean", "Middle East & North Africa",
    "North America", "South Asia", "Sub-Saharan Africa",
    "Euro area", "European Union", "OECD members"
]
df = df[~df["Country Name"].isin(aggregates)]

# Reset index
df.reset_index(drop=True, inplace=True)

# ── STEP 6: SUMMARY ──────────────────────────────────────
print("\n Cleaning complete!")
print(f"   Shape: {df.shape}")
print(f"   Countries: {df['Country Name'].nunique()}")
print(f"   Years: {df['Year'].min()} → {df['Year'].max()}")
print(f"\n   Missing values per column:")
print(df[indicator_cols].isnull().sum())
print("\nSample rows:")
print(df.head(10))

# ── STEP 7: SAVE CLEANED DATA ────────────────────────────
df.to_csv("cleaned_data.csv", index=False)
print("\n Saved as cleaned_data.csv")