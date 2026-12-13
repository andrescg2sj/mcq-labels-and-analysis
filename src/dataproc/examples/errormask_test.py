
from dataproc.round3.extended import load_r3_redundant_reviews
import pandas as pd

from dataproc.reports.errormask import SRC_PATH, cc_mask_vector

if __name__ == "__main__":

    df = load_r3_redundant_reviews()


    assert len(df) <= 180, f"Dataframe items {len(df)}"

    mask = cc_mask_vector(df)

    

    print("mask items:", len(mask))
    print("mask active:", mask.count(True))


    