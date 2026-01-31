# ARK Funds Tracker

Track and analyze the holdings of ARK Invest ETFs with automated data fetching, historical storage, and interactive visualizations.

## Supported Funds

| Fund | Name |
|------|------|
| ARKF | ARK Blockchain & Fintech Innovation ETF |
| ARKG | ARK Genomic Revolution ETF |
| ARKK | ARK Innovation ETF |
| ARKQ | ARK Autonomous Technology & Robotics ETF |
| ARKX | ARK Space Exploration & Innovation ETF |

## Features

- **Multi-Fund Support**: Track multiple ARK ETFs from a single dashboard.
- **Automated Data Fetching**: Downloads holdings every 30 minutes from ARK Invest.
- **Data Persistence**: Stores snapshots in SQLite with historical tracking.
- **Change Analysis**: Compares snapshots to identify position changes (shares bought/sold).
- **Stock Tracker**: Track individual stocks over time with line charts.
- **Interactive UI**: Streamlit dashboard with fund selector, Top 10 holdings, pie charts, and change tracking.
- **Human-Readable Numbers**: Large numbers displayed as `1.2M`, `$500K`, etc.

---

## Quick Start

### Prerequisites
- Python 3.11+
- [uv](https://docs.astral.sh/uv/) package manager

### Installation

```bash
# Clone the repository
git clone <repository_url>
cd ark-funds-tracker

# Install dependencies
uv sync

# Configure environment (optional)
cp .env.example .env
```

### Running the Application

**1. Start the Data Scheduler** (fetches data every 30 minutes):
```bash
uv run python -m ark_tracker.scheduler
```

**2. Launch the Dashboard**:
```bash
uv run streamlit run src/ark_tracker/app.py
```

Open http://localhost:8501 in your browser.

---

## Production Deployment

### Option 1: Systemd Service (Linux)

Create a service file for the scheduler:

```bash
sudo nano /etc/systemd/system/ark-tracker-scheduler.service
```

```ini
[Unit]
Description=ARK Funds Tracker Scheduler
After=network.target

[Service]
Type=simple
User=<your_user>
WorkingDirectory=/path/to/ark-funds-tracker
ExecStart=/path/to/ark-funds-tracker/.venv/bin/python -m ark_tracker.scheduler
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable ark-tracker-scheduler
sudo systemctl start ark-tracker-scheduler
```

Create a service for the Streamlit UI:

```bash
sudo nano /etc/systemd/system/ark-tracker-ui.service
```

```ini
[Unit]
Description=ARK Funds Tracker UI
After=network.target

[Service]
Type=simple
User=<your_user>
WorkingDirectory=/path/to/ark-funds-tracker
ExecStart=/path/to/ark-funds-tracker/.venv/bin/streamlit run src/ark_tracker/app.py --server.port 8501 --server.headless true
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable ark-tracker-ui
sudo systemctl start ark-tracker-ui
```

### Option 2: Docker

Create a `Dockerfile`:

```dockerfile
# Stage 1: Builder
FROM python:3.12-slim AS builder

WORKDIR /app

# Install uv
RUN pip install --no-cache-dir uv

# Copy project files
COPY pyproject.toml uv.lock ./
COPY src/ ./src/

# Install dependencies
RUN uv sync --frozen

# Stage 2: Runtime
FROM python:3.12-slim

WORKDIR /app

# Create non-root user
RUN useradd --create-home --shell /bin/bash appuser

# Copy from builder
COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app/src /app/src

# Set environment
ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

USER appuser

# Default command: run scheduler
CMD ["python", "-m", "ark_tracker.scheduler"]
```

Create a `docker-compose.yml`:

```yaml
version: '3.8'

services:
  scheduler:
    build: .
    container_name: ark-tracker-scheduler
    volumes:
      - ./data:/app/data
    restart: unless-stopped

  ui:
    build: .
    container_name: ark-tracker-ui
    command: streamlit run src/ark_tracker/app.py --server.port 8501 --server.headless true
    ports:
      - "8501:8501"
    volumes:
      - ./data:/app/data
    restart: unless-stopped
    depends_on:
      - scheduler
```

Run with:
```bash
docker-compose up -d
```

### Option 3: Background Process (Simple)

Use `nohup` or `screen` for simple background execution:

```bash
# Scheduler
nohup uv run python -m ark_tracker.scheduler > scheduler.log 2>&1 &

# UI
nohup uv run streamlit run src/ark_tracker/app.py --server.headless true > ui.log 2>&1 &
```

---

## Configuration

Environment variables (`.env` file):

| Variable | Description | Default |
|----------|-------------|---------|
| `ARKF_CSV_URL` | URL to the ARK holdings CSV | ARK official URL |
| `FETCH_INTERVAL_MINUTES` | Fetch interval in minutes | 30 |
| `DB_NAME` | SQLite database filename | `ark_funds.db` |

---

## Development

### Run Tests
```bash
uv run pytest tests/
```

### Project Structure
```
ark-funds-tracker/
├── src/ark_tracker/
│   ├── app.py          # Streamlit UI
│   ├── analyzer.py     # Snapshot comparison
│   ├── config.py       # Configuration
│   ├── db.py           # Database operations
│   ├── fetcher.py      # CSV downloader
│   ├── logger.py       # Logging setup
│   └── scheduler.py    # Periodic job runner
├── tests/              # Unit tests
├── pyproject.toml      # Project dependencies
└── README.md
```

---

## License

MIT License
