
"""
Transform stacked format to wide format
"""

import pandas as pd

from dataproc.round1.r1original import R1_CHECKBOX_IDS

def transform_stacked_to_wide(df: pd.DataFrame, round: int = 1) -> pd.DataFrame:
    """
    Read a dataframe where each row is a checkbox response for an exercise by a user
    and transform it to a wide format where each row contains all user (up to three) responses for an exercise.

    The input dataframe is expected to have the following columns: exercise, username, and all checkbox ids (in R1_CHECKBOX_IDS).

    """
    input_columns = ["exercise", "username"] + R1_CHECKBOX_IDS
    output_columns = ["exercise", "round"] + [f"{field}_{i+1}" for i in range(3) for field in R1_CHECKBOX_IDS] + ["username_1", "username_2", "username_3", "num_reviewers", "score"]

    data = dict([(col, []) for col in output_columns])
    # user_count = dict()
    for exercise, ex_df in df.groupby('exercise'):
        data['exercise'].append(exercise)
        data['round'].append(round)
        # Initialize counts for each user in this exercise
        if len(ex_df) > 3:
            print(f"Warning: More than 3 entries for exercise {exercise}. Only the first 3 will be considered.")
        user_count = dict()

        # Prepare empty slots for up to 3 users
        for i in range(3):
            for field in R1_CHECKBOX_IDS:
                data[f"{field}_{i+1}"].append(None)
            data[f"username_{i+1}"].append(None)

        # Fill in the data for up to 3 users
        i = 0
        for _, row in ex_df.iterrows():
            if i >= 3:
                break
            username = row["username"]
            for field in R1_CHECKBOX_IDS:
                data[f"{field}_{i+1}"][-1] = row[field]
            data[f"username_{i+1}"][-1] = username
            i += 1
        data["num_reviewers"].append(i)
        # Calculate score as the sum of all checkbox values across all users
        score = 0
        for j in range(i): # Only sum for the actual number of reviewers
            for field in R1_CHECKBOX_IDS:
                value = data[f"{field}_{j+1}"][-1]
                if pd.notna(value):
                    score += int(value)
        data["score"].append(score)

    return pd.DataFrame(data, columns=output_columns)


def build_full_table(filename1, filename2):
    df1 = pd.read_csv(filename1)
    df2 = pd.read_csv(filename2)
    wide_df1 = transform_stacked_to_wide(df1)
    wide_df2 = transform_stacked_to_wide(df2, round=2)
    full_df = pd.concat([wide_df1, wide_df2], ignore_index=True)
    return full_df

def default_full_table():
    table = build_full_table("out/full-anonimized-r1.csv", "out/full-anonimized-r2.csv")
    table.to_csv("out/quant/full-anonimized-r1r2-wide.csv", index=False)

def widen_r1_table():
    df = pd.read_csv("out/full-anonimized-r1.csv")
    wide_df = transform_stacked_to_wide(df)
    wide_df.to_csv("out/quant/full-anonimized-r1-wide.csv", index=False)

if __name__ == "__main__":
    default_full_table()
    #widen_r1_table()