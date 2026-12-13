import pandas as pd

import os

from dataproc.reports.config import AUTOEVAL_D2_SOURCE_DATA


def write_mixed_eval_file():
    files = {
        "auto 6": {"data": "auto 15", #ENIF
                        "path": AUTOEVAL_D2_SOURCE_DATA["Q1"]["path"]},
        "auto 7": {"data": "prediction",  # subcriteria
                        "path": AUTOEVAL_D2_SOURCE_DATA["Q2"]["path"]},
        "auto 8": {"data": "auto 12", #Unique Options
                        "path": AUTOEVAL_D2_SOURCE_DATA["Q3"]["path"]},
        "auto 9": {"data": "auto 14", #GDDT
                        "path": AUTOEVAL_D2_SOURCE_DATA["Q4"]["path"]},
        "auto 10": {"data": "auto 16", #CDCR
                        "path": AUTOEVAL_D2_SOURCE_DATA["Q5"]["path"]} 
             }
    
    template = os.path.expanduser("data/templates/evaluation.csv")

    df = pd.read_csv(template)

    for key in files:
        item = files[key]
        if item["path"] is not None:
            part_df = pd.read_csv(item["path"])
            assert item["data"] in part_df.columns, f"{item["data"]} not found"
            #comprobar que la columna de ejercicios están en el mismo orden
            assert list(df["questionID"].values) == list(part_df["questionID"].values), f"Exercises in different order for {key}"
            df[key] = part_df[item["data"]]
    
    output_path = "out/mixed-evaluation.csv"
    df.to_csv(output_path)
    

if __name__ == "__main__":

    pass