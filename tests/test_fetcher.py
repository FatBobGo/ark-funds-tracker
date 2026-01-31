import pandas as pd
import io
from unittest.mock import patch, MagicMock
from src.ark_tracker.fetcher import fetcher


def test_fetch_data_success():
    mock_csv = """date,fund,company,ticker,cusip,shares,market value ($),weight (%)
2023-10-27,ARKF,Coinbase Global Inc,COIN,19260Q1050,1000,50000,5.0
2023-10-27,ARKF,Block Inc,SQ,8522341036,2000,40000,4.0"""

    with patch("requests.get") as mock_get:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.content = mock_csv.encode("utf-8")
        mock_get.return_value = mock_response

        df = fetcher.fetch_data()

        assert len(df) == 2
        assert "shares" in df.columns
        assert df.iloc[0]["ticker"] == "COIN"
        assert df.iloc[0]["shares"] == 1000


def test_fetch_data_empty():
    mock_csv = """date,fund,company,ticker,cusip,shares,market value ($),weight (%)
"""
    with patch("requests.get") as mock_get:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.content = mock_csv.encode("utf-8")
        mock_get.return_value = mock_response

        df = fetcher.fetch_data()
        assert df.empty
