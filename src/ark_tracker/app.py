import streamlit as st
import pandas as pd
import altair as alt
from ark_tracker.db import db
from ark_tracker.analyzer import analyzer
from ark_tracker.config import config


def format_number(num):
    if abs(num) >= 1_000_000_000:
        return f"{num / 1_000_000_000:.2f}B"
    elif abs(num) >= 1_000_000:
        return f"{num / 1_000_000:.2f}M"
    elif abs(num) >= 1_000:
        return f"{num / 1_000:.2f}K"
    else:
        return f"{num:.2f}"


def format_currency(num):
    if abs(num) >= 1_000_000_000:
        return f"${num / 1_000_000_000:.2f}B"
    elif abs(num) >= 1_000_000:
        return f"${num / 1_000_000:.2f}M"
    elif abs(num) >= 1_000:
        return f"${num / 1_000:.2f}K"
    else:
        return f"${num:.2f}"


st.set_page_config(page_title="ARK Funds Tracker", page_icon="📈", layout="wide")

st.title("ARK Funds Tracker")

# Sidebar for fund selection
st.sidebar.header("Fund Selection")

# Get available funds - prioritize configured funds
available_funds = list(config.FUNDS.keys())

# Create fund options with names
fund_options = {
    fund_id: f"{fund_id} - {config.FUNDS[fund_id]['name']}"
    for fund_id in available_funds
}

selected_fund = st.sidebar.selectbox(
    "Select Fund:",
    options=available_funds,
    format_func=lambda x: fund_options.get(x, x),
)

st.sidebar.markdown("---")
st.sidebar.markdown("**Tracked Funds:**")
for fund_id, fund_info in config.FUNDS.items():
    st.sidebar.markdown(f"- **{fund_id}**: {fund_info['name']}")

# Load data for selected fund
latest_df = db.get_latest_holdings_by_fund(selected_fund)
snapshots = db.get_snapshots_by_fund(selected_fund)

if latest_df.empty:
    st.warning(
        f"No data available for {selected_fund} yet. Please run the scheduler to fetch data."
    )
