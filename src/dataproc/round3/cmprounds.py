"""
Compare rounds    
"""



import argparse
from math import ceil
from numpy import mean
import pandas as pd
from dataproc.charts import double_histogram
from dataproc.quant.sources import DIFFICULTY_DATA_R2, ANONYMIZED_DATA_R2
from dataproc.round3.basic import DATA_FILE_R3
from dataproc.round3.config import DEFAULT_RESOLVE, ROUND3_USERS
from dataproc.round3.extended import load_r3_redundant_reviews
from dataproc.statistics import difficulty_stats

def interpolate(a : float, b : float, param : float) -> float:
    """Interpolate valeus

    interpolate(a,b,0) = a
    interpolate(a,b,1) = b

    Args:
        a (float): numeric value
        b (float): numeric value
        param (float): Floating point number between 0 and 1

    Returns:
        float: interpolation of a and b
    """
    return a*(1-param) + b*param

def adapt_function(x):
    adapt_vector = [0,0,1,2,2]
    i = int(x)
    ip = ceil(x)
    if ip == i:
        return adapt_vector[i]
    return interpolate(adapt_vector[i], adapt_vector[ip], x - i)



def compare_diff_perfect():
    """
    compare perfect exercises
    
    :param df: Description
    :type df: pd.DataFrame
    """
    #R2
    #select difficulty values for perfect exercises in R2
    filename = DIFFICULTY_DATA_R2
    revs2, revs3 = difficulty_stats(filename) 

    perf_revs_R2 = revs2+ revs3
    print("R2 mean:", mean(perf_revs_R2))

    #R3
    df = load_r3_redundant_reviews()
    #get difficulty values for perfect (defects=0) exercises in R3
    perf_df = df[df["defects"] == 0]
    #difficulty: perf_df["difficulty"]  
    values = list(perf_df["difficulty"].values)    

    print("R3 values:", len(values))
    adapted_values_R3 = [adapt_function(x) for x in values]

    #see histogram_by_defects()
    #fig = px.histogram({label: values}, x=label)
    
    #Collapse values:
    # very easy, easy (0,1) -> easy (0)
    # medium (2) -> medium (2)
    # difficult, very difficult (3,4) -> difficult(2)
    print("R3 mean:", mean(adapted_values_R3))

    #TODO: percent=True
    double_histogram(adapted_values_R3, perf_revs_R2, "R3 (adapted, 0 defects)", "R2 (0 defects)")

    pass

def compare_transforms_perf():
    df = load_r3_redundant_reviews()
    #post average
    perf_df = df[df["defects"] == 0]

    #pre average
    pre_avg_df = pd.read_csv(DATA_FILE_R3)
    print("users:", pre_avg_df["username"].unique())
    print("pre average:", len(pre_avg_df))
    #get relevant exercises (0 defects)
    selected_df = pre_avg_df.loc[pre_avg_df["exercise"].isin(perf_df["exercise"])].copy()

    compare_transforms(perf_df, selected_df)

def compare_transforms_all(df : pd.DataFrame):
    """_summary_

    Args:
        df (pd.DataFrame): reviews (2 or more reviews)
    """
    #post average
    print("post average:", len(df))

    #pre average
    pre_avg_df = pd.read_csv(DATA_FILE_R3)
    print("pre average:", len(pre_avg_df))
    #get relevant exercises (2 or more reviews)
    selected_df = pre_avg_df.loc[pre_avg_df["exercise"].isin(df["exercise"])].copy()
    print("  selected (2 or more reviews):", len(pre_avg_df))

    compare_transforms(df, selected_df)

def pre_avg_transform(pre_df : pd.DataFrame):
    pre_df["tf_difficulty"] = [adapt_function(x) for x in pre_df["difficulty"].values]
    #selected_df["tf_difficulty"] = [0]*len(selected_df)
    grouped_df = pre_df.groupby("exercise").mean(numeric_only=True)
    return grouped_df


