import schedule
import time
from ark_tracker.fetcher import fetcher
from ark_tracker.db import db
from ark_tracker.config import config
from ark_tracker.logger import logger


def job():
    logger.info("Starting scheduled job: Fetching ARK holdings...")
    try:
        df = fetcher.fetch_data()
        if not df.empty:
            db.save_holdings(df)
            logger.info("Job completed successfully.")
        else:
            logger.warning("Job finished but no data was fetched.")
    except Exception as e:
        logger.error(f"Job failed: {e}")


def run_scheduler():
    logger.info(
        f"Scheduler started. Fetching every {config.FETCH_INTERVAL_MINUTES} minutes."
    )

    # Run once immediately
    job()

    schedule.every(config.FETCH_INTERVAL_MINUTES).minutes.do(job)

    while True:
        schedule.run_pending()
        time.sleep(1)


if __name__ == "__main__":
    run_scheduler()
