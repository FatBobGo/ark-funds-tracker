import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()


class Config:
    # Fund configurations: name -> CSV URL
    FUNDS = {
        "ARKF": {
            "name": "ARK Blockchain & Fintech Innovation ETF",
            "url": os.getenv(
                "ARKF_CSV_URL",
                "https://assets.ark-funds.com/fund-documents/funds-etf-csv/ARK_BLOCKCHAIN_&_FINTECH_INNOVATION_ETF_ARKF_HOLDINGS.csv",
            ),
        },
        "ARKQ": {
            "name": "ARK Autonomous Technology & Robotics ETF",
            "url": os.getenv(
                "ARKQ_CSV_URL",
                "https://assets.ark-funds.com/fund-documents/funds-etf-csv/ARK_AUTONOMOUS_TECHNOLOGY_&_ROBOTICS_ETF_ARKQ_HOLDINGS.csv",
            ),
        },
    }

    # Legacy support
    ARKF_CSV_URL = FUNDS["ARKF"]["url"]

    DB_NAME = os.getenv("DB_NAME", "ark_funds.db")
    FETCH_INTERVAL_MINUTES = int(os.getenv("FETCH_INTERVAL_MINUTES", "30"))


config = Config()
