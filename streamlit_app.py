from __future__ import annotations

from html import escape

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from data import (
    assessment_group,
    company_theme_matrix,
    csv_bytes,
    filter_myths,
    headline_stats,
    load_all_data,
)


UGA_RED = "#BA0C2F"
BLACK = "#111111"
DARK_GRAY = "#4B4B4B"
LIGHT_GRAY = "#F3F4F6"
MID_GRAY = "#9CA3AF"
WHITE = "#FFFFFF"
GOLD = "#C69214"
BLUE = "#2D6A9F"

PLOTLY_CONFIG = {
    "displaylogo": False,
    "modeBarButtonsToRemove": ["lasso2d", "select2d"],
    "responsive": True,
}


st.set_page_config(
    page_title="Ford EV Research Dashboard",
    page_icon="F",
    layout="wide",
    initial_sidebar_state="expanded",
)


def apply_styles() -> None:
    st.markdown(
        f"""
        <style>
        :root {{
            --uga-red: {UGA_RED};
            --ink: {BLACK};
            --muted: {DARK_GRAY};
            --surface: {LIGHT_GRAY};
        }}
        .stApp {{ background: #FFFFFF; color: var(--ink); }}
        [data-testid="stSidebar"] {{
            background: #111111;
            border-right: 4px solid var(--uga-red);
        }}
        [data-testid="stSidebar"] * {{ color: #FFFFFF; }}
        [data-testid="stSidebar"] label {{ color: #FFFFFF !important; }}
        [data-testid="stSidebar"] [role="radiogroup"] label {{
            padding: 0.35rem 0;
        }}
        h1, h2, h3 {{ color: var(--ink); letter-spacing: -0.02em; }}
        h1 {{ font-size: 2.35rem !important; }}
        .eyebrow {{
            color: var(--uga-red);
            font-size: 0.78rem;
            font-weight: 800;
            letter-spacing: 0.11em;
            text-transform: uppercase;
            margin-bottom: 0.25rem;
        }}
        .page-subtitle {{
            color: var(--muted);
            font-size: 1.05rem;
            max-width: 900px;
            margin-top: -0.55rem;
            margin-bottom: 1.35rem;
        }}
        .hero {{
            border-radius: 16px;
            padding: 2.1rem 2.2rem;
            background: linear-gradient(120deg, #111111 0%, #282828 67%, #4D0716 100%);
            color: #FFFFFF;
            margin-bottom: 1.3rem;
            border-bottom: 5px solid var(--uga-red);
        }}
        .hero h1 {{ color: #FFFFFF; margin: 0.3rem 0 0.45rem 0; }}
        .hero p {{ color: #E5E7EB; font-size: 1.05rem; max-width: 880px; margin: 0; }}
        .hero .eyebrow {{ color: #F8A9BB; }}
        [data-testid="stMetric"] {{
            background: #FFFFFF;
            border: 1px solid #E5E7EB;
            border-top: 4px solid var(--uga-red);
            border-radius: 10px;
            padding: 1rem 1.05rem;
            box-shadow: 0 4px 18px rgba(0,0,0,0.04);
        }}
        [data-testid="stMetricLabel"] {{ color: var(--muted); font-weight: 650; }}
        [data-testid="stMetricValue"] {{ color: var(--ink); }}
        .insight-card {{
            border: 1px solid #E5E7EB;
            border-left: 5px solid var(--uga-red);
            border-radius: 10px;
            background: #FFFFFF;
            padding: 1.05rem 1.1rem;
            min-height: 150px;
            box-shadow: 0 4px 18px rgba(0,0,0,0.035);
        }}
        .insight-card h4 {{ margin: 0 0 0.45rem 0; color: var(--ink); font-size: 1.02rem; }}
        .insight-card p {{ margin: 0; color: var(--muted); line-height: 1.48; }}
        .method-note {{
            background: #F9FAFB;
            border: 1px solid #E5E7EB;
            border-radius: 10px;
            padding: 0.9rem 1rem;
            color: var(--muted);
            font-size: 0.92rem;
        }}
        .section-rule {{
            height: 4px;
            width: 54px;
            background: var(--uga-red);
            margin: 0.15rem 0 1rem 0;
            border-radius: 2px;
        }}
        .sidebar-brand {{ padding: 0.65rem 0 1.1rem 0; }}
        .sidebar-brand .mark {{
            width: 44px;
            height: 44px;
            border-radius: 50%;
            background: var(--uga-red);
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-weight: 900;
            font-size: 1.2rem;
            margin-bottom: 0.65rem;
        }}
        .sidebar-brand h3 {{ color: #FFFFFF; margin: 0; font-size: 1.1rem; }}
        .sidebar-brand p {{ color: #BFC3C9; margin: 0.2rem 0 0 0; font-size: 0.83rem; }}
        div[data-testid="stDataFrame"] {{ border: 1px solid #E5E7EB; border-radius: 8px; }}
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_data(show_spinner=False)
def get_data() -> dict[str, pd.DataFrame]:
    return load_all_data()


def section_header(title: str, subtitle: str | None = None) -> None:
    st.markdown(f"## {escape(title)}")
    st.markdown('<div class="section-rule"></div>', unsafe_allow_html=True)
    if subtitle:
        st.caption(subtitle)


def page_header(label: str, title: str, subtitle: str) -> None:
    st.markdown(f'<div class="eyebrow">{escape(label)}</div>', unsafe_allow_html=True)
    st.title(title)
    st.markdown(f'<div class="page-subtitle">{escape(subtitle)}</div>', unsafe_allow_html=True)


def insight_card(title: str, body: str) -> None:
    st.markdown(
        f'<div class="insight-card"><h4>{escape(title)}</h4><p>{escape(body)}</p></div>',
        unsafe_allow_html=True,
    )


def style_figure(fig: go.Figure, height: int = 430) -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=20, r=18, t=55, b=25),
        font=dict(family="Arial, sans-serif", color=BLACK, size=13),
        title_font=dict(size=18, color=BLACK),
        legend_title_text="",
        hoverlabel=dict(bgcolor=WHITE, font_color=BLACK),
    )
    fig.update_xaxes(showgrid=False, linecolor="#D1D5DB")
    fig.update_yaxes(gridcolor="#E5E7EB", zerolinecolor="#D1D5DB")
    return fig


def overview_page(data: dict[str, pd.DataFrame]) -> None:
    stats = headline_stats(data)
    st.markdown(
        """
        <div class="hero">
            <div class="eyebrow">Bendle Research</div>
            <h1>Ford electric vehicle research</h1>
            <p>Explore how automotive brands address EV misconceptions, how Ford's electrified portfolio has developed, and how the company's public targets have changed over time.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cols = st.columns(5)
    metrics = [
        ("Automotive brands", f"{stats['brands']:,}"),
        ("Company myth entries", f"{stats['myth_entries']:,}"),
        ("EV themes", f"{stats['themes']:,}"),
        ("Ford report years", "2011–2025"),
        ("Ford reports screened", f"{stats['ford_reports']:,}"),
    ]
    for col, (label, value) in zip(cols, metrics):
        col.metric(label, value)

    st.write("")
    section_header("Research at a glance")

    top_theme = (
        data["myths_enriched"]
        .groupby("Theme")
        .agg(entries=("Entry ID", "count"), brands=("Brand", "nunique"))
        .sort_values(["entries", "brands"], ascending=False)
        .iloc[0]
    )
    retail_2020 = data["retail"].loc[data["retail"]["Year"] == 2020].iloc[0]
    retail_2025 = data["retail"].loc[data["retail"]["Year"] == 2025].iloc[0]
    model_e_2024 = data["model_e"].loc[data["model_e"]["Year"] == 2024].iloc[0]
    model_e_2025 = data["model_e"].loc[data["model_e"]["Year"] == 2025].iloc[0]

    cards = st.columns(3)
    with cards[0]:
        insight_card(
            "Range remains the leading message theme",
            f"Range and road trips appears in {int(top_theme['entries'])} company entries across {int(top_theme['brands'])} brands, followed by charging access.",
        )
    with cards[1]:
        insight_card(
            "Reported electrified retail expanded",
            f"Ford's reported electrified retail increased from {int(retail_2020['Electrified total']):,} in 2020 to {int(retail_2025['Electrified total']):,} in 2025. The reporting denominator changes in 2024, so share comparisons require caution.",
        )
    with cards[2]:
        ebit_improvement = model_e_2025["EBIT ($M)"] - model_e_2024["EBIT ($M)"]
        insight_card(
            "Model e volume recovered, but losses continued",
            f"Model e wholesales reached {int(model_e_2025['Wholesale units']):,} in 2025. EBIT remained negative at ${abs(model_e_2025['EBIT ($M)'])/1000:.1f}B, an improvement of ${ebit_improvement:,.0f}M from 2024.",
        )

    st.write("")
    section_header("How the datasets fit together")
    research_map = pd.DataFrame(
        [
            {
                "Research view": "EV myths and messaging",
                "Unit of analysis": "Company-published myth or misconception",
                "Coverage": "10 automotive brands; 57 entries; 18 themes",
                "Use": "Compare message emphasis, responses, and qualifications",
            },
            {
                "Research view": "Ford historical performance",
                "Unit of analysis": "Annual reported operating metric",
                "Coverage": "Retail sales, powertrain mix, and Model e, 2020–2025",
                "Use": "Trace changes in volume, share, revenue, investment, and EBIT",
            },
            {
                "Research view": "Targets and milestones",
                "Unit of analysis": "Public disclosure from a Ford report",
                "Coverage": "43 targets, plans, milestones, and actuals from 2011–2025 reports",
                "Use": "Review how the stated EV strategy evolved over time",
            },
        ]
    )
    st.dataframe(research_map, hide_index=True, use_container_width=True)
    st.markdown(
        '<div class="method-note"><strong>Interpretation:</strong> These datasets belong in one dashboard, but they should not be merged row-by-row. They measure different subjects at different levels and time periods.</div>',
        unsafe_allow_html=True,
    )


def myths_page(data: dict[str, pd.DataFrame]) -> None:
    page_header(
        "Company messaging",
        "EV myths and misconceptions",
        "Compare which themes automotive brands address, how often those themes appear, and how the research qualifies each claim.",
    )

    myths = data["myths_enriched"]
    brands = sorted(myths["Brand"].dropna().unique())
    themes = sorted(myths["Theme"].dropna().unique())
    groups = [
        "False or overstated",
        "Context-dependent or mixed",
        "Real concern",
        "Subjective or unresolved",
    ]

    with st.expander("Filter company myth entries", expanded=True):
        c1, c2, c3 = st.columns(3)
        selected_brands = c1.multiselect("Brands", brands, placeholder="All brands")
        selected_themes = c2.multiselect("Themes", themes, placeholder="All themes")
        selected_groups = c3.multiselect(
            "Assessment groups", groups, placeholder="All assessment groups"
        )

    filtered = filter_myths(
        myths,
        brands=selected_brands,
        themes=selected_themes,
        assessment_groups=selected_groups,
    )

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Visible entries", f"{len(filtered):,}")
    m2.metric("Brands represented", f"{filtered['Brand'].nunique():,}")
    m3.metric("Themes represented", f"{filtered['Theme'].nunique():,}")
    m4.metric(
        "Most common theme",
        filtered["Theme"].value_counts().index[0] if not filtered.empty else "No results",
    )

    st.write("")
    left, right = st.columns([0.88, 1.12])
    with left:
        counts = filtered["Brand"].value_counts().sort_values()
        fig = go.Figure(
            go.Bar(
                x=counts.values,
                y=counts.index,
                orientation="h",
                marker_color=UGA_RED,
                text=counts.values,
                textposition="outside",
                hovertemplate="%{y}: %{x} entries<extra></extra>",
            )
        )
        fig.update_layout(title="Myth entries by brand")
        fig.update_xaxes(title="Entries", rangemode="tozero")
        fig.update_yaxes(title="")
        st.plotly_chart(style_figure(fig), use_container_width=True, config=PLOTLY_CONFIG)

    with right:
        theme_counts = (
            filtered.groupby("Theme")
            .agg(Entries=("Entry ID", "count"), Brands=("Brand", "nunique"))
            .sort_values(["Entries", "Brands"], ascending=True)
            .tail(12)
            .reset_index()
        )
        fig = go.Figure(
            go.Bar(
                x=theme_counts["Entries"],
                y=theme_counts["Theme"],
                orientation="h",
                marker_color=BLACK,
                customdata=theme_counts[["Brands"]],
                hovertemplate=(
                    "%{y}<br>%{x} entries<br>%{customdata[0]} brands<extra></extra>"
                ),
            )
        )
        fig.update_layout(title="Most frequently addressed themes")
        fig.update_xaxes(title="Company myth entries")
        fig.update_yaxes(title="")
        st.plotly_chart(style_figure(fig), use_container_width=True, config=PLOTLY_CONFIG)

    section_header(
        "Company-theme coverage",
        "Counts show coded entries, not the prevalence of public belief in each misconception.",
    )
    matrix = company_theme_matrix(filtered) if not filtered.empty else pd.DataFrame()
    if matrix.empty:
        st.info("No records match the current filters.")
    else:
        heatmap = go.Figure(
            data=go.Heatmap(
                z=matrix.values,
                x=matrix.columns,
                y=matrix.index,
                colorscale=[[0, "#F3F4F6"], [0.35, "#F3A5B7"], [1, UGA_RED]],
                zmin=0,
                zmax=max(1, int(matrix.values.max())),
                text=matrix.values,
                texttemplate="%{text}",
                hovertemplate="%{y}<br>%{x}: %{z} entries<extra></extra>",
                colorbar=dict(title="Entries"),
            )
        )
        heatmap.update_layout(title="Coded message coverage by brand and theme")
        heatmap.update_xaxes(tickangle=-45, side="bottom")
        heatmap.update_yaxes(autorange="reversed")
        st.plotly_chart(
            style_figure(heatmap, height=560),
            use_container_width=True,
            config=PLOTLY_CONFIG,
        )

    section_header("Assessment of consolidated claims")
    theme_table = data["themes"].copy()
    if selected_themes:
        theme_table = theme_table[theme_table["Theme"].isin(selected_themes)]
    if selected_groups:
        theme_table = theme_table[theme_table["Assessment group"].isin(selected_groups)]

    group_counts = (
        theme_table["Assessment group"]
        .value_counts()
        .reindex(groups, fill_value=0)
        .reset_index()
    )
    group_counts.columns = ["Assessment group", "Themes"]
    color_map = {
        "False or overstated": UGA_RED,
        "Context-dependent or mixed": GOLD,
        "Real concern": BLUE,
        "Subjective or unresolved": DARK_GRAY,
    }
    fig = px.bar(
        group_counts,
        x="Themes",
        y="Assessment group",
        orientation="h",
        color="Assessment group",
        color_discrete_map=color_map,
        text="Themes",
    )
    fig.update_layout(title="Consolidated themes by assessment group", showlegend=False)
    fig.update_xaxes(dtick=1)
    st.plotly_chart(style_figure(fig, height=340), use_container_width=True, config=PLOTLY_CONFIG)
    st.markdown(
        '<div class="method-note">The four chart groups are derived from the workbook’s more specific assessment labels. The original wording remains visible in the detail table below.</div>',
        unsafe_allow_html=True,
    )

    st.write("")
    section_header("Filtered myth inventory")
    display_columns = [
        "Entry ID",
        "Brand",
        "Theme",
        "Company myth (paraphrased)",
        "Company response (paraphrased)",
        "AI assessment",
        "Source or interpretation limit",
        "Company source URL",
    ]
    st.dataframe(
        filtered[display_columns],
        hide_index=True,
        use_container_width=True,
        height=520,
        column_config={
            "Company source URL": st.column_config.LinkColumn(
                "Company source", display_text="Open source"
            )
        },
    )
    st.download_button(
        "Download filtered myth entries",
        data=csv_bytes(filtered[display_columns]),
        file_name="filtered_ev_myth_entries.csv",
        mime="text/csv",
    )


def ford_trends_page(data: dict[str, pd.DataFrame]) -> None:
    page_header(
        "Ford performance",
        "Electrified retail and Model e",
        "Review Ford-reported retail volumes and the financial development of the Model e segment.",
    )

    retail = data["retail"].copy()
    model_e = data["model_e"].copy()
    r25 = retail.loc[retail["Year"] == 2025].iloc[0]
    m25 = model_e.loc[model_e["Year"] == 2025].iloc[0]
    m24 = model_e.loc[model_e["Year"] == 2024].iloc[0]

    cols = st.columns(4)
    cols[0].metric("2025 electrified retail", f"{int(r25['Electrified total']):,}")
    cols[1].metric(
        "2025 electrified share",
        f"{r25['Electrified share of reported retail']:.1%}",
    )
    cols[2].metric("2025 Model e wholesales", f"{int(m25['Wholesale units']):,}")
    cols[3].metric(
        "2025 Model e EBIT",
        f"-${abs(m25['EBIT ($M)'])/1000:.2f}B",
        delta=f"${m25['EBIT ($M)'] - m24['EBIT ($M)']:,.0f}M vs. 2024",
    )

    st.write("")
    section_header("Electrified retail volume")
    volume_long = retail.melt(
        id_vars=["Year"],
        value_vars=["EV / ZEV", "HEV", "PHEV"],
        var_name="Powertrain",
        value_name="Retail volume",
    )
    fig = px.bar(
        volume_long,
        x="Year",
        y="Retail volume",
        color="Powertrain",
        barmode="stack",
        color_discrete_map={"EV / ZEV": UGA_RED, "HEV": BLACK, "PHEV": GOLD},
        custom_data=["Powertrain"],
    )
    fig.update_traces(
        hovertemplate="%{customdata[0]}<br>%{x}: %{y:,.0f}<extra></extra>"
    )
    fig.update_layout(title="Ford-reported electric and hybrid retail sales")
    fig.update_xaxes(dtick=1)
    fig.update_yaxes(title="Vehicles", tickformat=",")
    st.plotly_chart(style_figure(fig, 470), use_container_width=True, config=PLOTLY_CONFIG)

    share = go.Figure()
    share.add_trace(
        go.Scatter(
            x=retail["Year"],
            y=retail["Electrified share of reported retail"],
            mode="lines+markers+text",
            line=dict(color=UGA_RED, width=4),
            marker=dict(size=9, color=WHITE, line=dict(color=UGA_RED, width=3)),
            text=[f"{value:.1%}" for value in retail["Electrified share of reported retail"]],
            textposition="top center",
            hovertemplate="%{x}: %{y:.1%}<extra></extra>",
        )
    )
    share.add_vrect(
        x0=2023.5,
        x1=2025.5,
        fillcolor="#FDE7EC",
        opacity=0.55,
        line_width=0,
        annotation_text="Key-market denominator",
        annotation_position="top left",
    )
    share.update_layout(
        title="Electrified share of Ford's reported retail denominator",
        showlegend=False,
    )
    share.update_xaxes(dtick=1)
    share.update_yaxes(title="Share", tickformat=".0%")
    st.plotly_chart(style_figure(share, 410), use_container_width=True, config=PLOTLY_CONFIG)
    st.warning(
        "The denominator changes from global retail in 2020–2023 to key-market retail in 2024–2025. The share series therefore contains a scope break and should not be treated as fully comparable across all six years."
    )

    section_header("Model e segment economics")
    combo = make_subplots(specs=[[{"secondary_y": True}]])
    combo.add_trace(
        go.Bar(
            x=model_e["Year"],
            y=model_e["External revenue ($M)"],
            name="External revenue",
            marker_color=BLACK,
            hovertemplate="%{x}: $%{y:,.0f}M<extra>Revenue</extra>",
        ),
        secondary_y=False,
    )
    combo.add_trace(
        go.Bar(
            x=model_e["Year"],
            y=model_e["EBIT ($M)"],
            name="EBIT",
            marker_color=UGA_RED,
            hovertemplate="%{x}: $%{y:,.0f}M<extra>EBIT</extra>",
        ),
        secondary_y=False,
    )
    combo.add_trace(
        go.Scatter(
            x=model_e["Year"],
            y=model_e["Wholesale units"],
            name="Wholesale units",
            mode="lines+markers",
            line=dict(color=GOLD, width=4),
            marker=dict(size=9),
            hovertemplate="%{x}: %{y:,.0f}<extra>Wholesale units</extra>",
        ),
        secondary_y=True,
    )
    combo.update_layout(
        title="Model e revenue, EBIT, and wholesale units",
        barmode="group",
    )
    combo.update_yaxes(title_text="Revenue and EBIT ($M)", secondary_y=False)
    combo.update_yaxes(title_text="Wholesale units", tickformat=",", secondary_y=True)
    combo.update_xaxes(dtick=1)
    st.plotly_chart(style_figure(combo, 510), use_container_width=True, config=PLOTLY_CONFIG)
    st.caption(
        "Model e is a reportable segment, not a complete count of Ford EVs. Commercial EV sales may be reported in Ford Pro, while Model e includes products, services, software, and development costs."
    )

    detail_choice = st.radio(
        "Detail table",
        ["Retail sales", "Model e"],
        horizontal=True,
    )
    detail = retail if detail_choice == "Retail sales" else model_e
    st.dataframe(detail, hide_index=True, use_container_width=True, height=300)
    st.download_button(
        f"Download {detail_choice.lower()} data",
        data=csv_bytes(detail),
        file_name=f"ford_{detail_choice.lower().replace(' ', '_')}.csv",
        mime="text/csv",
    )


def timeline_page(data: dict[str, pd.DataFrame]) -> None:
    page_header(
        "Strategy over time",
        "Ford targets and milestones",
        "Explore 43 targets, plans, milestones, secured-capacity statements, and actual results preserved from Ford reports.",
    )

    targets = data["targets"].copy()
    status_order = ["Target", "Plan", "Milestone", "Secured capacity", "Actual"]
    category_options = sorted(targets["Category"].dropna().unique())
    status_options = [status for status in status_order if status in targets["Status"].unique()]
    year_min = int(targets["Report year"].min())
    year_max = int(targets["Report year"].max())

    with st.expander("Filter disclosures", expanded=True):
        c1, c2, c3 = st.columns([1.1, 1.1, 1])
        statuses = c1.multiselect("Status", status_options, placeholder="All statuses")
        categories = c2.multiselect(
            "Category", category_options, placeholder="All categories"
        )
        years = c3.slider(
            "Report-year range",
            min_value=year_min,
            max_value=year_max,
            value=(year_min, year_max),
        )

    filtered = targets[
        targets["Report year"].between(years[0], years[1], inclusive="both")
    ].copy()
    if statuses:
        filtered = filtered[filtered["Status"].isin(statuses)]
    if categories:
        filtered = filtered[filtered["Category"].isin(categories)]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Visible disclosures", f"{len(filtered):,}")
    c2.metric("Targets", f"{(filtered['Status'] == 'Target').sum():,}")
    c3.metric("Actuals", f"{(filtered['Status'] == 'Actual').sum():,}")
    c4.metric("Categories", f"{filtered['Category'].nunique():,}")

    st.write("")
    section_header("Disclosure timeline")
    if filtered.empty:
        st.info("No disclosures match the current filters.")
    else:
        plot_data = filtered.sort_values(["Report year", "Category", "Status"]).copy()
        group_sizes = plot_data.groupby(["Report year", "Category"])["Metric"].transform("size")
        group_index = plot_data.groupby(["Report year", "Category"]).cumcount()
        plot_data["Plot year"] = plot_data["Report year"].astype(float) + (
            group_index - (group_sizes - 1) / 2
        ) * 0.055
        color_map = {
            "Target": UGA_RED,
            "Plan": GOLD,
            "Milestone": BLUE,
            "Secured capacity": "#6D4C8E",
            "Actual": BLACK,
        }
        fig = px.scatter(
            plot_data,
            x="Plot year",
            y="Category",
            color="Status",
            symbol="Status",
            color_discrete_map=color_map,
            category_orders={"Status": status_order},
            hover_data={
                "Plot year": False,
                "Report year": True,
                "Metric / target year": True,
                "Metric": True,
                "Value": True,
                "Unit": True,
                "Vehicle scope": True,
                "Geography": True,
            },
        )
        fig.update_traces(marker=dict(size=13, line=dict(color=WHITE, width=1.2)))
        fig.update_layout(title="Ford EV-related disclosures by report year")
        fig.update_xaxes(
            title="Report year",
            tickmode="linear",
            dtick=1,
            range=[year_min - 0.5, year_max + 0.5],
        )
        fig.update_yaxes(title="")
        st.plotly_chart(
            style_figure(fig, 560), use_container_width=True, config=PLOTLY_CONFIG
        )

    section_header("Disclosure detail")
    columns = [
        "Report year",
        "Metric / target year",
        "Status",
        "Category",
        "Metric",
        "Value",
        "Unit",
        "Vehicle scope",
        "Geography",
        "Source file",
        "PDF page",
        "Evidence note",
    ]
    st.dataframe(
        filtered[columns].sort_values(["Report year", "Category"]),
        hide_index=True,
        use_container_width=True,
        height=520,
    )
    st.download_button(
        "Download filtered disclosures",
        data=csv_bytes(filtered[columns]),
        file_name="ford_targets_and_milestones.csv",
        mime="text/csv",
    )
    st.info(
        "Targets are historical statements, not current guidance unless a later report repeats them. The dashboard preserves each disclosure's original timing and scope."
    )


def methods_page(data: dict[str, pd.DataFrame]) -> None:
    page_header(
        "Research notes",
        "Methods and source coverage",
        "Review the scope, qualifications, and source inventories behind both research streams.",
    )

    section_header("EV myths methodology")
    method_rows = [
        (
            "Scope",
            "Automotive brand-owned English-language myth pages from the United States, United Kingdom, Australia, and global or European sources. The dataset primarily concerns battery-electric vehicles; one source covers commercial vans.",
        ),
        (
            "Sampling",
            "Purposive web search, not an exhaustive list and not a measure of public belief. Repeated web-layout sections were deduplicated. Historical prices, charger counts, forecasts, and incentives were not treated as current facts.",
        ),
        (
            "Coding",
            "Claims and responses are paraphrases, not verbatim quotations. Each company entry has one primary theme, and multiple entries can share a theme.",
        ),
        (
            "AI assessment",
            "The assessment is a source-assisted ChatGPT synthesis created October 24, 2026. It is not manufacturer language and is not a multi-model experiment.",
        ),
    ]
    for title, body in method_rows:
        with st.expander(title, expanded=title == "Scope"):
            st.write(body)

    st.subheader("Company source directory")
    company_sources = data["company_sources"].copy()
    st.dataframe(
        company_sources,
        hide_index=True,
        use_container_width=True,
        height=400,
        column_config={
            "Source URL": st.column_config.LinkColumn(
                "Source", display_text="Open source"
            )
        },
    )

    section_header("Ford source coverage")
    used = (data["source_inventory"]["Used in workbook"] == "Yes").sum()
    total = len(data["source_inventory"])
    c1, c2, c3 = st.columns(3)
    c1.metric("Reports screened", f"{total:,}")
    c2.metric("Reports used", f"{used:,}")
    c3.metric("Reports screened but not used", f"{total - used:,}")
    st.dataframe(
        data["source_inventory"],
        hide_index=True,
        use_container_width=True,
        height=480,
    )
    st.caption(
        "Duplicate annual-report and standalone 10-K versions were screened but were not counted twice in the analysis."
    )

    section_header("Key interpretation limits")
    limits = [
        "The EV-myth dataset describes company messaging, not consumer belief or the objective importance of each myth.",
        "Blank publication dates mean no date was visible on the company page; they do not mean the content is current.",
        "Ford's reported retail denominator changes scope in 2024, so the electrified-share series has a comparability break.",
        "Model e is a reportable segment, not a complete count of Ford EV activity.",
        "Historical targets and plans are not assumed to remain active unless later reporting repeats them.",
    ]
    for item in limits:
        st.markdown(f"- {item}")


def sidebar() -> str:
    with st.sidebar:
        st.markdown(
            """
            <div class="sidebar-brand">
                <div class="mark">EV</div>
                <h3>Bendle Research</h3>
                <p>Ford electric vehicle research dashboard</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        selected = st.radio(
            "Explore",
            [
                "Research overview",
                "EV myths",
                "Ford trends",
                "Targets and milestones",
                "Methods and sources",
            ],
            label_visibility="collapsed",
        )
        st.divider()
        st.caption("Research snapshot through 2025 Ford reporting and October 24, 2026 EV-myth collection.")
    return selected


def main() -> None:
    apply_styles()
    try:
        data = get_data()
    except (FileNotFoundError, ValueError, KeyError) as exc:
        st.error(f"The dashboard data could not be loaded: {exc}")
        st.stop()

    selected = sidebar()
    pages = {
        "Research overview": overview_page,
        "EV myths": myths_page,
        "Ford trends": ford_trends_page,
        "Targets and milestones": timeline_page,
        "Methods and sources": methods_page,
    }
    pages[selected](data)


if __name__ == "__main__":
    main()
