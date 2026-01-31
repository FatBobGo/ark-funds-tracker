import pandas as pd


class Analyzer:
    def compare_snapshots(
        self, df_new: pd.DataFrame, df_old: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Compares two snapshot DataFrames to find changes in shares/weight.
        Returns a DataFrame containing the changes.
        """
        if df_new.empty:
            return pd.DataFrame()

        if df_old.empty:
            # Everything is new
            changes = df_new.copy()
            changes["change_type"] = "NEW ENTRY"
            changes["shares_diff"] = changes["shares"]
            return changes

        # Merge on ticker to find differences
        # Assuming ticker is unique per fund

        # Rename cols for merge
        df_new_s = df_new[
            ["ticker", "company", "shares", "weight", "market_value"]
        ].set_index("ticker")
        df_old_s = df_old[["ticker", "shares", "weight"]].set_index("ticker")

        # Align
        joined = df_new_s.join(df_old_s, lsuffix="_new", rsuffix="_old", how="outer")

        comparison = []

        for ticker, row in joined.iterrows():
            shares_new = row["shares_new"] if pd.notna(row["shares_new"]) else 0
            shares_old = row["shares_old"] if pd.notna(row["shares_old"]) else 0

            weight_new = row["weight_new"] if pd.notna(row["weight_new"]) else 0
            weight_old = row["weight_old"] if pd.notna(row["weight_old"]) else 0

            diff_shares = shares_new - shares_old
            company = (
                row["company"] if pd.notna(row["company"]) else "Unknown (Exited)"
            )  # If exited, might not be in new

            # Use a small epsilon for float comparison to avoid false positives
            epsilon = 1e-6

            change_type = "UNCHANGED"
            if shares_old == 0 and shares_new > 0:
                change_type = "NEW BUY"
            elif shares_new == 0 and shares_old > 0:
                change_type = "SOLD OUT"
            elif diff_shares > epsilon:
                change_type = "INCREASED"
            elif diff_shares < -epsilon:
                change_type = "DECREASED"

            if change_type != "UNCHANGED":
                comparison.append(
                    {
                        "ticker": ticker,
                        "company": company,
                        "change_type": change_type,
                        "shares_new": shares_new,
                        "shares_old": shares_old,
                        "shares_diff": diff_shares,
                        "weight_new": weight_new,
                        "weight_old": weight_old,
                        "weight_diff": weight_new - weight_old,
                    }
                )

        return pd.DataFrame(comparison)


analyzer = Analyzer()
