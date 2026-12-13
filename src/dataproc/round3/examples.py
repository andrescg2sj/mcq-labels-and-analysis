import pandas as pd
from dataproc.round3.config import R3_FIELD_IDS
from dataproc.round3.extended import build_aggregated_decision_dataframe


import numpy as np


def test_clean_data():
    full = build_aggregated_decision_dataframe()

    #Check
    for exercise in full["exercise"].unique():
        df = full[full["exercise"] == exercise]
        users = df["username"].unique()
        users = users[~np.isnan(users)] # drop NaN

        #print(exercise, len(users))

        print(users)


def register_format_test():
    full = build_aggregated_decision_dataframe()

    #Check
    for exercise in full["exercise"].unique():
        df = full[full["exercise"] == exercise]
        users = df["username"].unique()
        #users.dropna()

        #print(exercise, len(users))
        user_values = list(users)
        if len(user_values) > 1:
            for item in R3_FIELD_IDS:
                values = df[item].unique()
                values = values[~np.isnan(values)]

                if len(values) > 1:
                    print(f"conflict: item:{item} values:", values)


def test_df():
    rows = [["a","w", 1],
            ["b","y", 2],
            ["c","z", 3]]
    df = pd.DataFrame(columns=["near","far", "number"], data = rows)
    print(df)


def test_in():
    df = pd.DataFrame({"a": 1, "b": 2}, index=[0])

    print("a" in df)