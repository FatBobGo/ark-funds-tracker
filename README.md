# ARK Funds Tracker (ARKF)

This application tracks the holdings of the ARK Blockchain & Fintech Innovation ETF (ARKF) by periodically downloading the official CSV formatted holdings data, storing it in a local SQLite database, and providing a Streamlit UI to visualize current holdings and track changes over time.

## Features

- **Automated Data Fetching:** Schedules a job every 30 minutes to download the latest holdings.
- **Data Persistence:** Stores snapshots in a SQLite database with historical tracking.
- **Change Analysis:** Compares the latest snapshot with previous ones to identify position changes (shares bought/sold).
- **Interactive UI:** Streamlit dashboard showing Top 10 holdings, changes, and charts.

## Installation

1.  **Clone the repository:**
    ```bash
    git clone <repository_url>
    cd ark-funds-tracker
    ```

2.  **Install dependencies using `uv`:**
    ```bash
    uv sync
    ```

3.  **Configure Environment:**
    Copy `.env.example` to `.env`:
    ```bash
    cp .env.example .env
    ```

## Usage

### 1. Start the Scheduler
Run the scheduler in the background to start fetching data. It runs immediately upon start and then every 30 minutes.

```bash
uv run python -m src.ark_tracker.scheduler
```

### 2. Launch the UI
Start the Streamlit dashboard to view the data.

```bash
uv run streamlit run src/ark_tracker/app.py
```

## Development

- **Run Tests:**
  ```bash
  uv run pytest tests/
  ```

- **Project Structure:**
  - `src/ark_tracker/`: Core application code.
  - `fetcher.py`: Downloads and cleans CSV data.
  - `db.py`: Handles SQLite database operations.
  - `scheduler.py`: Runs the periodic fetch job.
  - `app.py`: Streamlit user interface.
