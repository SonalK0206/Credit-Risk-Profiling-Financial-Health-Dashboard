# Credit Risk Profiling & Financial Health Dashboard

An interactive data analytics dashboard designed to evaluate customer creditworthiness and identify financial risk patterns using banking data.

## Project Overview

This project analyzes a dataset containing 100,000 banking records and 28 attributes to understand customer financial health and classify credit risk into three categories: **Good, Standard, and Poor**.

It includes a complete data preprocessing pipeline and an interactive dashboard that helps explore financial patterns, repayment behaviour, debt management, and credit score distribution.

## Key Features

- **Data Preprocessing:** Handles missing values, inconsistent data formats, string corruption, and outliers.
- **Executive Dashboard:** Displays key financial metrics and credit risk indicators.
- **Interactive Filters:** Enables analysis based on age, occupation, credit mix, and credit score.
- **Data Visualizations:** Includes donut charts, scatter plots, box plots, violin plots, sunburst charts, and correlation heatmaps.
- **What-If Analysis:** Compares hypothetical applicants against existing customer profiles to assess relative risk.
- **Data Export:** Supports downloading the cleaned dataset for further analysis.

## Tech Stack

- **Programming:** Python
- **Data Processing:** Pandas, NumPy, SciPy
- **Dashboard:** Streamlit
- **Visualization:** Plotly Express
- **Environment:** Google Colab, VS Code

## Project Structure

```text
Credit-Risk-Dashboard/
│
├── app.py
├── cleaned_train.csv
├── requirements.txt
├── README.md
└── data_preprocessing.ipynb
```

## Key Insights

- Higher income does not necessarily indicate better creditworthiness.
- Payment delays are strongly associated with poor credit scores.
- Customers making only minimum payments tend to exhibit higher credit risk.
- Unpaid debt and debt-to-income patterns provide important indicators of financial instability.

## Run Locally

1. Clone the repository:

```bash
git clone <repository-url>
cd Credit-Risk-Dashboard
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Launch the Streamlit application:

```bash
streamlit run app.py
```

## Objective

To transform raw banking data into meaningful financial insights through interactive visual analytics, helping stakeholders better understand customer credit behaviour and potential lending risks.