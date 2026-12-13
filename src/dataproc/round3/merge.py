

import numpy as np
import pandas as pd

from dataproc.round3.basic import DATA_FILE_R3, _old_merge
from dataproc.round3.config import R3_EXTENDED_FIELDS, R3_FIELD_IDS
from dataproc.round3.config import AGGREGATED_INT_PATH, DEFAULT_RESOLVE, SOLVED_PATH_R3 

def exercise_ref_tail(rel_path : str):
    i = rel_path.rindex("/")
    if i == -1:
        return rel_path
    return rel_path[i+1:]




def get_values(df, exercises, field):
    """
    Docstring for get_values
    
    Arguments:
    - df: Description
    - exercises: Description
    - field: Description
    """
    values = []
    for exercise in exercises:
        ex_df = df[df["exercise"] == exercise]
        quality = ex_df[field].values
        values.append((exercise, quality))
    return values




def add_min_max(df, grp_df):
    difficulties = get_values(df, grp_df.index.values, "difficulty")
    qualities = get_values(df, grp_df.index.values, "quality")
    min_d = [min(d) for e, d in difficulties]
    max_d = [max(d) for e, d in difficulties]
    min_q = [min(q) for e, q in qualities]
    max_q = [max(q) for e, q in qualities]
    if len(min_d) != len(grp_df) or len(max_d) != len(grp_df) or \
        len(min_q) != len(grp_df) or len(max_q) != len(grp_df):
        raise ValueError("Wrong size of values")
    grp_df["min_d"] = min_d
    grp_df["max_d"] = max_d
    grp_df["min_q"] = min_q
    grp_df["max_q"] = max_q
    


def count_defects(grp_df: pd.DataFrame):
    """
    Docstring for count_defects
    
    Arguments:
        grp_df (pd.DataFrame): grouped review data.

    Returns:
        list containing the defects, in the index order of grp_df.
    """
    
    def_count = []
    for exercise in grp_df.index.values:
        row = grp_df.loc[exercise,:] #.values.tolist()
        values = [int(row[item]) for item in R3_EXTENDED_FIELDS]
        defects = len(values) - values.count(0)
        def_count.append(defects)
    return def_count


def add_defect_count(grp_df : pd.DataFrame):
    """
    """
    def_count = count_defects(grp_df)
    grp_df["defects"] = def_count


def split_aggrement_disaggr(decision_df: pd.DataFrame, demand_duplicate = False):
    """
    Reshape consensus tables, and create a new dataframe 
    with a different row for each field.

    Obs: compare with count_disparities()

    Arguments:
        decision_df (pd.DataFrame): typically, dataframe loaded from AGGREGATED_INT_PATH.


    Returns:
        aggr_df (pd:DataFrame): aggreement table. Columns: "exercise", "field_id", "result"
        dissag_df (pd:DataFrame): disagreement table
        
    """

    cons_rows = []
    dis_rows = []

    unique = []
    #Check
    for exercise in decision_df["exercise"].unique():
        df = decision_df[decision_df["exercise"] == exercise]
        users = df["username"].unique()
        #users.dropna()

        #print(exercise, len(users))
        for item in R3_FIELD_IDS:
            values = df[item].unique()
            values = values[~np.isnan(values)]

            if len(values) == 1:
                if not demand_duplicate or len(users) > 1:
                    cons_rows.append([exercise, item, values[0]])
                #print(f"conflict: item:{item} values:", values)
            elif len(values) > 1:
                resp_values = df[item].values
                user_values = df["username"].values
                dis_rows.append([exercise, item, resp_values[0],resp_values[1],user_values[0], user_values[1]])


    print("unique:", len(unique))
    aggr_df = pd.DataFrame(columns=["exercise", "field_id", "result"], data=cons_rows)
    disag_df = pd.DataFrame(columns=["exercise", "field_id", "value1", "value2", "user1", "user2"], 
                          data=dis_rows)
    return aggr_df, disag_df

def update_solve_data(solve_df1 : pd.DataFrame, solve_df2 : pd.DataFrame):
    updated, e, m = update_solve_data_full(solve_df1,solve_df2)
    return updated


