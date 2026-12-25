"""Clean the bank marketing data and find what goes with a deposit: python analysis.py"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
AGE_GROUPS = {"bins": [0, 29, 39, 49, 59, 120], "labels": ["Under 30", "30 to 39", "40 to 49", "50 to 59", "60 and over"]}
CALL_LENGTHS = {
    "bins": [-1, 60, 180, 300, 600, 10_000],
    "labels": ["Up to 1 min", "1 to 3 min", "3 to 5 min", "5 to 10 min", "Over 10 min"],
}
GROUPINGS = {
    "job": "Job",
    "age_group": "Age",
    "month": "Month of the call",
    "contacted_before": "Contacted in an earlier campaign",
    "housing": "Has a housing loan",
    "loan": "Has a personal loan",
    "education": "Education",
    "marital": "Marital status",
    "call_length": "Length of the last call",
}


def load_clients():
    """Read the data. The file writes missing values as "unknown"."""
    return pd.read_csv(ROOT / "data" / "bank.csv", na_values="unknown", keep_default_na=False)


def missing_values(clients):
    count = clients.isna().sum()
    table = pd.DataFrame({"missing": count, "share": count / len(clients)})
    return table[table["missing"] > 0].sort_values("missing", ascending=False)


def drop_columns(clients, limit=0.4):
    """Remove columns where more than `limit` of the values are missing."""
    return clients.loc[:, clients.isna().mean() <= limit]


def drop_rows(clients):
    return clients.dropna()


def fill_values(clients):
    """Fill numbers with the median and text with the most common value."""
    filled = clients.copy()
    for column in filled.columns[filled.isna().any()]:
        numeric = pd.api.types.is_numeric_dtype(filled[column])
        filled[column] = filled[column].fillna(filled[column].median() if numeric else filled[column].mode()[0])
    return filled


def compare_methods(clients):
    """What each way of handling missing values keeps, and whether it shifts the result."""
    methods = {
        "Original": clients,
        "Drop columns over 40% missing": drop_columns(clients),
        "Drop rows with missing values": drop_rows(clients),
        "Fill with median or most common": fill_values(clients),
    }
    return pd.DataFrame({
        name: {
            "clients": len(data),
            "columns": data.shape[1],
            "still_missing": int(data.isna().sum().sum()),
            "deposit_rate": (data["deposit"] == "yes").mean(),
        } for name, data in methods.items()
    }).T.astype({"clients": int, "columns": int, "still_missing": int})


def add_groups(clients):
    """Add the columns used to compare clients. Months are put in calendar order."""
    return clients.assign(
        age_group=pd.cut(clients["age"], **AGE_GROUPS),
        call_length=pd.cut(clients["duration"], **CALL_LENGTHS),
        contacted_before=(clients["pdays"] != -1).map({True: "yes", False: "no"}),
        month=pd.Categorical(clients["month"], MONTHS, ordered=True),
    )


def deposit_rate(clients, column):
    """Share of clients in each group who opened a deposit. Clients with a missing value are left out."""
    groups = clients.assign(opened=clients["deposit"] == "yes").groupby(column, observed=True)["opened"]
    return groups.agg(rate="mean", clients="size")


if __name__ == "__main__":
    data = load_clients()
    print(f"Clients: {len(data):,}, opened a deposit: {(data['deposit'] == 'yes').mean():.1%}\n")
    print(missing_values(data).to_string(formatters={"share": "{:.1%}".format}), "\n")
    print(compare_methods(data).to_string(formatters={"deposit_rate": "{:.1%}".format}), "\n")
    grouped = add_groups(data)
    for name, label in GROUPINGS.items():
        print(f"{label}\n{deposit_rate(grouped, name).to_string(formatters={'rate': '{:.1%}'.format})}\n")
