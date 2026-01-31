import schedule
import time
from ark_tracker.fetcher import Fetcher
from ark_tracker.db import db
from ark_tracker.config import config
from ark_tracker.logger import logger


def job():
    """Fetch data for all configured funds."""
    logger.info("Starting scheduled job: Fetching all ARK fund holdings...")

    for fund_id, fund_config in config.FUNDS.items():
        try:
            logger.info(f"Fetching {fund_id} ({fund_config['name']})...")
            fetcher = Fetcher(fund_id=fund_id)
            df = fetcher.fetch_data()

            if not df.empty:
                db.save_holdings(df)
                logger.info(f"{fund_id}: Saved {len(df)} holdings.")
            else:
                logger.warning(f"{fund_id}: No data fetched.")

        except Exception as e:
            logger.error(f"{fund_id}: Failed - {e}")

    logger.info("Scheduled job completed for all funds.")


def run_scheduler():
    logger.info(
        f"Scheduler started. Fetching every {config.FETCH_INTERVAL_MINUTES} minutes."
    )
    logger.info(f"Tracking funds: {list(config.FUNDS.keys())}")

    # Run once immediately
    job()

    schedule.every(config.FETCH_INTERVAL_MINUTES).minutes.do(job)

    while True:
        schedule.run_pending()
        time.sleep(1)


if __name__ == "__main__":
    run_scheduler()
