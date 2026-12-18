
# Vendor Performance Analysis - Retail Inventory and Sales

Analyzing vendor efficiency and profitability to support strategic purchasing and inventory decisions using SQL, Python and Power BI.


## 📌 Table of Contents

- [Overview](#overview)
- [Business Problem](#business-problem)
- [Dataset](#dataset)
- [Tools & Technologies](#tools--technologies)
- [Project Structure](#project-structure)
- [Data Cleaning & Preparation](#data-cleaning--preparation)
- [Exploratory Data Analysis (EDA)](#exploratory-data-analysis-eda)
- [Research Questions & Key Findings](#research-questions--key-findings)
- [Dashboard](#dashboard)
- [Final Recommendations](#final-recommendations)
- [How to Run This Project](#how-to-run-this-project)
- [Author & Contact](#author--contact)
## Overview

This project evaluates vendor performance and retail inventory dynamics to drive strategic insights for purchasing, pricing, and inventory optimization. A complete data pipeline was built using SQL for ETL/ELT, Python for analysis and hypothesis testing, and Power BI for visualization.

---
## Business Problem

Effective inventory and sales management are critical in the retail sector. This project aims to:
- Identify underperforming brands needing pricing or promotional adjustments
- Determine vendor contributions to sales and profits
- Analyze the cost-benefit of bulk purchasing
- Investigate inventory turnover inefficiencies
- Statistically validate differences in vendor profitability

---
## Dataset

- Multiple raw CSV files ingested into MySQL (`purchases`, `purchase_prices`, `sales`, `vendor_invoice`, `begin_inventory`, `end_inventory`)
- Aggregated analytical table (`vendor_sales_summary`) built via pre-aggregated CTEs using composite `PRIMARY KEY (VendorNumber, Brand)`

### Database Schema (ERD)

![Vendor Database ERD](images/vendor_database_erd.png)
---
## Tools & Technologies

- **SQL (MySQL):** Common Table Expressions (CTEs), Joins, Filtering
- **Python:** Pandas, SQLAlchemy, PyMySQL, Matplotlib, Seaborn, Plotly, SciPy
- **Power BI:** Interactive Visualizations & KPI Reporting
- **Git & GitHub:** Version Control

---
## Project Structure

```
vendor-performance-analysis-sql-python-powerbi/
│
├── README.md
├── .gitignore
├── requirements.txt
├── Vendor Performance Report.pdf
│
├── scripts/                          # Python scripts for ingestion and processing
│   ├── ingestion_db.py
│   └── get_vendor_summary.py
│
├── notebooks/                        # Jupyter notebooks
│   ├── exploratory_data_analysis.ipynb
│   ├── vendor_performance_analysis_static.ipynb
│   └── vendor_performance_analysis_interactive.ipynb
│
├── charts/                           # Exported analytical charts (PNGs)
│   ├── 01_margin_vs_sales.png
│   ├── 02_Top_10_Vendor&Brands_by_sales.png
│   ├── 03_Pareto_Chart_Vendor_Contribution.png
│   ├── 04_Donut_Chart_Vendor_Contribution.png
│   ├── 05_Impact_of_Bulk_Purchasing_on_Unit_Price.png
│   └── 06_Confidence_Interval_Comparison_Top_vs_Low_Vendors.png
│
├── dashboard/                        # Power BI dashboard file
│   └── vendor_performance_dashboard.pbix
│
├── presentation/                     # Executive slide deck (PDF & editable PPTX)
│   ├── vendor_performance_presentation.pdf
│   └── vendor_performance_presentation.pptx
│
└── images/                           # Dashboard & Database PNG
     ├── vendor_database_erd.png
     └── vendor_performance_dashboard.png
``` 

---
## Data Cleaning & Preparation

- Filtered the dataset to retain only valid, profitable transactions where:
  - Gross Profit > 0
  - Profit Margin > 0
  - Total Sales Quantity > 0
- Created summary table (`vendor_sales_summary`) with vendor-level metrics.
- Converted data types, handled outliers, and merged lookup tables.
---
## Exploratory Data Analysis (EDA)

**Negative or Zero Values Detected:**
- Gross Profit: Min -52,002.78 (loss-making sales)
- Profit Margin: Min -23,730.64 (sales below cost)
- Unsold Inventory: Indicating slow-moving stock

**Outliers Identified:**
- High Freight Costs (up to 257K)
- Large Purchase/Actual Prices (up to 5,681.81 & 7,499.99)
- Stock Turnover: Ranges from 0 to 274.50

**Correlation Analysis:**
- Weak between Purchase Price & Gross Profit (-0.02)
- Strong between Purchase Qty & Sales Qty (1.00)
- Moderate positive between Stock Turnover & Profit Margin (0.40)

**Interactive & Static Notebooks:**
- **[Static Notebook (GitHub Preview)](notebooks/vendor_performance_analysis_static.ipynb):** Renders all charts natively on GitHub.
- **Interactive Notebook (Google Colab):** [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/dhruvpatidar0613-cmyk/vendor-performance-analysis-sql-python-powerbi/blob/main/notebooks/vendor_performance_analysis_interactive.ipynb)

---
## Research Questions & Key Findings 

1. **Brands for Promotions**: 198 brands with low sales but high profit margins
2. **Top Vendors**: Top 10 vendors = 65.69% of purchases → risk of over-reliance
3. **Bulk Purchasing Impact**: 72% cost savings per unit in large orders
4. **Inventory Turnover**: $2.71M worth of unsold inventory
5. **Vendor Profitability**:
   - High Vendors: Mean Margin = 31.18%
   - Low Vendors: Mean Margin = 41.57%
6. **Hypothesis Testing**: Statistically significant difference in profit margins → distinct vendor strategies

---

## Dashboard

- **Power BI Dashboard** shows:
  - Vendor-wise Sales and Margins
  - Inventory Turnover
  - Bulk Purchase Savings
  - Performance Heatmap

![Vendor Performance Dashboard](images/vendor_performance_dashboard.png)

| Deliverable | File Link |
| :--- | :--- |
| **Executive Report (PDF)** | [Vendor Performance Report.pdf](Vendor%20Performance%20Report.pdf) |
| **Presentation Deck (PDF)** | [vendor_performance_presentation.pdf](presentation/vendor_performance_presentation.pdf) |
| **Editable Slides (PPTX)** | [vendor_performance_presentation.pptx](presentation/vendor_performance_presentation.pptx) |


---
## Final Recommendations

- Diversify vendor base to reduce risk
- Optimize bulk order strategies
- Reprice slow-moving, high-margin brands
- Clear unsold inventory strategically
- Improve marketing for underperforming vendors

---
## How to Run This Project

1. Clone the repository:
```bash
git clone https://github.com/dhruvpatidar0613-cmyk/vendor-performance-analysis-sql-python-powerbi.git
```
2. Load the CSVs and ingest into database:
```bash
python scripts/ingestion_db.py
```
3. Create vendor summary table:
```bash
python scripts/get_vendor_summary.py
```
4. Open and run notebooks:
- `notebooks/exploratory_data_analysis.ipynb`
- `notebooks/vendor_performance_analysis_interactive.ipynb`
- `notebooks/vendor_performance_analysis_static.ipynb`

5. Open Power BI Dashboard:
- `dashboard/vendor_performance_dashboard.pbix`
## Author & Contact

**Dhruv Patidar**  
Aspiring Data Analyst | SQL • Python • Power BI • Excel  

[![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/dhruvpatidar0613-cmyk)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/dhruv-patidar-data)
[![Email](https://img.shields.io/badge/Gmail-D14836?style=for-the-badge&logo=gmail&logoColor=white)](mailto:dhruvpatidar0613@gmail.com)
