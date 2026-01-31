from ark_tracker.scheduler import job
from ark_tracker.logger import logger

if __name__ == "__main__":
    logger.info("Running single job verification...")
    job()
    logger.info("Verification job finished.")
