"""Overview page: introduces DataSleuth and its planned capabilities."""

from datasleuth import __version__
from datasleuth import ui

EXAMPLE_RULE = {
    "if": "a column has more than 40% missing values",
    "and": "the column is not a key identifier",
    "then": "recommend dropping the column and explain the impact",
}

FEATURES = [
    ("upload", "Smart data loading", "Import CSV and Excel files with automatic encoding and delimiter detection."),
    ("profile", "Data profiling", "Understand every column at a glance: types, distributions and summary statistics."),
    ("detect", "Quality detection", "Spot missing values, duplicates, invalid types, inconsistent formats and outliers."),
    ("knowledge", "Expert knowledge base", "Data quality best practices captured as clear, maintainable IF-THEN rules."),
    ("inference", "Inference engine", "Applies the rules to your dataset and explains why each issue matters."),
    ("clean", "Guided cleaning & reports", "Review recommended fixes, apply the ones you approve and export a report."),
]

WORKFLOW = [
    ("upload", "Upload", "Load a CSV or Excel dataset."),
    ("profile", "Profile", "Explore structure and statistics."),
    ("detect", "Detect", "Find data quality issues."),
    ("decision", "Recommend", "Get rule-based, explained fixes."),
    ("clean", "Clean & export", "Apply fixes and export a report."),
]

ui.hero(EXAMPLE_RULE)
ui.feature_grid(FEATURES)
ui.workflow(WORKFLOW)
ui.upload_cta()
ui.footer(__version__)