def compare_transforms(post_df, pre_df):
    # Post average transform
    print("perfect exercises:", len(post_df))
    #difficulty: perf_df["difficulty"]  
    values = list(post_df["difficulty"].values)    
    print("values:", len(values))
    adapted_values_R3 = [adapt_function(x) for x in values]
    print("Post-avg elements:", len(adapted_values_R3))

    # Pre-average trasnform

    # load pre-average
    print("---")
    print("selected:", len(pre_df))
    print("transformed:", len(pre_df))
    # group / average
    print("sel columns:", pre_df.columns)
    grouped_df = pre_avg_transform(pre_df)
    print("R3 elements:", len(grouped_df))

    double_histogram(adapted_values_R3, grouped_df["tf_difficulty"].values, "post-avg", "pre-avg")


def compare_diff_all():

    #

    #load R2 
    r2_df = pd.read_csv(ANONYMIZED_DATA_R2)
    users = ROUND3_USERS.copy()
    #only experts
    exp_df = r2_df.loc[r2_df["username"].isin(users)]
    print("R2 reviews:", len(exp_df))
    print("R2 users:", list(exp_df["username"].unique()))
    grp_r2_df = exp_df.groupby("exercise").mean(numeric_only=True)
    r2_values = grp_r2_df["difficulty"].values
    print("R2 values:", len(r2_values))
    print("R2 mean:", mean(r2_values))

    r3_df = load_r3_redundant_reviews()
    print("R3 exercises:", len(r3_df))
    grp_r3_df = pre_avg_transform(r3_df)
    r3_values =grp_r3_df["tf_difficulty"].values
    print("R3 values:", len(r3_values))
    print("R3 mean:", mean(r3_values))
    double_histogram(r2_values, r3_values, "R2 all (difficulty)", "R3 all (difficulty)")


def show_dataset(target):
    if target == "pre-avg":
        r2_df = pd.read_csv(ANONYMIZED_DATA_R2)
        users = ROUND3_USERS.copy()
        #only experts
        exp_df = r2_df.loc[r2_df["username"].isin(users)]
        print("R2 reviews:", len(exp_df))
        print("R2 exercises:", len(exp_df["exercise"].unique()))
    pass

def check_conflicts():
    FILE1 = "out/conflict-detailed.csv"
    df1 = pd.read_csv(FILE1)
    df2 = pd.read_csv(DEFAULT_RESOLVE)
    print("df1:", len(df1))
    print("df2:", len(df2))

    for exercise in df1["exercise"].unique():
        selected_df1 = df1[df1["exercise"] == exercise]
        selected_df2 = df2[df2["exercise"] == exercise]
        if len(selected_df1) != len(selected_df2):
            ex1 = set(selected_df1["field_id"].values)
            ex2 = set(selected_df2["field_id"].values)
            print(exercise)
            #print("  in 1, not in 2:", ex1.difference(ex2))
            #print("  in 2, not in 1:", ex2.difference(ex1))


if __name__ == "__main__":
    #register_format_test()
    #clean_data()
    #test_resolve(False)
    #test_df()
    
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="subcommand")
    parser_tf = subparsers.add_parser("transform")
    parser_tf.add_argument("target", choices=["perfect", "all"])
    parser_df = subparsers.add_parser("difficulty")
    parser_df.add_argument("target", choices=["perfect", "all"])

    parser_ds = subparsers.add_parser("dataset")
    parser_ds.add_argument("target", choices=["pre-avg"])
    parser_ck = subparsers.add_parser("check", help="check conflicts")
    

    args = parser.parse_args()



    if args.subcommand == "difficulty":
        if args.target == "all":
            compare_diff_all()
            pass
        elif args.target == "perfect":


            compare_diff_perfect()
            pass
    elif args.subcommand == "check":
        check_conflicts()
    elif args.subcommand == "transform":

        if args.target == "perfect":
            compare_transforms_perf()
            pass
        elif args.target == "all":
            compare_transforms_all()
            pass
    elif args.subcommand == "dataset":
        #if args.target == "pre-avg":
        show_dataset(args.target)

