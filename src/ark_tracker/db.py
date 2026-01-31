import sqlite3
import pandas as pd
from datetime import datetime
from ark_tracker.config import config
from ark_tracker.logger import logger


class Database:
    def __init__(self, db_name: str = config.DB_NAME):
        self.db_name = db_name
        self._init_db()

    def _get_connection(self):
        return sqlite3.connect(self.db_name)

    def _init_db(self):
        """Initializes the database tables."""
        conn = self._get_connection()
        cursor = conn.cursor()

        # Table to store raw holdings snapshots
        # We store the entire CSV content or parsed rows associated with a timestamp
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS holdings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                snapshot_time TIMESTAMP,
                date TEXT,
                fund TEXT,
                company TEXT,
                ticker TEXT,
                cusip TEXT,
                shares REAL,
                market_value REAL,
                weight REAL
            )
        """)

        # Table to track download status
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS downloads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TIMESTAMP,
                status TEXT,
                row_count INTEGER
            )
        """)

        conn.commit()
        conn.close()
        logger.info(f"Database initialized: {self.db_name}")

    def save_holdings(self, df: pd.DataFrame):
        """Saves the holdings dataframe to the database."""
        conn = self._get_connection()
        try:
            timestamp = datetime.now()
            # Add snapshot_time to the dataframe
            df["snapshot_time"] = timestamp

            # Ensure columns match schema (pandas to_sql handles this usually, but good to be explicit/safe)
            # We assume df has columns: date, fund, company, ticker, cusip, shares, market value($), weight(%)
            # We need to clean/map them to our schema

            # Standardize column names if needed or expected from CSV
            # CSV headers usually: "date","fund","company","ticker","cusip","shares","market value($)","weight(%)"

            df.to_sql("holdings", conn, if_exists="append", index=False)

            # Log successful download
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO downloads (timestamp, status, row_count) VALUES (?, ?, ?)",
                (timestamp, "SUCCESS", len(df)),
            )
            conn.commit()
            logger.info(f"Saved {len(df)} rows to database.")

        except Exception as e:
            logger.error(f"Error saving holdings: {e}")
            # Log failed download
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO downloads (timestamp, status, row_count) VALUES (?, ?, ?)",
                (datetime.now(), "FAILURE", 0),
            )
            conn.commit()
            raise
        finally:
            conn.close()

    def get_latest_holdings(self) -> pd.DataFrame:
        """Retrieves the most recent holdings snapshot."""
        conn = self._get_connection()
        try:
            # Find the latest snapshot time
            query = "SELECT MAX(snapshot_time) FROM holdings"
            latest_time = pd.read_sql_query(query, conn).iloc[0, 0]

            if latest_time is None:
                return pd.DataFrame()

            query = "SELECT * FROM holdings WHERE snapshot_time = ?"
            df = pd.read_sql_query(query, conn, params=(latest_time,))
            return df
        finally:
            conn.close()

    def get_holdings_by_time(self, timestamp) -> pd.DataFrame:
        conn = self._get_connection()
        try:
            query = "SELECT * FROM holdings WHERE snapshot_time = ?"
            df = pd.read_sql_query(query, conn, params=(timestamp,))
            return df
        finally:
            conn.close()

    def get_all_snapshots_timestamps(self):
        """Returns a list of all unique snapshot timestamps."""
        conn = self._get_connection()
        try:
            query = "SELECT DISTINCT snapshot_time FROM holdings ORDER BY snapshot_time DESC"
            df = pd.read_sql_query(query, conn)
            return df["snapshot_time"].tolist()
        finally:
            conn.close()

    def get_ticker_history(self, ticker: str) -> pd.DataFrame:
        """Returns historical data for a specific ticker across all snapshots."""
        conn = self._get_connection()
        try:
            query = """
                SELECT snapshot_time, shares, market_value, weight 
                FROM holdings 
                WHERE ticker = ? 
                ORDER BY snapshot_time ASC
            """
            df = pd.read_sql_query(query, conn, params=(ticker,))
            return df
        finally:
            conn.close()

    def get_all_tickers(self) -> list:
        """Returns a list of all unique tickers."""
        conn = self._get_connection()
        try:
            query = "SELECT DISTINCT ticker FROM holdings ORDER BY ticker"
            df = pd.read_sql_query(query, conn)
            return df["ticker"].tolist()
        finally:
            conn.close()

    def get_all_funds(self) -> list:
        """Returns a list of all unique fund identifiers."""
        conn = self._get_connection()
        try:
            query = "SELECT DISTINCT fund FROM holdings ORDER BY fund"
            df = pd.read_sql_query(query, conn)
            return df["fund"].tolist()
        finally:
            conn.close()

    def get_latest_holdings_by_fund(self, fund: str) -> pd.DataFrame:
        """Retrieves the most recent holdings snapshot for a specific fund."""
        conn = self._get_connection()
        try:
            # Find the latest snapshot time for this fund
            query = "SELECT MAX(snapshot_time) FROM holdings WHERE fund = ?"
            latest_time = pd.read_sql_query(query, conn, params=(fund,)).iloc[0, 0]

            if latest_time is None:
                return pd.DataFrame()

            query = "SELECT * FROM holdings WHERE snapshot_time = ? AND fund = ?"
            df = pd.read_sql_query(query, conn, params=(latest_time, fund))
            return df
        finally:
            conn.close()

    def get_holdings_by_time_and_fund(self, timestamp, fund: str) -> pd.DataFrame:
        """Retrieves holdings for a specific timestamp and fund."""
        conn = self._get_connection()
        try:
            query = "SELECT * FROM holdings WHERE snapshot_time = ? AND fund = ?"
            df = pd.read_sql_query(query, conn, params=(timestamp, fund))
            return df
        finally:
            conn.close()

    def get_snapshots_by_fund(self, fund: str) -> list:
        """Returns a list of all unique snapshot timestamps for a specific fund."""
        conn = self._get_connection()
        try:
            query = "SELECT DISTINCT snapshot_time FROM holdings WHERE fund = ? ORDER BY snapshot_time DESC"
            df = pd.read_sql_query(query, conn, params=(fund,))
            return df["snapshot_time"].tolist()
        finally:
            conn.close()

    def get_tickers_by_fund(self, fund: str) -> list:
        """Returns a list of all unique tickers for a specific fund."""
        conn = self._get_connection()
        try:
            query = (
                "SELECT DISTINCT ticker FROM holdings WHERE fund = ? ORDER BY ticker"
            )
            df = pd.read_sql_query(query, conn, params=(fund,))
            return df["ticker"].tolist()
        finally:
            conn.close()

    def get_ticker_history_by_fund(self, ticker: str, fund: str) -> pd.DataFrame:
        """Returns historical data for a specific ticker in a specific fund."""
        conn = self._get_connection()
        try:
            query = """
                SELECT snapshot_time, shares, market_value, weight 
                FROM holdings 
                WHERE ticker = ? AND fund = ?
                ORDER BY snapshot_time ASC
            """
            df = pd.read_sql_query(query, conn, params=(ticker, fund))
            return df
        finally:
            conn.close()


db = Database()