else:
    snapshot_time = latest_df["snapshot_time"].iloc[0]
    st.markdown(f"**Fund:** {selected_fund} | **Latest Snapshot:** {snapshot_time}")

    # Top 10 Holdings
    st.header("Top 10 Holdings")

    top_10 = latest_df.sort_values(by="weight", ascending=False).head(10).copy()

    # Create formatted columns for display
    top_10["Shares"] = top_10["shares"].apply(format_number)
    top_10["Market Value"] = top_10["market_value"].apply(format_currency)

    # Use columns for layout
    col1, col2 = st.columns([2, 1])

    with col1:
        st.dataframe(
            top_10[["company", "ticker", "weight", "Shares", "Market Value"]],
            width="stretch",
            hide_index=True,
            column_config={
                "weight": st.column_config.NumberColumn("Weight (%)", format="%.2f%%"),
            },
        )

    with col2:
        # Pie chart of top 10 vs Rest
        top_10_weight = top_10["weight"].sum()
        other_weight = 100 - top_10_weight

        pie_data = pd.DataFrame(
            {"Category": ["Top 10", "Others"], "Weight": [top_10_weight, other_weight]}
        )

        c = (
            alt.Chart(pie_data)
            .mark_arc(innerRadius=50)
            .encode(
                theta=alt.Theta(field="Weight", type="quantitative"),
                color=alt.Color(field="Category", type="nominal"),
                tooltip=["Category", "Weight"],
            )
        )
        st.altair_chart(c, width="stretch")

    # Change Tracking
    st.header("Changes Since Previous Snapshot")

    if len(snapshots) > 1:
        prev_snapshot_time = st.selectbox(
            "Compare with:", snapshots[1:], format_func=lambda x: str(x)
        )

        df_old = db.get_holdings_by_time_and_fund(prev_snapshot_time, selected_fund)

        changes = analyzer.compare_snapshots(latest_df, df_old)

        if not changes.empty:
            changes["Shares Diff"] = changes["shares_diff"].apply(
                lambda x: f"{x:+.0f}" if abs(x) < 1000 else format_number(x)
            )

            st.dataframe(
                changes[
                    ["ticker", "company", "change_type", "Shares Diff", "weight_diff"]
                ],
                width="stretch",
                column_config={
                    "weight_diff": st.column_config.NumberColumn(
                        "Weight Diff (%)", format="%+.2f%%"
                    ),
                },
            )

            # Highlight biggest movers
            st.subheader("Biggest Movers (Shares)")
            biggest_movers = (
                changes.loc[
                    changes["shares_diff"].abs().sort_values(ascending=False).index
                ]
                .head(5)
                .copy()
            )

            biggest_movers["Shares Diff"] = biggest_movers["shares_diff"].apply(
                lambda x: f"{x:+.0f}" if abs(x) < 1000 else format_number(x)
            )

            st.dataframe(
                biggest_movers[["ticker", "Shares Diff"]],
            )

        else:
            st.info("No changes detected between these snapshots.")

    else:
        st.info("Need at least two snapshots to calculate changes.")

    # Raw Data
    with st.expander("Full Holdings List"):
        display_df = latest_df.copy()
        display_df["Shares"] = display_df["shares"].apply(format_number)
        display_df["Market Value"] = display_df["market_value"].apply(format_currency)

        st.dataframe(
            display_df[
                [
                    "date",
                    "fund",
                    "company",
                    "ticker",
                    "Shares",
                    "Market Value",
                    "weight",
                ]
            ],
            column_config={
                "weight": st.column_config.NumberColumn("Weight (%)", format="%.2f%%"),
            },
        )

    # Stock Tracker
    st.header("Stock Tracker")

    fund_tickers = db.get_tickers_by_fund(selected_fund)

    if fund_tickers:
        selected_ticker = st.selectbox("Select a stock to track:", fund_tickers)

        if selected_ticker:
            history_df = db.get_ticker_history_by_fund(selected_ticker, selected_fund)

            if not history_df.empty:
                history_df["snapshot_time"] = pd.to_datetime(
                    history_df["snapshot_time"]
                )

                st.subheader(f"History for {selected_ticker}")

                chart_col1, chart_col2 = st.columns(2)

                with chart_col1:
                    st.markdown("**Shares Over Time**")
                    shares_chart = (
                        alt.Chart(history_df)
                        .mark_line(point=True, color="#1f77b4")
                        .encode(
                            x=alt.X("snapshot_time:T", title="Snapshot Time"),
                            y=alt.Y("shares:Q", title="Shares"),
                            tooltip=[
                                alt.Tooltip("snapshot_time:T", title="Time"),
                                alt.Tooltip("shares:Q", title="Shares", format=",.0f"),
                            ],
                        )
                        .properties(height=300)
                    )
                    st.altair_chart(shares_chart, width="stretch")

                with chart_col2:
                    st.markdown("**Market Value Over Time**")
                    value_chart = (
                        alt.Chart(history_df)
                        .mark_line(point=True, color="#2ca02c")
                        .encode(
                            x=alt.X("snapshot_time:T", title="Snapshot Time"),
                            y=alt.Y("market_value:Q", title="Market Value ($)"),
                            tooltip=[
                                alt.Tooltip("snapshot_time:T", title="Time"),
                                alt.Tooltip(
                                    "market_value:Q", title="Value", format="$,.2f"
                                ),
                            ],
                        )
                        .properties(height=300)
                    )
                    st.altair_chart(value_chart, width="stretch")

                with st.expander("View Historical Data"):
                    display_history = history_df.copy()
                    display_history["Shares"] = display_history["shares"].apply(
                        format_number
                    )
                    display_history["Market Value"] = display_history[
                        "market_value"
                    ].apply(format_currency)

                    st.dataframe(
                        display_history[
                            ["snapshot_time", "Shares", "Market Value", "weight"]
                        ],
                        column_config={
                            "weight": st.column_config.NumberColumn(
                                "Weight (%)", format="%.2f%%"
                            ),
                        },
                        hide_index=True,
                    )
            else:
                st.info(f"No historical data found for {selected_ticker}.")
    else:
        st.info(
            "No stocks available to track yet. Please run the scheduler to fetch data."
        )
