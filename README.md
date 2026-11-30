# market-data-pipeline
Market Data Pipeline Project.

# market-data-pipeline

A learning project for building market data and trading tools in Python. It starts with pandas basics on sample trade data and will grow into a pipeline that fetches, cleans, stores and analyses market data.

## Setup

1. Clone the repo:
   ```bash
   git clone https://github.com/YKBANDZ/market-data-pipeline.git
   cd market-data-pipeline
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Mac/Linux
   .venv\Scripts\activate         # Windows
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Open the notebooks in VS Code (select the `.venv` kernel) or run:
   ```bash
   jupyter notebook
   ```

## Project structure

```
market-data-pipeline/
├── notebooks/         # Jupyter notebooks for exercises and exploration
├── data/              # Local data files (raw and processed)
├── requirements.txt   # Python dependencies
└── README.md
```

## Progress

- [x] 01 – pandas basics: trades DataFrame, notional, filtering, groupby

Git Instructions
cd into the project folder.
Switch the venv on.
Run git pull, which only matters if you've worked from another machine.
Code.
Run git add → git commit -m "<what you did>" → git push.