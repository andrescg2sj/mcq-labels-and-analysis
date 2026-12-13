


import argparse

from dataproc.groupstats import group_table
from dataproc.matrices import get_users_for_exercise_in_df
from dataproc.round3.basic import DATA_FILE_R3, get_different_fields, merge_grouped, solve_coflicts
import pandas as pd

from dataproc.round3.config import AGGREGATED_INT_PATH, DEFAULT_RESOLVE, R3_CORE_FIELDS, R3_EXTENDED_FIELDS, R3_FIELD_IDS, R3_LIKERT_FIELDS
from dataproc.round3.extended import DIS_MERGED_DATA_FILE_R3, fix_interviews, load_r3_merged_reviews_red
from dataproc.round3.merge import split_aggrement_disaggr
from dataproc.round3.utils import diff_fields_as_dict
from dataproc.statmetrics import count_disparities, show_disparities
from dataproc.utils import separator, show_list


def show_interviews():
    int0_df = pd.read_csv(AGGREGATED_INT_PATH)
    print(int0_df[int0_df.index < 10])



def select_redundant(df: pd.DataFrame):
    """Select exercise reviews with more than one reviewer

    Args:
        df (pd.DataFrame): Stacked review dataframe.

    Returns:
        pd.DataFrame: _description_
    """
    # Finnd and remove exercises with one review.
    group_df = df.groupby("exercise")["exercise"].value_counts()
    #print("Columns:", group_df.columns)
    #print(group_df)
    #users_df = group_df.groupby(group_df).value_counts()
    #redundant = group_df.loc[group_df == 2].index.tolist()
    single = group_df.loc[group_df == 1].index.tolist()
    redundant = group_df.loc[group_df > 1].index.tolist()
    print("redundant:", len(redundant))
    print("single review:", len(single))

    redt_df = df[df["exercise"].isin(redundant)]
    assert len(redt_df) == len(redundant * 2), "Unexpected dataframe size for reduntant exercises"
    return redt_df

def get_value(resolve_df : pd.DataFrame, exercise, field):  
    exc_df = resolve_df[(resolve_df["exercise"] == exercise) & (resolve_df["field_id"] == field)]
    #fld_df = exc_df[exc_df[]]
    if len(exc_df) == 0:
        return None
    if len(exc_df) == 1:
        #return exc_df["result"].values[0]
        return exc_df.at[exc_df.index[0], "result"]
    raise RuntimeError(f"Two many entries: {len(exc_df)}")


def alternative_solve(grp_df, grp_int_df, resolve_df):
    """Experimental, alternative difference-solving algorithm
    """
    #count = 0
    unsolved = 0
    solved = 0
    for exercise in grp_df.index.values:
        for field in R3_EXTENDED_FIELDS:
            if grp_df.at[exercise, field] == "D":
                if grp_int_df.at[exercise,field] == "D":
                    unsolved += 1
                    #value = get_value(rsv_df, exercise, field)
                    #if value is None:
                    #    unsolved += 1
                    #else:
                    #    #Comprobar si result coincide con alguna de las entrevistas.
                    #    grp_df.at[exercise, field] = value 
                    #    solved += 1


                else:
                    grp_df.at[exercise, field] = grp_int_df.at[exercise,field]
                    solved += 1
                    
    print("Unsolved:", unsolved)
    print("Solved:", solved)

class DisparityStats:

    def __init__(self, grp_df: pd.DataFrame, fields : list):
        self.grp_df = grp_df
        self.fields = fields

        
        self.diff_fields = count_disparities(grp_df, fields=fields)
        self.diff_exercises = set([exercise for exercise, _ in self.diff_fields])

    # See: `show_disparities()`
    def show(self, show_stats, show_list):
        if show_stats:
            for cbx in self.fields:
                items = list(self.grp_df[cbx].values)
                differences = items.count("D")
                percent = differences / len(self.grp_df)*100
                if show_stats:
                    print(cbx,":", items.count("D"), "({:.2f}%)".format(percent))


        #diff_fields = count_disparities(grp_df, fields=fields)

        
        print("Exercises:", len(self.grp_df.index.values))
        print("Exercises with differences:", len(self.diff_exercises))
        print("Number of differences:", len(self.diff_fields))


        if show_list:
            for exercise in self.diff_exercises:
                print(exercise)







