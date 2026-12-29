import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# ---------------------------------------------------------
# 1. PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="Credit Risk Profiling Dashboard",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Subtle spacing polish

st.markdown("""
    <style>
    /* Tighten top and bottom page padding */
    .block-container { 
        padding-top: 1.2rem !important; 
        padding-bottom: 1.5rem !important; 
        max-width: 95% !important;
    }
    
    /* 1. Main Page Title (Scaled from ~42px to 24px) */
    h1 { 
        font-size: 1.5rem !important; 
        font-weight: 700 !important;
        margin-bottom: 0.2rem !important;
    }
    
    /* 2. Section Headers (Scaled from ~28px to 18px) */
    h2 { 
        font-size: 1.15rem !important; 
        font-weight: 600 !important;
    }
    
    /* 3. Subheaders / Chart Titles (Scaled from ~22px to 15px) */
    h3 { 
        font-size: 0.95rem !important; 
        font-weight: 600 !important;
        margin-bottom: 0.4rem !important;
    }

    /* 4. KPI Cards - Big numbers scaled down from ~36px to 21px */
    [data-testid="stMetricValue"] { 
        font-size: 1.3rem !important; 
        font-weight: 600 !important; 
    }
    /* KPI Card labels */
    [data-testid="stMetricLabel"] p { 
        font-size: 0.78rem !important; 
        color: #9aa0a6 !important; 
    }
    /* KPI Card deltas (+/- vs avg) */
    [data-testid="stMetricDelta"] { 
        font-size: 0.75rem !important; 
    }

    /* 5. Tabs - Make navigation tabs more compact */
    button[data-baseweb="tab"] { 
        font-size: 0.85rem !important; 
        padding: 6px 14px !important; 
    }

    /* 6. Sidebar Text & Filters */
    [data-testid="stSidebar"] h1 { 
        font-size: 1.2rem !important; 
    }
    [data-testid="stSidebar"] label p { 
        font-size: 0.8rem !important; 
    }
    [data-testid="stSidebar"] .stCaption p {
        font-size: 0.75rem !important;
    }

    /* 7. Info banner */
    .stAlert p {
        font-size: 0.82rem !important;
    }
    </style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 2. LOAD & CACHE DATA
# ---------------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("cleaned_train.csv")
    df.columns = df.columns.str.strip()
    return df

df = load_data()

if 'Credit_Score' not in df.columns:
    st.error("⚠️ 'Credit_Score' column not found in cleaned_train.csv.")
    st.stop()

# Clean human-readable axis labels used across Plotly charts
LABELS = {
    'Annual_Income': 'Annual Income ($)',
    'Outstanding_Debt': 'Outstanding Debt ($)',
    'Delay_from_due_date': 'Payment Delay (Days)',
    'Credit_Utilization_Ratio': 'Credit Utilization (%)',
    'Interest_Rate': 'Interest Rate (%)',
    'Total_EMI_per_month': 'Monthly EMI ($)',
    'Credit_Score': 'Credit Score Tier',
    'Credit_Mix': 'Credit Mix Quality',
    'Payment_of_Min_Amount': 'Pays Minimum Due Only'
}

COLOR_MAP = {'Good': '#2ecc71', 'Standard': '#f1c40f', 'Poor': '#e74c3c'}
SCORE_ORDER = ['Good', 'Standard', 'Poor']

# Helper to style all Plotly figures consistently
def style_fig(fig, title=""):
    fig.update_layout(
        # NEW (Compact & crisp):
        title=dict(text=title, font=dict(size=13, color="#E0E0E0")),
        font=dict(size=10), # Scales down axis ticks, legends, and hoverlabels
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=20, r=20, t=45, b=20),
        legend_title_text=""
    )
    return fig

# ---------------------------------------------------------
# 3. SIDEBAR CONTROLS
# ---------------------------------------------------------
st.sidebar.title("🎛️ Risk Filter Panel")
st.sidebar.caption("Slice customer records dynamically across all dashboard tabs.")

# Filter 1: Credit Score
available_scores = [s for s in SCORE_ORDER if s in df['Credit_Score'].dropna().unique()]
selected_scores = st.sidebar.multiselect(
    "Credit Score Tier", options=available_scores, default=available_scores
)

# Filter 2: Age Range
if 'Age' in df.columns:
    min_age, max_age = int(df['Age'].min()), int(df['Age'].max())
    age_range = st.sidebar.slider("Customer Age Range", min_age, max_age, (min_age, max_age))
else:
    age_range = (0, 120)

# Filter 3: Credit Mix (if available)
if 'Credit_Mix' in df.columns:
    mix_options = sorted(df['Credit_Mix'].dropna().astype(str).unique())
    selected_mix = st.sidebar.multiselect("Credit Mix", options=mix_options, default=mix_options)
else:
    selected_mix = None

# Filter 4: Occupation (if available)
if 'Occupation' in df.columns:
    occ_options = sorted(df['Occupation'].dropna().astype(str).unique())
    selected_occ = st.sidebar.multiselect("Occupation", options=occ_options, default=occ_options)
else:
    selected_occ = None

# Apply all filters safely
mask = df['Credit_Score'].isin(selected_scores)
if 'Age' in df.columns:
    mask &= (df['Age'] >= age_range[0]) & (df['Age'] <= age_range[1])
if selected_mix is not None:
    mask &= df['Credit_Mix'].astype(str).isin(selected_mix)
if selected_occ is not None:
    mask &= df['Occupation'].astype(str).isin(selected_occ)

filtered_df = df[mask]

if filtered_df.empty:
    st.warning("⚠️ No records match the current filter combination. Please broaden your sidebar selections.")
    st.stop()

# Sidebar Cohort Coverage & Export
coverage = len(filtered_df) / len(df)
st.sidebar.markdown("---")
st.sidebar.markdown(f"**Cohort Coverage:** {len(filtered_df):,} / {len(df):,} ({coverage*100:.1f}%)")
st.sidebar.progress(coverage)

csv_export = filtered_df.head(10000).to_csv(index=False).encode('utf-8')
st.sidebar.download_button(
    label="⬇️ Export Filtered Cohort (CSV)",
    data=csv_export,
    file_name="filtered_credit_risk_cohort.csv",
    mime="text/csv",
    help="Downloads up to 10,000 rows matching your active filters."
)

# ---------------------------------------------------------
# 4. HEADER & KPI BANNER (WITH BENCHMARK DELTAS)
# ---------------------------------------------------------
st.title("💳 Credit Risk Profiling & Financial Health Dashboard")
st.caption("Interactive analytical view of customer repayment behavior, debt burden, and creditworthiness.")

# Overall dataset baselines for delta calculation
base_income = df['Annual_Income'].mean()
base_debt = df['Outstanding_Debt'].mean()
base_rate = df['Interest_Rate'].mean()
base_delay = df['Delay_from_due_date'].mean() if 'Delay_from_due_date' in df.columns else 0

curr_income = filtered_df['Annual_Income'].mean()
curr_debt = filtered_df['Outstanding_Debt'].mean()
curr_rate = filtered_df['Interest_Rate'].mean()
curr_delay = filtered_df['Delay_from_due_date'].mean() if 'Delay_from_due_date' in df.columns else 0

k1, k2, k3, k4, k5 = st.columns(5)
with k1:
    with st.container(border=True):
        st.metric("Filtered Customers", f"{len(filtered_df):,}", f"{coverage*100:.1f}% of dataset")
with k2:
    with st.container(border=True):
        st.metric("Avg Annual Income", f"${curr_income:,.0f}", f"${curr_income - base_income:+,.0f} vs avg")
with k3:
    with st.container(border=True):
        st.metric("Avg Outstanding Debt", f"${curr_debt:,.0f}", f"${curr_debt - base_debt:+,.0f} vs avg", delta_color="inverse")
with k4:
    with st.container(border=True):
        st.metric("Avg Interest Rate", f"{curr_rate:.1f}%", f"{curr_rate - base_rate:+.1f}% vs avg", delta_color="inverse")
with k5:
    with st.container(border=True):
        st.metric("Avg Payment Delay", f"{curr_delay:.1f} d", f"{curr_delay - base_delay:+.1f} d vs avg", delta_color="inverse")

# Automated Dynamic Insight Banner
top_tier = filtered_df['Credit_Score'].value_counts().idxmax()
top_pct = (filtered_df['Credit_Score'].value_counts().max() / len(filtered_df)) * 100
st.info(
    f"💡 **Live Cohort Insight:** Within your selected filters, **{top_tier}** is the dominant tier "
    f"(**{top_pct:.1f}%** of customers), carrying an average debt of **${curr_debt:,.0f}** and an average payment delay of **{curr_delay:.1f} days**."
)

# ---------------------------------------------------------
# 5. MULTI-TAB DASHBOARD LAYOUT
# ---------------------------------------------------------
tab1, tab2, tab3 = st.tabs([
    "📊 Executive Overview",
    "🔍 Risk & Behavioral Deep-Dive",
    "🧮 Risk Benchmark & Data Explorer"
])

# ==================== TAB 1: EXECUTIVE OVERVIEW ====================
with tab1:
    r1c1, r1c2 = st.columns(2)
    with r1c1:
        with st.container(border=True):
            score_counts = filtered_df['Credit_Score'].value_counts().reset_index()
            score_counts.columns = ['Credit_Score', 'Count']
            fig_pie = px.pie(
                score_counts, names='Credit_Score', values='Count', hole=0.5,
                color='Credit_Score', color_discrete_map=COLOR_MAP,
                category_orders={'Credit_Score': SCORE_ORDER}
            )
            fig_pie.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(style_fig(fig_pie, "Credit Score Tier Share"), use_container_width=True)

    with r1c2:
        with st.container(border=True):
            if 'Credit_Mix' in filtered_df.columns:
                fig_mix = px.histogram(
                    filtered_df, x='Credit_Mix', color='Credit_Score', barmode='group',
                    color_discrete_map=COLOR_MAP, labels=LABELS,
                    category_orders={'Credit_Score': SCORE_ORDER}
                )
                st.plotly_chart(style_fig(fig_mix, "Credit Mix Quality vs. Credit Score"), use_container_width=True)

    r2c1, r2c2 = st.columns(2)
    with r2c1:
        with st.container(border=True):
            if 'Delay_from_due_date' in filtered_df.columns:
                fig_box = px.box(
                    filtered_df, x='Credit_Score', y='Delay_from_due_date',
                    color='Credit_Score', color_discrete_map=COLOR_MAP,
                    labels=LABELS, category_orders={'Credit_Score': SCORE_ORDER}
                )
                st.plotly_chart(style_fig(fig_box, "Payment Delay Distribution by Credit Tier"), use_container_width=True)

    with r2c2:
        with st.container(border=True):
            sample_df = filtered_df.sample(n=min(3000, len(filtered_df)), random_state=42)
            hover_cols = [c for c in ['Interest_Rate', 'Num_of_Loan', 'Occupation'] if c in sample_df.columns]
            fig_scatter = px.scatter(
                sample_df, x='Annual_Income', y='Outstanding_Debt',
                color='Credit_Score', opacity=0.65, color_discrete_map=COLOR_MAP,
                labels=LABELS, category_orders={'Credit_Score': SCORE_ORDER},
                hover_data=hover_cols
            )
            st.plotly_chart(style_fig(fig_scatter, "Annual Income vs. Outstanding Debt"), use_container_width=True)

# ==================== TAB 2: BEHAVIORAL DEEP-DIVE ====================
with tab2:
    d1c1, d1c2 = st.columns(2)
    with d1c1:
        with st.container(border=True):
            if 'Credit_Utilization_Ratio' in filtered_df.columns:
                fig_violin = px.violin(
                    filtered_df, x='Credit_Score', y='Credit_Utilization_Ratio',
                    color='Credit_Score', box=True, points=False,
                    color_discrete_map=COLOR_MAP, labels=LABELS,
                    category_orders={'Credit_Score': SCORE_ORDER}
                )
                st.plotly_chart(style_fig(fig_violin, "Credit Utilization Density by Tier"), use_container_width=True)

    with d1c2:
        with st.container(border=True):
            if 'Occupation' in filtered_df.columns and 'Payment_of_Min_Amount' in filtered_df.columns:
                sample_sun = filtered_df.sample(n=min(5000, len(filtered_df)), random_state=42)
                fig_sun = px.sunburst(
                    sample_sun,
                    path=['Credit_Score', 'Occupation', 'Payment_of_Min_Amount'],
                    color='Credit_Score', color_discrete_map=COLOR_MAP
                )
                st.plotly_chart(style_fig(fig_sun, "Hierarchy: Score → Occupation → Minimum Payment"), use_container_width=True)

    with st.container(border=True):
        heatmap_df = filtered_df.copy()
        heatmap_df['Credit_Score_Num'] = heatmap_df['Credit_Score'].map({'Good': 2, 'Standard': 1, 'Poor': 0})

        best_cols = [
            'Credit_Score_Num', 'Outstanding_Debt', 'Annual_Income', 'Interest_Rate',
            'Delay_from_due_date', 'Credit_Utilization_Ratio', 'Total_EMI_per_month'
        ]
        avail_cols = [c for c in best_cols if c in heatmap_df.columns]
        pretty_names = {
            'Credit_Score_Num': 'Credit Score (0-2)',
            'Outstanding_Debt': 'Outstanding Debt',
            'Annual_Income': 'Annual Income',
            'Interest_Rate': 'Interest Rate (%)',
            'Delay_from_due_date': 'Payment Delay (Days)',
            'Credit_Utilization_Ratio': 'Credit Utilization (%)',
            'Total_EMI_per_month': 'Monthly EMI'
        }
        corr_matrix = heatmap_df[avail_cols].corr().rename(index=pretty_names, columns=pretty_names)
        fig_heat = px.imshow(
            corr_matrix, text_auto='.2f', aspect="auto",
            color_continuous_scale='RdBu_r', origin='lower'
        )
        st.plotly_chart(style_fig(fig_heat, "Pearson Correlation Matrix of Key Financial Drivers"), use_container_width=True)

# ==================== TAB 3: RISK BENCHMARK & EXPLORER ====================
with tab3:
    st.subheader("Customer Profile Risk Benchmark")
    st.caption("Adjust the sliders below to compare a hypothetical customer profile against the historical Good, Standard, and Poor tier averages.")

    b_col1, b_col2 = st.columns([1, 2])
    with b_col1:
        with st.container(border=True):
            in_income = st.number_input("Annual Income ($)", min_value=1000, max_value=250000, value=int(base_income), step=1000)
            in_debt = st.slider("Outstanding Debt ($)", 0, int(df['Outstanding_Debt'].max()), int(base_debt))
            in_delay = st.slider("Payment Delay (Days)", 0, 65, int(base_delay))
            in_rate = st.slider("Interest Rate (%)", 1, int(df['Interest_Rate'].max()), int(base_rate))

            # Compare input against tier averages using standardized Euclidean distance
            compare_feats = ['Annual_Income', 'Outstanding_Debt', 'Delay_from_due_date', 'Interest_Rate']
            valid_feats = [f for f in compare_feats if f in df.columns]
            tier_means = df.groupby('Credit_Score')[valid_feats].mean()
            feat_stds = df[valid_feats].std().replace(0, 1)

            user_vec = pd.Series({
                'Annual_Income': in_income,
                'Outstanding_Debt': in_debt,
                'Delay_from_due_date': in_delay,
                'Interest_Rate': in_rate
            })[valid_feats]

            distances = {}
            for tier in tier_means.index:
                z_diff = (tier_means.loc[tier] - user_vec) / feat_stds
                distances[tier] = np.sqrt((z_diff ** 2).sum())

            closest_tier = min(distances, key=distances.get)
            badge_fn = st.success if closest_tier == 'Good' else (st.warning if closest_tier == 'Standard' else st.error)
            badge_fn(f"**Closest Statistical Benchmark:** `{closest_tier}` Credit Profile")

    with b_col2:
        with st.container(border=True):
            bench_df = tier_means.reindex([t for t in SCORE_ORDER if t in tier_means.index]).reset_index()
            user_row = pd.DataFrame([{
                'Credit_Score': 'Test Applicant',
                'Annual_Income': in_income,
                'Outstanding_Debt': in_debt,
                'Delay_from_due_date': in_delay,
                'Interest_Rate': in_rate
            }])
            plot_bench = pd.concat([bench_df, user_row], ignore_index=True)

            metric_choice = st.selectbox(
                "Compare Applicant vs. Tier Averages on:",
                options=valid_feats,
                format_func=lambda x: LABELS.get(x, x)
            )
            bench_colors = {**COLOR_MAP, 'Test Applicant': '#3498db'}
            fig_bench = px.bar(
                plot_bench, x='Credit_Score', y=metric_choice, color='Credit_Score',
                color_discrete_map=bench_colors, text_auto='.1f', labels=LABELS
            )
            st.plotly_chart(style_fig(fig_bench, f"Applicant vs. Tier Benchmarks ({LABELS.get(metric_choice, metric_choice)})"), use_container_width=True)

    # Formatted Cohort Summary Table
    with st.container(border=True):
        st.subheader("Cohort Financial Profile Summary")
        summary_cols = [c for c in ['Annual_Income', 'Outstanding_Debt', 'Interest_Rate', 'Delay_from_due_date', 'Credit_Utilization_Ratio'] if c in filtered_df.columns]
        summary_table = filtered_df.groupby('Credit_Score')[summary_cols].mean().reindex(
            [t for t in SCORE_ORDER if t in filtered_df['Credit_Score'].unique()]
        )
        summary_table = summary_table.rename(columns=LABELS)
        st.dataframe(summary_table.style.format("{:,.2f}"), use_container_width=True)

    # Sample Raw Records Viewer
    with st.expander("🔎 Inspect Sample Filtered Records (First 100 Rows)"):
        st.dataframe(filtered_df.head(100), use_container_width=True)