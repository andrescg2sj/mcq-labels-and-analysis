

import numpy as np
import pandas as pd

from dataproc.round3.config import AGGREGATED_INT_PATH, DEFAULT_RESOLVE, R3_FIELD_IDS
from dataproc.round3.merge import split_aggrement_disaggr, exercise_ref_tail, update_solve_data, update_solve_data_full
from dataproc.utils import separator


def extract_lines():
    pass

def arrange_updates(interviews_df: pd.DataFrame):
    """
    Reshape consensus tables, and create a new dataframe 
    with a different row for each field.

    Obs: compare with count_disparities()

    Arguments:
        decision_df (pd.DataFrame): 
    """

    cons_rows = []
    dis_rows = []
    empty_lines = 0
    single_ne_lines = 0
    lost_cases = 0
    #Check
    for exercise in interviews_df["exercise"].unique():
        df = interviews_df[interviews_df["exercise"] == exercise]
        users = df["username"].unique()

        if len(users) != len(df):
            print(f"Warning! Strange user info: exc={exercise}")
            print(df["username"])
        #users.dropna()

        #print(exercise, len(users))
        if len(df) == 1 or len(df) == 2:
            for item in R3_FIELD_IDS:
                values = df[item].unique()
                effective_values = values[~np.isnan(values)]

                if len(effective_values) == 1:
                    double_present = (len(values) == len(effective_values))
                    cons_rows.append([exercise, item, effective_values[0], double_present])
                    #print(f"conflict: item:{item} values:", values)
                elif len(effective_values) == 2:
                    resp_values = df[item].values
                    user_values = df["username"].values
                    dis_rows.append([exercise, item, resp_values[0],resp_values[1],
                                     user_values[0], user_values[1]])
                elif len(effective_values) > 2:
                    print("Warning! ef_vals:", effective_values)
                    lost_cases += 1
            
        elif len(df) > 1:
            print(f"Warning! Exercise {exercise_ref_tail(exercise)} has unexpected number of rows:", len(df))


    print("single NE lines:", single_ne_lines)
    print("lost cases:", lost_cases)
    cons_df = pd.DataFrame(columns=["exercise", "field_id", "result", "double"], data=cons_rows)
    dis_df = pd.DataFrame(columns=["exercise", "field_id", "value1", "value2", "user1", "user2"], 
                          data=dis_rows)
    return cons_df, dis_df



def check_missing(missing : list[tuple], def_solve_df : pd.DataFrame, aint_df:pd.DataFrame):
    """_summary_

    Args:
        missing (list[tuple]): exercise, field pairs
        aint_df (pd.DataFrame): _description_
    """
    print("Check missing:")
    for exercise, field in missing:
        df = aint_df[aint_df["exercise"] == exercise]
        print(f"{exercise_ref_tail(exercise),field}:")
        print("  interviews:", df[field].values.tolist(),
              df["username"].values.tolist() )
        
        s_df = def_solve_df[def_solve_df["exercise"] == exercise]
        s_df = s_df[s_df["field_id"] == field]
        assert len(s_df) == 1
        row = s_df.iloc[0]
        
        print("  original:", row["value1"], row["value2"], row["result"])


def update_solve_v2():
    """
    Update default decision table (written by me) with information from decision interviews.

    Decision table:
    """
    #TODO: the questions are:
    # - where is solve_df2 different from df1? (for the same fields)
    # - Does solve_df2 have exercises (or fields for a given exercise) that are 
    #   not present in solve_df1?
    solve_df1 = pd.read_csv(DEFAULT_RESOLVE)
    agg_int_df = pd.read_csv(AGGREGATED_INT_PATH)

    solve_df2, dis_df = arrange_updates(agg_int_df)
    print(separator())
    print("solved:",len(solve_df2))
    print("double:", list(solve_df2["double"]).count(True))
    print("disensus:", len(dis_df))
    print("  exercises:", len(dis_df["exercise"].unique()))
    print(separator())
    update, extra, missing = update_solve_data_full(solve_df1, solve_df2)
    print(separator())
    check_missing(missing, solve_df1, agg_int_df)