class ConflictSolver:

    def __init__(self, df: pd.DataFrame, updates_df: pd.DataFrame, values_col="result", verbose_level=1):
        self.df = df
        self.updates_df = updates_df
        self.values_col = values_col
        self.verbose_level = verbose_level

        self.solved_df = self.solve_conflicts_ext()

    def count_pre_differences(self, exercises: list[str] = None):
        if exercises is None:
            exercises = self.pre_disp_stats.grp_df.index

        difference_count = 0
        for exercise in exercises:
            row = self.pre_disp_stats.grp_df.loc[exercise,:]
            difference_count += len(get_different_fields(row))
        return difference_count


    def solve_conflicts_ext(self):
        """
        Merge brute data with solved conflicts, and write result.
        The result is writen to a file where rows are indexed by the exercise identifier (relative path).
        
        Args:
            df: DataFrame with the original data.
            solve_df: DataFrame that contains the solved conflicts. Contains 'exercise', 'field_id' and 'result' (or values_col)

        Returns:
            dataframe containing merged table.
        """
        for column in ["exercise", "field_id", self.values_col]:
            if not column in self.updates_df:
                raise ValueError(f"Column {column} not found in 'solve_df'")


        solved_ex = list(self.updates_df["exercise"].unique())

        print("Original exercises:", len(self.df["exercise"].unique()))
        print(" - exercises possibly affected by updates:", len(solved_ex))


        compare_fields = R3_EXTENDED_FIELDS+ ["comments"]
        grp_df = group_table(self.df, cmp_columns=R3_FIELD_IDS,average_cols=R3_LIKERT_FIELDS, count=True)

        print("grp columns")
        print(grp_df.columns)

        print("Pre-merge:")
        self.pre_disp_stats = DisparityStats(grp_df, R3_EXTENDED_FIELDS)
        #self.pre_diff_exercises = show_disparities(grp_df, R3_EXTENDED_FIELDS, False, False)
        self.pre_disp_stats.show(False, False)
        
        print(separator())
        print("Merge:")
        merged_df = grp_df.copy()
        merge_grouped(merged_df, self.updates_df)
        return merged_df


def count_datapoints(df: pd.DataFrame, fields=[]):
    datapoints = 0
    for field in fields:
        datapoints += len(df[field].values) - len(df[df[field].isna()])
    return datapoints


def analyze_review_data():
    df = pd.read_csv(DATA_FILE_R3)
    print("Brute data: ")
    print("- Entries: ", len(df))
    print("- Exercises: ", len(df["exercise"].unique()))

    redt_df = select_redundant(df)
    #print("exercises:", len(redt_df["exercise"].unique()))

    # =====================================

    # detect disagreements.
    #- for each disagreement
    #  - check interview
    # - else, use default resolve

    grp_df = group_table(redt_df, R3_EXTENDED_FIELDS, R3_LIKERT_FIELDS, count=True)
    #print("Group entries:", len(grp_df))
    #print(grp_df)
    print("Reviews:")
    show_disparities(grp_df, R3_EXTENDED_FIELDS, True, False)
    
    print("-------------")
    # Solve 

    int_df = pd.read_csv(AGGREGATED_INT_PATH)

    grp_int_df = group_table(int_df, R3_EXTENDED_FIELDS, R3_LIKERT_FIELDS, count=True)
    print("Interviews:")
    show_disparities(grp_int_df, R3_EXTENDED_FIELDS, True, False)
    print("-------------")

    rsv_df = pd.read_csv(DEFAULT_RESOLVE)
    print("Resolve:", len(rsv_df))
    print("Resolve (exercises):", len(rsv_df["exercise"].unique()))





