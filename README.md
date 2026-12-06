# DataSleuth
An Intelligent Rule-Based Data Quality Expert System

## Project idea

Real-world datasets often have missing values, duplicates, wrong data types, inconsistent formats and outliers.
DataSleuth is a Streamlit web app that inspects a dataset, detects these problems, and uses a rule-based
expert system to explain each problem and recommend how to fix it, like a data quality expert would.

## Objectives

- Load CSV and Excel datasets.
- Profile the data (column types, statistics, distributions).
- Detect common data quality issues.
- Store data quality knowledge as IF-THEN rules in a knowledge base.
- Use an inference engine to apply the rules and produce recommendations.
- Support decisions by ranking issues and explaining the reasoning.
- Clean the data with user-approved fixes and export reports.

## Planned architecture

```
Dataset ──> Data loading ──> Profiling ──> Quality detection
                                                │
                                                ▼
                       Knowledge base ──> Inference engine (expert system)
                                                │
                                                ▼
                         Decision support ──> Cleaning ──> Reports
```

The Streamlit pages are the user interface on top of these modules, and the database stores analysis history.

## Project structure

```
DataSleuth/
├── app.py                      # Streamlit entry point (navigation and sidebar)
├── requirements.txt            # Python dependencies
├── .streamlit/config.toml      # Streamlit theme (light, muted-purple accent)
├── datasleuth/                 # Main Python package (application logic)
│   ├── ui.py                   # Reusable HTML components for the interface
│   ├── data_loading/           # Read and validate CSV/Excel files
│   │   ├── loader.py           # Reads files (encodings, delimiters, worksheets)
│   │   ├── validator.py        # File checks and structural issue detection
│   │   └── exceptions.py       # Clear, user-facing loading errors
│   ├── profiling/              # Summary statistics and column metadata
│   ├── quality_detection/      # Detect missing values, duplicates, outliers, ...
│   ├── expert_system/          # Expert system core
│   │   ├── knowledge_base/     # Data quality rules (IF-THEN)
│   │   └── inference_engine/   # Applies rules to detected issues
│   ├── decision_support/       # Ranks issues and explains recommendations
│   ├── cleaning/               # Applies approved fixes to the data
│   └── database/               # Stores analysis history and results
├── pages/                      # Streamlit pages: overview.py (welcome), upload.py (data loading)
├── tests/                      # Automated tests (pytest)
├── data/samples/               # Sample datasets for demos and tests
├── assets/                     # Static files, including styles.css (custom UI styling)
└── reports/                    # Generated data quality reports
```

## Technology stack

| Tool | Purpose |
| --- | --- |
| Python 3.10+ | Programming language |
| Streamlit | Web user interface |
| pandas | Data loading and manipulation |
| NumPy | Numerical computations |
| Plotly | Interactive charts |
| openpyxl / xlrd | Reading Excel files (.xlsx / .xls) |
| pytest | Automated testing |

## Getting started

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the tests
pytest

# 4. Start the app (opens http://localhost:8501)
streamlit run app.py
```

## Status

- **Phase 1 – Project foundation and interface:** complete.
- **Phase 2 – Data loading and validation:** complete. Upload a CSV, XLSX or XLS file (up to 50 MB) on the **Upload data** page to see file details, structural warnings and a preview of the first 10 rows. Try it with `data/samples/customers_sample.csv`.
- **Phase 3 – Automated data profiling:** complete. The **Data profile** page profiles the uploaded dataset (see below).
- Quality detection, the expert system, cleaning and reports are planned for later phases.

### What the loader checks

| Check | Result |
| --- | --- |
| Unsupported extension, empty file, file over 50 MB | File is rejected with a clear message |
| Unreadable, binary or corrupted content | File is rejected with a clear message |
| Headers but no data rows, empty worksheet | File is rejected with a clear message |
| CSV row with more values than the header | File is rejected (pandas would otherwise drop data) |
| Blank or duplicate column names, extra spaces in names, short CSV rows | File loads; a warning lists the affected columns |

CSV files are read as UTF-8, UTF-16, Windows-1252 or Latin-1, with comma, semicolon, tab or pipe delimiters detected automatically. Column names and values are never renamed or changed.

### What the profiler calculates

Profiling only reads the data. Text is parsed as numbers or dates in temporary copies, so the uploaded dataset is never changed.

| Section | Statistics |
| --- | --- |
| Overview | Rows, columns, memory usage, file size, missing cells, completeness %, duplicate rows, and per column: stored type, detected type, missing count/% and unique count/% |
| Numerical | Mean, median, mode, standard deviation, variance, min, max, range, Q1/Q2/Q3, IQR, skewness, IQR outliers (count and %), invalid values |
| Categorical | Unique values, cardinality %, most frequent value, top 10 values with counts and %, empty strings, whitespace-only values |
| Date/time | Earliest, latest, range in days, missing and invalid dates, most frequent year and month |
| Text | Average, minimum and maximum length, average word count, unique %, empty strings, whitespace-only values |

A column is detected as numerical or date/time when at least 80% of its non-blank values parse as numbers or dates. Other text columns are treated as free text when values are long, wordy and mostly unique; otherwise they are categorical.
