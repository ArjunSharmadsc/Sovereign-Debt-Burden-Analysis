Sovereign Debt Burden & SDG-8 Progress Analysis

A Data Science project analyzing how sovereign debt levels and debt servicing costs
relate to GDP growth, unemployment, and economic well-being across 248 countries (2000–2022).
Aligned with UN Sustainable Development Goal 8 — Decent Work and Economic Growth.


Project Overview:
This project investigates a critical question in development economics:

Does sovereign debt burden prevent countries from achieving SDG-8 targets?

Using World Bank and ILO datasets, we apply data cleaning, exploratory analysis,
regression modeling, and unsupervised clustering to classify countries into debt-risk
tiers and generate actionable policy recommendations.

Research Questions:

Does higher sovereign debt suppress GDP per capita growth?
Do countries with heavy debt servicing show higher unemployment rates?
Which country clusters face the greatest risk of missing SDG-8 targets?
What role does income group play in determining debt vulnerability?


🗂️ Project Structure
sovereign_debt_project/
│
├── Raw Data (downloaded from World Bank)
│   ├── debt_to_gdp.csv           # Debt-to-GDP ratio (GC.DOD.TOTL.GD.ZS)
│   ├── debt_service.csv          # Debt service % of GNI (DT.TDS.DECT.GN.ZS)
│   ├── gdp_growth.csv            # GDP per capita growth (NY.GDP.PCAP.KD.ZG)
│   ├── unemployment.csv          # Unemployment rate (SL.UEM.TOTL.ZS)
│   └── country_metadata.csv      # Country income group & region metadata
│
├── Scripts (run in order)
│   ├── step2_cleaning.py         # Data loading, merging, cleaning
│   ├── step3_eda.py              # Exploratory Data Analysis + 5 plots
│   ├── step4_regression.py       # Feature engineering + ML models
│   ├── step5_clustering.py       # K-Means country risk clustering
│   ├── step6_visualization.py    # Final dashboards
│   ├── step7_report.py           # Auto-generates Word report (.docx)
│   └── step8_summary.py          # Final project summary printout
│
├── Generated CSV Files
│   ├── cleaned_data.csv          # Merged & cleaned dataset
│   ├── featured_data.csv         # Dataset with engineered features
│   └── clustered_countries.csv   # Countries with risk labels
│
├── Generated Charts
│   ├── plot1_distributions.png
│   ├── plot2_debt_vs_gdp.png
│   ├── plot3_debtservice_vs_unemployment.png
│   ├── plot4_debt_trend_by_income.png
│   ├── plot5_correlation_heatmap.png
│   ├── plot6_actual_vs_predicted.png
│   ├── plot7_feature_importance.png
│   ├── plot8_model_comparison.png
│   ├── plot9_elbow_silhouette.png
│   ├── plot10_pca_clusters.png
│   ├── plot11_cluster_heatmap.png
│   ├── dashboard_final.png
│   └── dashboard_top20_debt.png
│
└── Final Report
    └── SDG8_Sovereign_Debt_Report.docx

Dataset Details
IndicatorSDG TargetSourceWorld Bank CodeDebt-to-GDP Ratio8.1World BankGC.DOD.TOTL.GD.ZSDebt Service (% GNI)8.1World BankDT.TDS.DECT.GN.ZSGDP Per Capita Growth8.1.1World BankNY.GDP.PCAP.KD.ZGUnemployment Rate8.5.2ILO / World BankSL.UEM.TOTL.ZS

Countries: 248
Years: 2000 – 2022
Rows (cleaned): 5,626


⚙️ Installation & Setup
Prerequisites

Python 3.13.5
pip

Install dependencies
bashpip install pandas numpy matplotlib seaborn scikit-learn python-docx
Important — Update File Path
Before running any script, update the PATH / DATA_DIR variable at the top
of each script to point to your local project folder:
python# Example — change this to your actual folder path
DATA_DIR = r"C:\Users\YourName\Desktop\sovereign_debt_project"

How to Run:
Run the scripts in order from your terminal:
bashpython step2_cleaning.py
python step3_eda.py
python step4_regression.py
python step5_clustering.py
python step6_visualization.py
python step7_report.py
python step8_summary.py
Each script builds on the output of the previous one.
The final Word report and all charts will be saved automatically in your project folder.

Models Used:
Regression (Target: GDP Growth)
ModelR²MAERMSECV R²Linear Regression0.22532.763.900.1543Random Forest0.38572.483.470.1267
Random Forest outperformed Linear Regression, explaining ~38.6% of GDP growth
variance using only debt-related indicators.
Top predictors (Feature Importance):

Debt Service (% GNI)
Income Group
Debt-to-GDP Ratio
Lagged Debt (prior year)

Clustering (K-Means, k=4)
Countries were grouped into 4 risk tiers based on average indicator values:
Risk GroupCountriesAvg Debt/GDPAvg GDP GrowthAvg Unemployment🟢 Low Risk—LowestHighestLowest🟡 Moderate Risk—ModerateModerateModerate🟠 High Risk—HighLowerHigher🔴 Crisis Risk1873.1%2.39%6.88%

💡 Key Findings

Global debt peaked post-COVID — Average Debt-to-GDP rose sharply after 2020
as governments borrowed to sustain economies during the pandemic.
Debt service is more damaging than debt stock — The repayment burden
(% of GNI going to debt service) was a stronger predictor of GDP suppression
than the total debt level itself.
The debt-growth paradox — Crisis Risk countries showed 2.39% average GDP
growth despite high debt, suggesting growth sustained by continued borrowing —
a fragile and unsustainable pattern that masks underlying vulnerability.
Low income countries are most exposed — Lower income groups carry
disproportionately high debt burdens relative to economic output, with far
less fiscal space to invest in employment and social protection.
Data gaps are themselves a policy problem — 4,501 missing Debt-to-GDP
values (mostly low-income countries) highlight a critical transparency gap
in global debt reporting.

Policy Recommendations-

Debt restructuring for the 18 identified Crisis Risk countries through
IMF/World Bank multilateral agreements.
Debt service relief (triggered when payments exceed 10% of GNI) tied
to measurable SDG-8 commitments.
Strengthen domestic financial institutions in Low/Moderate Risk countries
before debt levels become critical.
Mandatory transparent debt reporting frameworks for low-income nations.
Flag debt-fueled growth early and support transition to productivity-led growth.


References

World Bank Open Data — https://data.worldbank.org
UN SDG-8 Official Page — https://sdgs.un.org/goals/goal8
International Labour Organization — https://ilostat.ilo.org
IMF World Economic Outlook — https://www.imf.org/en/Publications/WEO
Reinhart & Rogoff (2010) — Growth in a Time of Debt, American Economic Review
UN DESA SDG Progress Report 2023


👤 Author
Arjun
Data Science Project — SDG-8: Decent Work and Economic Growth
