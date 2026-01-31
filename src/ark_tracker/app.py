import streamlit as st
import pandas as pd
import altair as alt
from ark_tracker.db import db
from ark_tracker.analyzer import analyzer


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

st.title("ARK Funds Tracker (ARKF)")

# Load data
latest_df = db.get_latest_holdings()
snapshots = db.get_all_snapshots_timestamps()

if latest_df.empty:
    st.warning("No data available yet. Please run the scheduler to fetch data.")
else:
    snapshot_time = latest_df["snapshot_time"].iloc[0]
    st.markdown(f"**Latest Snapshot:** {snapshot_time}")

    # Top 10 Holdings
    st.header("Top 10 Holdings")

    # Ensure shares/market_value are numeric for sorting
    # They should be from DB, but let's be safe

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
        # Let user select reference snapshot
        # snapshots[0] is latest
        prev_snapshot_time = st.selectbox(
            "Compare with:", snapshots[1:], format_func=lambda x: str(x)
        )

        df_old = db.get_holdings_by_time(prev_snapshot_time)

        changes = analyzer.compare_snapshots(latest_df, df_old)

        if not changes.empty:
            # Format diffs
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
