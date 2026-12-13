import argparse
import numpy as np
import pandas as pd

import warnings

from dataproc.interrater import calculate_krippendorff_for_item, calculate_krippendorffs
from dataproc.matrices import diff_exercise_matrix, diff_indicator_matrix, get_exercise_distribution, print_matrix, zero_matrix
from dataproc.quant.prepare import boolean_to_numeric
from dataproc.quant.sources import ALL_USERS_R2
from dataproc.round1.r1original import R1_CHECKBOX_IDS
from dataproc.groupstats import group_table
from dataproc.round3.basic import count_diff_indicators
from dataproc.statistics import get_perfect_exercises
from dataproc.statmetrics import average_table, count_differences_by_indicator
from dataproc.tasks import invert_distribution

from sklearn.metrics import cohen_kappa_score

from dataproc.utils import separator
from report.tables import Table

SOURCE_DATA = "data/round1/stacked.csv"


def get_perfect_exercises_r1(df : pd.DataFrame):
    num_table = boolean_to_numeric(df,["errors"] + R1_CHECKBOX_IDS)
    average = average_table(num_table,["errors"] + R1_CHECKBOX_IDS+  ["difficulty"])

    #print("columns:", average.columns.to_list())

    perfect_exc = get_perfect_exercises(average, ["errors"] + R1_CHECKBOX_IDS, value = 0)
    print(perfect_exc)
    print("perfect count:", len(perfect_exc))
    #perf_df = average.loc[perfect_exc]
    return perfect_exc 
    #print("check:", len(perf_df))
    #print(perf_df)
    

def r1_stats():

    df = pd.read_csv(SOURCE_DATA)

    users = list(df["username"].unique())
    assert set(users).issubset(ALL_USERS_R2), "unknown users"

    # ¿Cuántas discrepancias hay?
    group_df = group_table(df, cmp_columns=R1_CHECKBOX_IDS, count=True)
    print("exercises:", len(group_df))

    distribution = get_exercise_distribution(df)
    matrix = diff_exercise_matrix(group_df, distribution, users)
    ind_matrix = diff_indicator_matrix(group_df,distribution, users)
    print("exercise level differences:")
    print_matrix(matrix, titles=users)    
    print("indicator level differences:")
    print_matrix(ind_matrix, titles=users)    

    # Separe by reviewers
    for i in range(max(group_df["users"])+1):
        rev_exercises = group_df[group_df["users"] == i].index.values
        if len(rev_exercises) > 0:
            print(f"{i} reviewers:", len(rev_exercises))


    diff_by_field = count_differences_by_indicator(group_df, R1_CHECKBOX_IDS)
    for key, value in diff_by_field.items():
        print(f"{key}:{value}")

    diff_by_ex = count_diff_indicators(group_df)

    # test
    vertical_sum = int(diff_by_ex.sum().iloc[0])
    horizontal_sum = sum([v for k,v in diff_by_field.items()])
    assert vertical_sum == horizontal_sum

    #Agreed
    agreed_diffs_df = diff_by_ex[diff_by_ex["differences"] == 0]
    print(f"== Agreed: {len(agreed_diffs_df)} ==")
    for ex in agreed_diffs_df.index.values:
        print(ex)

    agreed_df = group_df.loc[agreed_diffs_df.index]
    column_counts = agreed_df.groupby("users")["users"].value_counts() 
    print(column_counts)

    print()
    # perfect exercises
    perfect_exc = get_perfect_exercises_r1(df)
    num_perfect = len(perfect_exc)
    print(f"perfect: {num_perfect}/{len(group_df)} ({num_perfect*100/len(group_df):.2f}%)")

    perf_df = group_df.loc[perfect_exc]

    #grouped_counts = group_df.groupby('users')['Name'].value_counts()
    #print(grouped_counts)`

    #print("  perf: 2 reviewers:", perf_df['users'].count(2))

    column_counts = perf_df.groupby("users")["users"].value_counts() 
    print(column_counts)


