import pandas as pd

from dataproc.round3.basic import DATA_FILE_R3
from dataproc.reports.common import _OLD_calculate_global_correction


def compare_pipelines(df: pd.DataFrame):
    """_summary_

    Args:
        df (pd.DataFrame): merged pipeline
    """
    stacked_df = pd.read_csv(DATA_FILE_R3)
    print("Raw dataset: ", len(stacked_df))

    exercises =list(stacked_df["exercise"].unique() )
    print("Num exercises:", len(exercises))


    ch_ex = exercises[:170]
    fe_ex = exercises[170:]
    print(fe_ex)

    _OLD_calculate_global_correction(df, code_mask=True)

    #ch_df = df[df["exercise"].isin(ch_ex)]
    #fe_df = df[df["exercise"].isin(fe_ex)]
    dataset_ex = set(df["exercise"].values)
    ds_ch = dataset_ex.intersection(ch_ex)
    ds_fe = dataset_ex.intersection(fe_ex)
    print("Dataset - chain03:", len(ds_ch))
    print("Dataset - from-examples:", len(ds_fe))
        

    correct_df = df[df["correct"]]
    print("All correct:", len(correct_df))
    cr_exercises = set(correct_df["exercise"].values)
    ch_cr_ex = cr_exercises.intersection(ch_ex)
    fe_cr_ex = cr_exercises.intersection(fe_ex)
    print("chain03 correct exercises:", len(ch_cr_ex))
    print("form_examples correct exercises:", len(fe_cr_ex))






    pass