def update_solve_data_full(solve_df1 : pd.DataFrame, solve_df2 : pd.DataFrame):
    """_summary_

    Args:
        solve_df1 (pd.DataFrame): proposed conflict resolution (see DEFAULT_RESOLVE)
        solve_df2 (pd.DataFrame): agreed from interviews: "exercise", "field_id", "result"

    Returns:
        _type_: _description_
    """
    updated = solve_df1.copy()
    fields_match = 0
    value_match = 0
    value_diff = 0
    exercises1 = set(solve_df1["exercise"].unique().tolist())
    exercises2 = set(solve_df2["exercise"].unique().tolist())
    #Agreed resolutions not present in original conflicts.
    extra_exercises = exercises2.difference(exercises1)
    #Exercises with conflicts (and proposed resolutions), 
    # that are not present in the aggrements.
    missing_exercises = exercises1.difference(exercises2)
    print("Extra exercises:", len(extra_exercises))
    print("Missing exercises:", len(missing_exercises))
    extra_items = []
    missing_items = []

    for exercise in solve_df2["exercise"].unique():
        exercise_df1 = solve_df1[solve_df1["exercise"] == exercise]
        fields1 = set(exercise_df1["field_id"].unique().tolist())
        ex_df2 = solve_df2[solve_df2["exercise"] == exercise]

        if len(ex_df2) > 0:
            expected_fields = fields1.difference(['difficulty', 'quality'])
            fields2 = set(ex_df2["field_id"].unique().tolist())
            
            missing_fields = expected_fields.difference(fields2)
            extra_fields = fields2.difference(expected_fields)
            if len(extra_fields) > 0:
                print(f"extra: {exercise_ref_tail(exercise)} : {extra_fields}")
                #extra_items += len(extra_fields)
                extra_items += [(exercise,field) for field in extra_fields]
            if len(missing_fields) > 0:
                print(f"missing: {exercise_ref_tail(exercise)} : {missing_fields}")
                #missing_items += len(missing_fields)
                missing_items += [(exercise,field) for field in missing_fields]
            if len(extra_fields) + len(missing_fields) == 0:
                fields_match += 1
            common_fields = expected_fields.intersection(fields2)
            #compare values
            for field in common_fields:
                row_df1 = exercise_df1[exercise_df1["field_id"] == field]
                if len(row_df1) != 1:
                    print(f"Warning! {exercise_ref_tail(exercise)}:{field} - {len(row_df1)} items")

                row_df2 = ex_df2[ex_df2["field_id"] == field]
                if len(row_df2) != 1:
                    print(f"Warning! {exercise_ref_tail(exercise)}:{field} - {len(row_df2)} items")
                val1  = row_df1["result"].values[0]
                val2  = row_df2["result"].values[0]
                if val1 == val2:
                    value_match += 1
                else:
                    value_diff += 1
                    #TODO: update
                    updated.at[row_df1.index[0], "result"] = val2
                    print(f"  {exercise_ref_tail(exercise)}:{field} values: {val1} != {val2}")


    # pair 
    print("extra items:", len(extra_items))
    print("missing items:", len(missing_items))
    print("fields match:", fields_match)
    print("values match:", value_match)
    print("values diff:", value_diff)
    return updated, extra_items, missing_items


def combine_solve_data(solve_df : pd.DataFrame, default_df : pd.DataFrame, fields=R3_EXTENDED_FIELDS):
    """Combine solutions data (from interviews) with default data (for some specific users)
    Results are updated ONLY if the initial dataset (interviews) has an empty space.
    
    As opposite from ...

    Args:
        solve_df (pd.DataFrame): solve conflicts data, from interviews (format: see AGGREGATE_INT_PATH)
        default_df (pd.DataFrame): Some default resolutions (format: see DEFAULT_RESOLVE)

    Returns:
        pd.DataFrame: copy of the initial DataFrame

    """
    result_df = solve_df.copy()

    # solve_df: 'exercise' field_1 ... field_n 'users'

    # for each exercise in default_df, ...
    # 'exercise' 'field' 'result'
    updated = []

    for i in default_df.index:
        field = default_df.at[i,"field_id"]
        if field in fields:
            exercise = default_df.at[i, "exercise"]
            value = default_df.at[i, "result"]
            ex_df = result_df.loc[solve_df["exercise"] == exercise, field]
            assert len(ex_df) == 1
            assert isinstance(ex_df, pd.Series), "Unexpected type:"+ type(ex_df)
            if np.isnan(ex_df.values[0]):
                result_df.at[ex_df.index[0],field] = value
                updated.append((exercise,field,value))
    print("combine - updated:", len(updated))
    return result_df 



def show_disensus(dis_df):
    print("==disensus==")
    for i in dis_df.index:
        print(exercise_ref_tail(dis_df.at[i,"exercise"]), dis_df.at[i,"field_id"],
              dis_df.at[i,"value1"],dis_df.at[i,"value2"],
              dis_df.at[i,"user1"],dis_df.at[i,"user2"])


def update_solve():
    """
    Update default decision table (written by me) with information from decision interviews.

    Decision table:
    """
    #TODO: the questions are:
    # - where is solve_df2 different from df1? (for the same fields)
    # - Does solve_df2 have exercises (or fields for a given exercise) that are 
    #   not present in solve_df1?
    solve_df1 = pd.read_csv(DEFAULT_RESOLVE)
    full = pd.read_csv(AGGREGATED_INT_PATH)

    aggr_df2, dis_df = split_aggrement_disaggr(full)
    print("Disaggreement:", len(dis_df))
    print("  exercises:", len(dis_df["exercise"].unique()))
    show_disensus(dis_df)
    return update_solve_data(solve_df1, aggr_df2)


def save_updated(output_filename = SOLVED_PATH_R3):
    """
    Merge original reviews with updated solve information.
    Updated solve information (ther result of `update_solve()`) is the 
    result of integrating the interview data with the proposed solutions. 

    Arguments:
    - output_filename: Description
    """

    #load reviews data
    df = pd.read_csv(DATA_FILE_R3)

    #load data updated with decisions
    solve_df = update_solve()

    grp_df =  _old_merge(df, solve_df)
    add_min_max(df, grp_df)


    add_defect_count(grp_df)

    grp_df.to_csv(output_filename)