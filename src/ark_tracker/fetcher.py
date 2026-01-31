import pandas as pd
import requests
import io
from ark_tracker.config import config
from ark_tracker.logger import logger


class Fetcher:
    def __init__(self, fund_id: str = None, url: str = None):
        """
        Initialize fetcher for a specific fund.

        Args:
            fund_id: Fund identifier (e.g., 'ARKF', 'ARKQ')
            url: Direct URL override (optional)
        """
        if url:
            self.url = url
            self.fund_id = fund_id or "CUSTOM"
        elif fund_id and fund_id in config.FUNDS:
            self.url = config.FUNDS[fund_id]["url"]
            self.fund_id = fund_id
        else:
            # Default to ARKF for backwards compatibility
            self.url = config.FUNDS["ARKF"]["url"]
            self.fund_id = "ARKF"

    def fetch_data(self) -> pd.DataFrame:
        """
        Downloads data from the configured URL and returns a cleaned DataFrame.
        """
        logger.info(f"Fetching {self.fund_id} data from {self.url}...")
        try:
            # Add headers to mimic a browser to avoid 403s potentially
            headers = {
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.114 Safari/537.36"
            }
            response = requests.get(self.url, headers=headers, timeout=30)
            response.raise_for_status()

            # Read CSV from content
            content = response.content.decode("utf-8")

            # Use pandas read_csv
            df = pd.read_csv(io.StringIO(content))

            # Clean up the dataframe
            df = self._clean_data(df)

            if df.empty:
                logger.warning(f"Fetched {self.fund_id} data is empty.")
            else:
                logger.info(f"Successfully fetched {len(df)} rows for {self.fund_id}.")

            return df

        except Exception as e:
            logger.error(f"Error fetching {self.fund_id} data: {e}")
            raise

    def _clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Cleans the ARK funds dataframe.
        - Standardizes column names
        - Removes empty rows or disclaimer rows
        """
        # Drop rows where 'fund' (usually first column) is NaN
        df = df.dropna(subset=[df.columns[0]])

        # Normalize column names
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
            logger.warning(
                f"Missing expected columns: {missing}. Available: {df.columns.tolist()}"
            )

        # Enforce numeric types
        numeric_cols = ["shares", "market_value", "weight"]
        for col in numeric_cols:
            if col in df.columns:
                if df[col].dtype == "object":
                    df[col] = (
                        df[col].astype(str).str.replace(r"[^\d.-]", "", regex=True)
                    )
                df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

        return df


def fetch_all_funds() -> dict:
    """
    Fetches data for all configured funds.

    Returns:
        Dictionary mapping fund_id -> DataFrame
    """
    results = {}
    for fund_id in config.FUNDS:
        try:
            fetcher = Fetcher(fund_id=fund_id)
            results[fund_id] = fetcher.fetch_data()
        except Exception as e:
            logger.error(f"Failed to fetch {fund_id}: {e}")
            results[fund_id] = pd.DataFrame()
    return results


# Legacy singleton for backwards compatibility
fetcher = Fetcher()