def new_merge(mode = "discard"):

    df = pd.read_csv(DATA_FILE_R3)
    print("Brute data: ")
    print("- Entries: ", len(df))
    print("- Exercises: ", len(df["exercise"].unique()))

    redt_df = select_redundant(df)
    #print("exercises:", len(redt_df["exercise"].unique()))

    # =====================================

    # detect disagreements.
    #- for each disagreement
    #  - check interview
    # - else, use default resolve

    # Solve 
    # Columns: exercise, <fields...>, username
    int_df = pd.read_csv(AGGREGATED_INT_PATH)


    rsv_df = pd.read_csv(DEFAULT_RESOLVE)
    print("Resolve:", len(rsv_df))
    print("Resolve (exercises):", len(rsv_df["exercise"].unique()))

    #TODO: count datapoints in int_df before and after
    selected_exercises = df[df["username"] == COORD_USER]["exercise"].unique()
    fixed_int_df = fix_interviews(int_df, selected_exercises, rsv_df)
    #fixed_int_df = int_df

    solve_df2, dis_df = split_aggrement_disaggr(fixed_int_df)
    #solve_df2 columns: "exercise", "field_id", "result"
    print("Agreed:", len(solve_df2))
    print("  Exercises:", len(solve_df2["exercise"].unique()))
    print("Disagreed:", len(dis_df))
    print("  Exercises:", len(dis_df["exercise"].unique()))

    #new_solve(grp_df, grp_int_df, rsv_df)
    # ------------------------------
    #show_disparities(grp_df, R3_EXTENDED_FIELDS, True, False)


    #solved_df = solve_coflicts(redt_df, solve_df2)
    csolver = ConflictSolver(redt_df, solve_df2)
    
    print("Solved - lines:", len(csolver.solved_df))
                
    # Los que permanencen sin resolver
    post_diff_fields_rows = count_disparities(csolver.solved_df, fields=R3_EXTENDED_FIELDS)
    post_diff_fields = diff_fields_as_dict(post_diff_fields_rows)



    pre_diff_exercises = csolver.pre_disp_stats.diff_exercises
    post_diff_excs = set(post_diff_fields.keys())
    assert post_diff_excs.issubset(pre_diff_exercises), "There are new exercises with disparities."

    print("Exercises with differences:", len(post_diff_excs))
    print("   Differences:", len(post_diff_fields_rows))
    solved_exercises = set(pre_diff_exercises).difference(post_diff_excs)
    print("   Solved exercises:", len(solved_exercises))
    cnt_diff = csolver.count_pre_differences(solved_exercises)
    print("   Differences in solved exercises:", cnt_diff)

    solved_df = csolver.solved_df
    if mode == "discard":
        #discord
        solved_df = solved_df[~solved_df.index.isin(post_diff_excs)]
        print("Not solved removed.")


    return solved_df



def main_check():
    solved_df = new_merge()
    canonical_df = load_r3_merged_reviews_red(mode = "discard")
    assert len(solved_df) == len(canonical_df), f"New merge:{len(solved_df)}. Canonical: {len(canonical_df)}"
    slv_exc = list(solved_df.index)
    can_exc = list(canonical_df["exercise"].unique())
    if set(slv_exc) != set(can_exc):
        not_in_can = set(slv_exc).difference(can_exc)
        not_in_sol = set(can_exc).difference(slv_exc)
        print("Not in canonical:", len(not_in_can))
        print("Not in sovled:", len(not_in_sol))
        print("solved[0]", solved_df.index[0])
        print("canonical[0]", canonical_df.index[0])
        return
    

    diff_exc = []
    for id in canonical_df.index:
        c_row = canonical_df.loc[id,R3_FIELD_IDS]
        exercise = canonical_df.at[id,"exercise"]
        s_row = solved_df.loc[exercise,R3_FIELD_IDS]
        for item in c_row.index:
            if str(c_row[item]) != str(s_row[item]):
                print("exc:", id, exercise)
                print(f"{item}:")
                print("c:", c_row[item], type(c_row[item]))
                print("s:", s_row[item], type(s_row[item]))
                return
    if len(diff_exc) > 0:
        print(f"Differences found in {len(diff_exc)} rows.")

    print("Ok")

#def 

def report_discarded():

    #canonical_df = load_r3_merged_reviews_red(mode = "discard")
    stacked_df = pd.read_csv(DATA_FILE_R3)
    merged_df = pd.read_csv(DIS_MERGED_DATA_FILE_R3)
    all_exercises = list(stacked_df["exercise"].unique())
    not_discarded = list(merged_df["exercise"].unique())
    discarded = set(all_exercises).difference(not_discarded)
    print("Discarded:", len(discarded))
    for exercise in discarded:
        users = get_users_for_exercise_in_df(stacked_df, exercise)
        print(exercise,":", users)



def test_all():
    s1 = pd.Series(index=R3_CORE_FIELDS, data=[1,2,3,4,5])
    s2 = pd.Series(index=R3_CORE_FIELDS, data=[1,2,3,4,5])
    print(s1 != s2)

    



if __name__ == "__main__":

    parser = argparse.ArgumentParser()
    parser.add_argument("request")

    args = parser.parse_args()

    if args.request == "check":
        main_check()
    elif args.request == "interviews":
        show_interviews()
    elif args.request == "discarded":
        report_discarded()
    elif args.request == "all":
        test_all()