def calculate_krippendorffs(item = None):
    df = pd.read_csv(SOURCE_DATA)
    if item is None:
        t = Table(names=["Elemento", "Alpha de Krippendorff"])
        for cbx in R1_CHECKBOX_IDS:
            alpha = calculate_krippendorff_for_item(df, cbx)
            t.add_row([cbx, f"{alpha:.3f}"])
        with open("out/r1-kirppendorff.html", "wt") as file_out:
            file_out.write(t.to_html())
        print("Tabla escrita.")
    else:
        calculate_krippendorff_for_item(df, item)

def cohen_k_agreement_matrix(df, item, user_dist = None, users = None):
    if user_dist is None:
        user_dist = get_exercise_distribution(df)
    if users is None:
        users = list(user_dist.keys())

    agree = zero_matrix(len(users))
    count = zero_matrix(len(users))

    with warnings.catch_warnings():
        warnings.filterwarnings('error')
        for i, user_i in enumerate(users):
            for j,user_j in enumerate(users):
                #common exercises
                common_exc =set(user_dist[user_i]).intersection(set(user_dist[user_j]))
                count[i][j] = len(common_exc)
                if len(common_exc) > 0:
            # do something in response
                    print("Users:", user_i, user_j)
                    pair_df = df[df["exercise"].isin(common_exc)]
                    data_i = pair_df[pair_df["username"] == user_i]
                    data_j = pair_df[pair_df["username"] == user_j]
                    assert len(data_i) == len(data_j)
                    assert len(data_i) > 1
                    assert len(data_i["exercise"].values) == len(data_j["exercise"].values)
                    try:
                        k = cohen_kappa_score(data_i[item].values, data_j[item].values,labels=[True,False])
                        agree[i][j] = k
                    except Warning as w:
                        print("Warning:", str(w))
                        print(f"  {user_i}:", data_i[item].values)
                        print(f"  {user_j}:", data_j[item].values)
                        #agree[i][j] = np.nan
                
                else:
                    agree[i][j] = np.nan
    return agree, count


def interannotator_agreement(selected = None):
    """
    
    IAA (Inter Annotator Agreement)
    AKA inter-rater agreement    
    """
    
    df = pd.read_csv(SOURCE_DATA)
    print("Entries:", len(df))

    user_dist = get_exercise_distribution(df)
    users = list(user_dist.keys())
    print("Users:", len(users))
    exc_dist = invert_distribution(user_dist)
    print("Exercises:", len(exc_dist.keys()))

    reviews = [[] for i in range(4)]
    for exercise in exc_dist:
        i = len(exc_dist[exercise])
        reviews[i].append(exercise)
    for i in range(len(reviews)):
        print(f"{i}: {len(reviews[i])} exercises")
    

    elements = R1_CHECKBOX_IDS
    if selected is not None:
        elements = [selected]
    for item in elements:
        #item = R1_CHECKBOX_IDS[0]
        #calculate IAA
        print("Item:", item)
        agreement,count = cohen_k_agreement_matrix(df,item, user_dist=user_dist, users=users)
        print("- Agreement:")
        print_matrix(agreement,titles=users, adjust=True)
        print("- Count:")
        print_matrix(count,titles=users)
        print(separator())

        




def short_stats():
    df = pd.read_csv(SOURCE_DATA)
    get_perfect_exercises_r1(df)


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    subparsers = parser.add_subparsers(dest="subcommand")
    parser_st = subparsers.add_parser("stats", help="Data and procedure checks")
    parser_st.add_argument("modifier", nargs="?")

    parser_ia = subparsers.add_parser("cohen", help="inter annotator agreement")
    parser_ia.add_argument("item", nargs="?")

    parser_kp = subparsers.add_parser("krippendorff", help="inter annotator agreement")
    parser_kp.add_argument("item", nargs="?", choices=R1_CHECKBOX_IDS, help="item name")

    
    args = parser.parse_args()

    if args.subcommand  == "stats":
        if args.modifier == "short":
            short_stats()
        else:
            r1_stats()
    elif args.subcommand == "choen":
        interannotator_agreement(args.item)
    elif args.subcommand == "krippendorff":
        calculate_krippendorffs(args.item)
    else:
        print("Unknown parameter:", args.item)