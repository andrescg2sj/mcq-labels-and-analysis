


import json
import os
import sys

from dataproc.reports.config import AUTOEVAL_PATH
from dataproc.round3.extended import load_r3_merged_reviews_red
from dataproc.utils import save_list
from report.tables import Table

DEFAULT_IN = os.path.join(AUTOEVAL_PATH, "data/model_labels/gpt-o4m-round3-tst1/prediction_scores.json")
DEFAULT_OUT = "out/prediction_scores.html"

def prediction_scores_to_table(filename_in, filename_out):
    with open(filename_in, "rt") as file_in:
        data = json.load(file_in)


    headers = ["item", "accuracy", "0", "1","2","3","4"]
    table = Table(names=headers)

    for criteria in data:
        row = [criteria, f"{data[criteria]["accuracy"]:.3f}"] + [f"{x:.3f}" for x in data[criteria]["f1"]]
        row = row + ["-"] *(len(headers) - len(row))
        table.add_row(row)
    
    html = table.to_html()
    with open(filename_out, "wt") as file_out:
        file_out.write(html)


def group_exercises_by_difficulty():
    df = load_r3_merged_reviews_red(mode = "discard")
    df["int-diff"] = df["difficulty"].apply(int)
    grp_df = df.groupby("int-diff")
    print(grp_df["int-diff"].value_counts())
    print("Total:", grp_df["int-diff"].value_counts().sum())
    for i in range(5):
        dif_df = df[df["int-diff"] == i]
        exercises = dif_df["exercise"].values
        filename = f"out/exercises-d{i}.txt"
        save_list(exercises, filename)
    
    pass


if __name__ == "__main__":
    #fn_in = sys.argv[1]
    #fn_out = sys.argv[2]
    #prediction_scores_to_table(fn_in, fn_out)
    group_exercises_by_difficulty()


        