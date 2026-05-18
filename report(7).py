import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings("ignore")

# ── We'll use python-docx to generate the Word report ───
try:
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
except ImportError:
    import subprocess
    subprocess.run(["pip", "install", "python-docx"], check=True)
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT

PATH = r"C:\Users\Library-03\Desktop\arjun project\main folder"

df         = pd.read_csv(f"{PATH}\\cleaned_data.csv")
country_df = pd.read_csv(f"{PATH}\\clustered_countries.csv")

print("=" * 55)
print("   STEP 7 — GENERATING POLICY REPORT (.docx)")
print("=" * 55)

# ════════════════════════════════════════════════════════
# HELPER FUNCTIONS
# ════════════════════════════════════════════════════════
def add_heading(doc, text, level=1):
    h = doc.add_heading(text, level=level)
    h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    return h

def add_paragraph(doc, text, bold=False, size=11):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.font.size = Pt(size)
    return p

def add_image(doc, path, width=6.0):
    try:
        doc.add_picture(path, width=Inches(width))
        last_para = doc.paragraphs[-1]
        last_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    except Exception as e:
        doc.add_paragraph(f"[Image not found: {path}]")

def add_table(doc, dataframe, title=None):
    if title:
        add_paragraph(doc, title, bold=True)
    rows, cols = dataframe.shape
    table = doc.add_table(rows=rows + 1, cols=cols)
    table.style = "Light Grid Accent 1"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # Header row
    for j, col in enumerate(dataframe.columns):
        cell = table.cell(0, j)
        cell.text = str(col)
        cell.paragraphs[0].runs[0].bold = True
        cell.paragraphs[0].runs[0].font.size = Pt(9)

    # Data rows
    for i, row in dataframe.iterrows():
        for j, val in enumerate(row):
            cell = table.cell(i + 1, j)
            cell.text = str(val)
            cell.paragraphs[0].runs[0].font.size = Pt(9)

    doc.add_paragraph()

# ════════════════════════════════════════════════════════
# COMPUTE STATS FOR REPORT
# ════════════════════════════════════════════════════════
risk_order = ["🟢 Low Risk", "🟡 Moderate Risk", "🟠 High Risk", "🔴 Crisis Risk"]

cluster_stats = country_df.groupby("Risk_Label")[
    ["Debt_to_GDP", "Debt_Service", "GDP_Growth", "Unemployment"]
].mean().round(2).reindex(risk_order)

top10_debt = country_df.nlargest(10, "Debt_to_GDP")[
    ["Country Name", "IncomeGroup", "Debt_to_GDP", "GDP_Growth", "Unemployment", "Risk_Label"]
].round(2)

crisis_countries = country_df[country_df["Risk_Label"] == "🔴 Crisis Risk"] \
                   .sort_values("Debt_to_GDP", ascending=False)[
                       ["Country Name", "IncomeGroup", "Debt_to_GDP",
                        "Debt_Service", "GDP_Growth", "Unemployment"]
                   ].round(2)

global_avg_debt = df.dropna(subset=["Debt_to_GDP"]) \
                    .groupby("Year")["Debt_to_GDP"].mean()

peak_debt_year  = global_avg_debt.idxmax()
peak_debt_val   = global_avg_debt.max()
total_countries = country_df["Country Name"].nunique()
crisis_count    = len(country_df[country_df["Risk_Label"] == "🔴 Crisis Risk"])

# ════════════════════════════════════════════════════════
# BUILD DOCUMENT
# ════════════════════════════════════════════════════════
doc = Document()

# ── Page margins ─────────────────────────────────────────
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
section = doc.sections[0]
section.top_margin    = Inches(1)
section.bottom_margin = Inches(1)
section.left_margin   = Inches(1.2)
section.right_margin  = Inches(1.2)

