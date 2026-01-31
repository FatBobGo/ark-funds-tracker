import pandas as pd
import requests
import io
from ark_tracker.config import config
from ark_tracker.logger import logger


class Fetcher:
    def __init__(self, url: str = config.ARKF_CSV_URL):
        self.url = url

    def fetch_data(self) -> pd.DataFrame:
        """
        Downloads data from the configured URL and returns a cleaned DataFrame.
        """
        logger.info(f"Fetching data from {self.url}...")
        try:
            # Add headers to mimic a browser to avoid 403s potentially
            headers = {
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.114 Safari/537.36"
            }
            response = requests.get(self.url, headers=headers, timeout=30)
            response.raise_for_status()

            # Read CSV from content
            # ARK CSVs typically have a disclaimer at the bottom and standard headers
            content = response.content.decode("utf-8")

            # Use pandas read_csv
            # We assume standard ARK format
            df = pd.read_csv(io.StringIO(content))

            # Clean up the dataframe
            df = self._clean_data(df)

            if df.empty:
                logger.warning("Fetched data is empty.")
            else:
                logger.info(f"Successfully fetched {len(df)} rows.")

            return df

        except Exception as e:
            logger.error(f"Error fetching data: {e}")
            raise

    def _clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Cleans the ARK funds dataframe.
        - Standardizes column names
        - Removes empty rows or disclaimer rows
        """
        # Drop rows where 'fund' (usually first column) is NaN, which handles empty lines/disclaimers usually
        df = df.dropna(subset=[df.columns[0]])

        # Normalize column names
        # Default ARK cols: date,fund,company,ticker,cusip,shares,market value($),weight(%)
        # Map to snake_case

        column_map = {
            "date": "date",
            "fund": "fund",
            "company": "company",
            "ticker": "ticker",
            "cusip": "cusip",
            "shares": "shares",
            "market value ($)": "market_value",
            "weight (%)": "weight",
        }

        # If headers are slightly different (case sensitivity), adjust
        df.columns = df.columns.astype(str).str.lower().str.strip()

        # Rename columns
        df = df.rename(columns=column_map)

        # Fill missing tickers with company name to ensure unique index
        if "ticker" in df.columns and "company" in df.columns:
            df["ticker"] = df["ticker"].fillna(df["company"]).fillna("Unknown")

        # Ensure we have the columns we expect
        expected_cols = [
            "date",
            "fund",
            "company",
            "ticker",
            "shares",
            "market_value",
            "weight",
        ]
        missing = [c for c in expected_cols if c not in df.columns]
        if missing:
            # Try to be flexible if some columns are named differently
            logger.warning(
                f"Missing expected columns: {missing}. Available: {df.columns.tolist()}"
            )

        # Enforce numeric types
        numeric_cols = ["shares", "market_value", "weight"]
        for col in numeric_cols:
            if col in df.columns:
                # Remove commas, % and non-numeric chars (except dot/minus) if present
                if df[col].dtype == "object":
                    df[col] = (
                        df[col].astype(str).str.replace(r"[^\d.-]", "", regex=True)
                    )
                df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

        return df


fetcher = Fetcher()