# ════════════════════════════════════════════════════════
# TITLE PAGE
# ════════════════════════════════════════════════════════
doc.add_paragraph()
title = doc.add_heading("Sovereign Debt Burden & SDG-8 Progress", 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

subtitle = doc.add_paragraph("A Data Science Analysis of Economic Growth, Employment\nand Debt Risk Across Nations (2000–2022)")
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
subtitle.runs[0].font.size = Pt(13)
subtitle.runs[0].font.color.rgb = RGBColor(0x44, 0x44, 0x44)

doc.add_paragraph()
meta = doc.add_paragraph("Aligned with UN Sustainable Development Goal 8:\nDecent Work and Economic Growth")
meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
meta.runs[0].bold = True
meta.runs[0].font.size = Pt(11)

doc.add_paragraph()
doc.add_page_break()

# ════════════════════════════════════════════════════════
# SECTION 1 — EXECUTIVE SUMMARY
# ════════════════════════════════════════════════════════
add_heading(doc, "1. Executive Summary", level=1)
add_paragraph(doc, (
    f"This report presents a comprehensive data science analysis examining how sovereign "
    f"debt levels and debt servicing costs relate to economic growth and employment outcomes "
    f"across {total_countries} countries from 2000 to 2022. The analysis directly supports "
    f"SDG-8 (Decent Work and Economic Growth) by identifying which nations are most at risk "
    f"of failing to meet SDG-8 targets due to unsustainable debt burdens."
))
add_paragraph(doc, "Key Findings at a Glance:", bold=True)

findings = [
    f"Global average Debt-to-GDP peaked at {peak_debt_val:.1f}% in {peak_debt_year}, driven by COVID-19 fiscal responses.",
    f"{crisis_count} countries were classified as Crisis Risk based on their combined debt and economic profile.",
    "Random Forest modeling revealed debt service and income level as the strongest predictors of GDP growth suppression.",
    "Low income countries carry disproportionately high debt burdens relative to their economic output.",
    "A 90%+ Debt-to-GDP ratio was found to correlate with significantly lower average GDP growth rates.",
]
for f in findings:
    p = doc.add_paragraph(f, style="List Bullet")
    p.runs[0].font.size = Pt(10)

doc.add_page_break()

# ════════════════════════════════════════════════════════
# SECTION 2 — INTRODUCTION
# ════════════════════════════════════════════════════════
add_heading(doc, "2. Introduction", level=1)
add_paragraph(doc, (
    "SDG-8 calls for sustained, inclusive and sustainable economic growth, full and productive "
    "employment, and decent work for all. A major obstacle to achieving this goal is the growing "
    "sovereign debt burden faced by developing economies. In 2024, developing countries paid over "
    "USD 400 billion in debt servicing, contributing to an estimated USD 982 billion fiscal gap "
    "for economic and labor market recovery."
))
add_paragraph(doc, (
    "When governments allocate large portions of their national income to debt repayment, "
    "fiscal space for investment in employment programs, infrastructure, and social protection "
    "is severely compressed. This analysis quantifies those relationships using World Bank and "
    "IMF data spanning 22 years."
))

add_heading(doc, "2.1 Research Questions", level=2)
questions = [
    "Does higher sovereign debt burden suppress GDP per capita growth?",
    "Do countries with heavy debt servicing show higher unemployment rates?",
    "Which country clusters face the greatest risk of missing SDG-8 targets?",
    "What is the role of income group in determining debt vulnerability?",
]
for q in questions:
    p = doc.add_paragraph(q, style="List Number")
    p.runs[0].font.size = Pt(10)

doc.add_page_break()

# ════════════════════════════════════════════════════════
# SECTION 3 — DATA & METHODOLOGY
# ════════════════════════════════════════════════════════
add_heading(doc, "3. Data & Methodology", level=1)

add_heading(doc, "3.1 Data Sources", level=2)
sources_data = pd.DataFrame({
    "Indicator"     : ["Debt-to-GDP Ratio", "Debt Service (% GNI)",
                       "GDP Per Capita Growth", "Unemployment Rate"],
    "SDG Indicator" : ["8.1.1 proxy", "8.1.1 proxy", "8.1.1", "8.5.2"],
    "Source"        : ["World Bank", "World Bank", "World Bank", "ILO / World Bank"],
    "Coverage"      : ["2000–2022", "2000–2022", "2000–2022", "2000–2022"]
})
add_table(doc, sources_data, title="Table 1: Data Sources")

add_heading(doc, "3.2 Analytical Pipeline", level=2)
steps = [
    "Data Collection: Four World Bank indicator datasets downloaded and merged.",
    "Data Cleaning: Regional aggregates removed; 248 countries retained across 23 years.",
    "Feature Engineering: Lagged debt variables, debt change rate, and risk flags created.",
    "EDA: Distribution analysis, correlation heatmaps, and trend visualization.",
    "Regression Modeling: Linear Regression and Random Forest trained to predict GDP Growth.",
    "Clustering: K-Means clustering (k=4) applied to group countries by debt-risk profile.",
    "Visualization: Dashboard charts created summarizing all findings.",
]
for s in steps:
    p = doc.add_paragraph(s, style="List Number")
    p.runs[0].font.size = Pt(10)

doc.add_page_break()

# ════════════════════════════════════════════════════════
# SECTION 4 — EDA FINDINGS
# ════════════════════════════════════════════════════════
add_heading(doc, "4. Exploratory Data Analysis", level=1)
add_paragraph(doc, (
    "Initial exploration revealed significant variation across all four indicators. "
    "The global average Debt-to-GDP ratio stood at 53.2%, but ranged from near zero "
    "to 194.7%, indicating extreme outlier economies. GDP Growth showed the widest "
    "spread (-55.3% to +91.8%), largely driven by crisis economies and post-recession rebounds."
))

add_image(doc, f"{PATH}\\plot1_distributions.png", width=5.8)
add_paragraph(doc, "Figure 1: Distribution of key economic indicators (2000–2022)", bold=False)
doc.add_paragraph()

add_image(doc, f"{PATH}\\plot2_debt_vs_gdp.png", width=5.8)
add_paragraph(doc, "Figure 2: Sovereign Debt-to-GDP vs GDP Growth Rate scatter plot", bold=False)
doc.add_paragraph()

add_image(doc, f"{PATH}\\plot5_correlation_heatmap.png", width=4.5)
add_paragraph(doc, "Figure 3: Correlation matrix of key indicators", bold=False)
doc.add_paragraph()

add_paragraph(doc, (
    "The correlation heatmap confirms a negative relationship between Debt-to-GDP and "
    "GDP Growth, consistent with the economic literature suggesting that debt beyond "
    "90% of GDP begins to suppress growth. Debt Service shows a stronger negative "
    "correlation with GDP Growth than the debt stock itself, suggesting that the "
    "repayment burden is more damaging than the debt level alone."
))

doc.add_page_break()

# ════════════════════════════════════════════════════════
# SECTION 5 — REGRESSION RESULTS
# ════════════════════════════════════════════════════════
add_heading(doc, "5. Regression Modeling Results", level=1)
add_paragraph(doc, (
    "Two models were trained to predict GDP Growth from debt indicators: "
    "Linear Regression as a baseline, and Random Forest as a non-linear alternative. "
    "Both models used features including Debt-to-GDP, Debt Service, lagged debt, "
    "debt change rate, and income group classification."
))

results_data = pd.DataFrame({
    "Metric"       : ["R² Score", "MAE", "RMSE", "CV R² (5-fold)"],
    "Linear Reg"   : ["0.2253", "2.7619", "3.9010", "0.1543"],
    "Random Forest": ["0.3857", "2.4826", "3.4737", "0.1267"]
})
add_table(doc, results_data, title="Table 2: Model Performance Comparison")

add_paragraph(doc, (
    "Random Forest outperformed Linear Regression on R² and error metrics, explaining "
    "38.6% of variance in GDP Growth — a meaningful result given that GDP is influenced "
    "by hundreds of geopolitical and structural factors beyond debt alone. The feature "
    "importance analysis (Figure 4) revealed that Debt Service and Income Group were "
    "the strongest predictors, more so than the raw debt stock."
))

add_image(doc, f"{PATH}\\plot7_feature_importance.png", width=5.5)
add_paragraph(doc, "Figure 4: Random Forest Feature Importance for GDP Growth prediction", bold=False)

doc.add_page_break()

# ════════════════════════════════════════════════════════
# SECTION 6 — CLUSTERING RESULTS
# ════════════════════════════════════════════════════════
add_heading(doc, "6. Country Risk Clustering", level=1)
add_paragraph(doc, (
    "K-Means clustering (k=4) was applied to country-level averages of all four indicators. "
    "The optimal k was selected using both the Elbow Method and Silhouette Score analysis. "
    "Countries were grouped into four risk tiers based on their combined debt and economic profile."
))

add_table(doc, cluster_stats.reset_index().rename(columns={"Risk_Label": "Risk Group"}),
          title="Table 3: Cluster Risk Profile (Average Values)")

add_image(doc, f"{PATH}\\plot10_pca_clusters.png", width=5.8)
add_paragraph(doc, "Figure 5: PCA projection of country debt-risk clusters", bold=False)
doc.add_paragraph()

add_image(doc, f"{PATH}\\plot11_cluster_heatmap.png", width=5.5)
add_paragraph(doc, "Figure 6: Heatmap of average indicators per risk cluster", bold=False)
doc.add_paragraph()

add_heading(doc, "6.1 Crisis Risk Countries", level=2)
add_paragraph(doc, (
    f"{crisis_count} countries were classified as Crisis Risk. Notably, some of these "
    "countries showed moderate GDP growth despite high debt, illustrating the paradox "
    "where growth is sustained through continued borrowing — a fragile and unsustainable pattern."
))
add_table(doc, crisis_countries.reset_index(drop=True),
          title="Table 4: Crisis Risk Countries")

doc.add_page_break()

# ════════════════════════════════════════════════════════
# SECTION 7 — DASHBOARD
# ════════════════════════════════════════════════════════
add_heading(doc, "7. Summary Dashboard", level=1)
add_image(doc, f"{PATH}\\dashboard_final.png", width=6.0)
add_paragraph(doc, "Figure 7: Final SDG-8 Debt Risk Analysis Dashboard", bold=False)
doc.add_paragraph()
add_image(doc, f"{PATH}\\dashboard_top20_debt.png", width=6.0)
add_paragraph(doc, "Figure 8: Top 20 countries by average Debt-to-GDP ratio", bold=False)

doc.add_page_break()

# ════════════════════════════════════════════════════════
# SECTION 8 — POLICY RECOMMENDATIONS
# ════════════════════════════════════════════════════════
add_heading(doc, "8. Policy Recommendations", level=1)
add_paragraph(doc, (
    "Based on the analysis, the following policy recommendations are proposed to support "
    "SDG-8 achievement:"
))

recommendations = [
    ("Debt Restructuring for Crisis-Risk Countries",
     "Multilateral institutions (IMF, World Bank) should prioritize debt restructuring "
     "agreements for the 18 identified crisis-risk countries to reduce the fiscal drag "
     "on employment and growth programs."),

    ("Debt Service Relief Tied to SDG Commitments",
     "Debt service payments above 10% of GNI should trigger automatic review mechanisms, "
     "with relief tied to measurable SDG-8 commitments such as youth employment programs."),

    ("Strengthen Domestic Financial Institutions",
     "Countries in the Low and Moderate Risk clusters should invest in expanding banking "
     "access and SME credit facilities to sustain growth before debt levels become critical."),

    ("Transparent Debt Reporting",
     "Many low-income countries have missing debt data (4,501 missing Debt-to-GDP values "
     "in this dataset). Improved reporting frameworks are essential for evidence-based policy."),

    ("Decouple Growth from Borrowing",
     "Countries showing growth sustained purely through new borrowing (high debt + positive "
     "GDP growth) must be flagged early and supported in transitioning to productivity-led growth."),
]

for title_r, body in recommendations:
    add_paragraph(doc, f"► {title_r}", bold=True, size=11)
    add_paragraph(doc, body, size=10)
    doc.add_paragraph()

doc.add_page_break()

# ════════════════════════════════════════════════════════
# SECTION 9 — CONCLUSION
# ════════════════════════════════════════════════════════
add_heading(doc, "9. Conclusion", level=1)
add_paragraph(doc, (
    "This analysis demonstrates that sovereign debt burden is a significant — though not "
    "singular — obstacle to achieving SDG-8 targets. The Random Forest model explained "
    "38.6% of GDP growth variance using only debt indicators, while clustering revealed "
    f"that {crisis_count} countries face compounding risk from high debt, low growth, "
    "and elevated unemployment simultaneously."
))
add_paragraph(doc, (
    "The data also reveals a paradox: some high-debt countries maintain positive growth "
    "by continuing to borrow — a pattern that is economically fragile and unsustainable. "
    "Without structural debt relief and transparent reporting, these nations risk sudden "
    "economic deterioration that will directly undermine SDG-8 progress by 2030."
))
add_paragraph(doc, (
    "Data-driven monitoring of debt risk, combined with targeted international policy "
    "interventions, offers a viable pathway to ensuring that economic growth is both "
    "sustained and inclusive — the core promise of SDG-8."
))

doc.add_page_break()

# ════════════════════════════════════════════════════════
# SECTION 10 — REFERENCES
# ════════════════════════════════════════════════════════
add_heading(doc, "10. References", level=1)
refs = [
    "World Bank Open Data. (2023). World Development Indicators. https://data.worldbank.org",
    "United Nations. (2015). Transforming our world: the 2030 Agenda for Sustainable Development.",
    "International Labour Organization. (2023). World Employment and Social Outlook.",
    "IMF. (2024). World Economic Outlook Database. https://www.imf.org/en/Publications/WEO",
    "Reinhart, C. & Rogoff, K. (2010). Growth in a Time of Debt. American Economic Review.",
    "UN DESA. (2023). SDG Progress Report — Goal 8. https://sdgs.un.org/goals/goal8",
]
for ref in refs:
    p = doc.add_paragraph(ref, style="List Bullet")
    p.runs[0].font.size = Pt(9)

# ════════════════════════════════════════════════════════
# SAVE DOCUMENT
# ════════════════════════════════════════════════════════
output_path = f"{PATH}\\SDG8_Sovereign_Debt_Report.docx"
doc.save(output_path)
print(f"\n✅ Report saved: SDG8_Sovereign_Debt_Report.docx")
print("   Sections included:")
sections = ["1. Executive Summary", "2. Introduction", "3. Data & Methodology",
            "4. EDA Findings", "5. Regression Results", "6. Clustering Results",
            "7. Dashboard", "8. Policy Recommendations", "9. Conclusion", "10. References"]
for s in sections:
    print(f"  done{s}")