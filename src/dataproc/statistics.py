
# TODO: test count_agreed_items() with a small known DataFrame 

import argparse
import csv
import os
import sys
import pandas as pd
import numpy as np

from dataproc.agreements import agreement_table, disparity, get_agreed_data, get_agreed_exercises, list_disagreed
from dataproc.quant.sources import ASSISTANTS, CHECKBOX_IDS, ANONYMIZED_DATA_R2, ANONYMIZED_DATA_R2, DIFFICULTY_DATA_R2

from dataproc.statmetrics import count_exercises, count_exercises_per_user_count, count_users_per_exercise
from dataproc.utils import END_LINE, save_list, separator

####################
# Utils
####################

def type_unescape(value):
    if value.startswith("_"):
        value = value[1:]
        return True if value == "True" else False
    return value

# select exercises with a given value for a given property
def query(df, property, value):

    selected = df[df[property] == value]
    return selected

def local_str(number):
    return f"{number:3f}".replace(".",",")



def get_perfect_exercises(df : pd.DataFrame, properties : list[str], index_column = None, value = False) -> list[str]:
    """
    Get exercises where all the properties are set to False.

    Parameters:
    - agreed_df: dataframe of exercises. Exercises as index.
    
    Returns:
    list[str]: a list with te references of the exercises
    """
    defects_df = pd.DataFrame(index = df.index)
    defects_df['defects'] = df.sum(axis=1)
    perfect_df = df[defects_df['defects'] == 0]
    return perfect_df.index.values




def _old_get_perfect_exercises(agreed_df : pd.DataFrame, properties : list[str], index_column = None, value = False) -> list[str]:
    """
    Get exercises where all the properties are set to False.

    Parameters:
    - agreed_df: dataframe of exercises. They MUST be fully agreed by all users.
    
    Returns:
    list[str]: a list with te references of the exercises
    """
    perfect_exercises = []
    for exercise in agreed_df['exercise'].unique():
        exercise_df = agreed_df[agreed_df['exercise'] == exercise]
        #print(f"Checking exercise: {exercise}")
        data = [(exercise_df[prop].iloc[0] == value) for prop in properties]
        #print(data)
        if all(data):
            perfect_exercises.append(exercise)
    return perfect_exercises


def save_perfect_exercises(filename, df : pd.DataFrame, perfect_exercises: list[str]):


    headers = ["exercise", "count"]
    #data = dict([(key, []) for key in headers])

    with open(filename, "wt") as file_out:
        csvwriter = csv.writer(file_out)
        csvwriter.writerow(headers)
        for exercise in perfect_exercises:
            exercise_df = df[df["exercise"] == exercise]
            users = exercise_df["username"].values
            assert len(users) == len(exercise_df), "count failed"
            csvwriter.writerow([exercise, len(users)])




def general_statistics():
    pass

    df = pd.read_csv(ANONYMIZED_DATA_R2)
    count_exercises(df)

    users_df = count_users_per_exercise(df)
    print(f"User counts DataFrame: {len(users_df)} rows")
    exercise_counts = count_exercises_per_user_count(users_df)

    

    redundant_exercises = sum(exercise_counts[2:], [])
    redex_df = df[df['exercise'].isin(redundant_exercises)]

    agreed_exercises = get_agreed_exercises(redex_df, CHECKBOX_IDS)
    print(f"Agreed exercises: {len(agreed_exercises)}")
    agreed_df = get_agreed_data(df, CHECKBOX_IDS, exercises=agreed_exercises)
    print(f"Agreed exercises DataFrame: {len(agreed_df)} rows") 
    #agreed_df.to_csv("out/agreed_exercises.csv", index=False)
    perfect_ex = _old_get_perfect_exercises(agreed_df, CHECKBOX_IDS)
    print(f"Perfect exercises: {len(perfect_ex)}")
    perfect_filename = "out/perfect2.csv"
    if not os.path.exists(perfect_filename):
        save_perfect_exercises(perfect_filename, df, perfect_ex)
    #save_list(perfect_ex, "out/perfect.txt")

    print(separator())
    disparity(df, "out/analysis-overall.csv")
    print(separator())

    #Without assistants
    woa_df = df[~df['username'].isin(ASSISTANTS)]
    users_woa_df = count_users_per_exercise(woa_df)
    count_exercises_per_user_count(users_woa_df)

    agreed_exercises_woa = get_agreed_exercises(woa_df, CHECKBOX_IDS)
    print(f"Agreed exercises (without assistants): {len(agreed_exercises_woa)}")
    agreed_woa_df = get_agreed_data(woa_df, CHECKBOX_IDS, exercises=agreed_exercises_woa)
    perfect_ex_woa = _old_get_perfect_exercises(agreed_woa_df, CHECKBOX_IDS)
    print(f"Perfect exercises (Without assistants): {len(perfect_ex_woa)}")

    print()
    # disparity
    disp_columns = ['count']+ CHECKBOX_IDS
    table = {}
    for c in disp_columns:
        table[c] = []
    for i, exercises in enumerate(exercise_counts[1:],1):
        if len(exercises) > 0:
            subset_df = df[df["exercise"].isin(exercises)]
            print("number of users:", i)
            print("  selected exercises:", len(exercises))
            print("  dataset size:", len(subset_df))
            disp_dct = disparity(subset_df, f"out/analysis_{i}rev.csv")

            table['count'].append(i)


            for c in disp_dct.keys():
                table[c].append(disp_dct[c])


            agreed_exercises = get_agreed_exercises(subset_df, CHECKBOX_IDS)
            print(f"  Agreed exercises: {len(agreed_exercises)}")
            agreed_df = df[df["exercise"].isin(agreed_exercises)]

            perf_ex = _old_get_perfect_exercises(agreed_df, CHECKBOX_IDS)
            print("  perfect exercises: ", len(perf_ex)) 
            print()


    disp_df = pd.DataFrame(table)
    disp_df.reindex(columns=disp_columns)
    disp_df.to_csv("out/disparities.csv")





def advanced_analysis(df : pd.DataFrame):
    pass




def write_common_table():
    matrix = agreement_table(parameters=CHECKBOX_IDS,common_filename="common-table.csv")



def write_detailed_tables():

    with open("out/ag_tables.csv","wt") as file_out:
        for prop in CHECKBOX_IDS:
            file_out.write(prop + END_LINE)
            matrix = agreement_table(parameters=[prop])
            header_line= ";".join(["-"]+ list(matrix.columns))
            file_out.write(header_line + END_LINE)
            for index, row in matrix.iterrows():
                values = [index] +[local_str(row[col]) if row[col] != 0 else "" for col in matrix.columns]
                str_row = ";".join(values)
                file_out.write(str_row + END_LINE)
            file_out.write(END_LINE)

def compact(values : list):
    """
    Converts values to a fixed length string, and counts occurrences.
    
    :param values: numerical values
    :type values: list
    """
    compacted = dict()
    for v in values:
        label = f"{v:.3f}"
        count = compacted.get(label, 0)
        count += 1
        compacted[label] = count
    return compacted


def group_exercises_per_user_count_impl1(df):
    #This doesn't work. Why?

    users_df = count_users_per_exercise(df)
    exercise_counts = count_exercises_per_user_count(users_df)
    return exercise_counts

def group_exercises_per_user_count_impl2(df):
    exercise_counts = dict()
    for exercise in df['exercise'].unique():
        exercise_df = df[df['exercise'] == exercise]
        user_count = len(exercise_df['username'].unique())
        if user_count not in exercise_counts:
            exercise_counts[user_count] = []
        exercise_counts[user_count].append(exercise)
    return exercise_counts

#Hint: 
def difficulty_stats(filename):
    """
    Show averages of difficulty labels for exercises.
    
    Parameters:
    - filename: path to csv file with columns: exercise,difficulty,username
    """

    df = pd.read_csv(filename)

    two_revs = []
    three_revs = []

    all_exercises = df['exercise'].unique()
    print("exercises:", len(all_exercises))

    for exercise in all_exercises:
        ex_df = df[df['exercise'] == exercise]
        values = ex_df['difficulty'].values
        avg = sum(values) / len(values)
        if len(values) == 2:
            #print(f"avg: {avg:.3f} / {len(values)}")
            two_revs.append(avg)
        elif len(values) == 3:
            three_revs.append(avg)
        else:
            print("?", exercise, len(values))

    two_revs.sort()
    three_revs.sort()

    d_two = compact(two_revs)
    d_three = compact(three_revs)

    print(f"2 Reviews: average difficulty ({len(two_revs)} exercises)")
    #for avg in two_revs:
    #    print(f"{avg:.3f}")
    #print(d_two)
    #print(",".join([f"{value:.3f}" for value in two_revs]))

    print(f"3 Reviews: average difficulty ({len(three_revs)} exercises)")
    #for avg in three_revs:
    #    print(f"{avg:.3f}")
    #print(d_three)
    #print(",".join([f"{value:.3f}" for value in three_revs]))
    return two_revs, three_revs


    # with open(filename, "rt") as file_in:
    #     csvreader = csv.reader(file_in)
    #     next(csvreader)
    #     for row in csvreader:


def all_difficulties():
    """
    Return a dictionary with all exercises and their reviewed difficulty values as a list.
    """
    df = pd.read_csv(ANONYMIZED_DATA_R2)

    data = {
        "exercise": [],
        "difficulty" : []
    }

    for exercise in df["exercise"].unique():
        exercise_df = df[df["exercise"] == exercise]
        
        difficulties = [float(x) for x in exercise_df["difficulty"].values]
        #difficulties = list(exercise_df["difficulty"].values)

        assert len(difficulties) >= 1 and len(difficulties) <= 3, "suspicious number of values"
        #avg_diff = sum(difficulties) / len(difficulties)
        #str_diff = str(avg_diff)
        data["exercise"].append(exercise)
        data["difficulty"].append(difficulties)
        pass

    return data

def my_mean(values):
    return sum(values) / len(values)


def show_all_difficulties():
    """
    Calculate and show the mean difficulty for all exercises.
    """
    data = all_difficulties()
    all_means = []
    for exercise, values in zip(data["exercise"], data["difficulty"]):
        mean_diff = my_mean(values)
        all_means.append(mean_diff)
        print(f"{exercise}: {mean_diff:.3f} ({len(values)} reviews)")
    print(f"Total exercises: {len(data['exercise'])}")
    print(f"Overall mean difficulty: {my_mean(all_means):.3f} ({len(all_means)} exercises)")

if __name__ == "__main__":



    #test_load()
    #test_dataframe()
    #group("confusing-ambiguous")
    #build_agreed_table(DEFAULT_DATA, out_filename="out/agreed_exercises.csv")
    
    #test_perfect_exercises()
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="subcommand")
    subparsers.add_parser("testan")
    cm_prs = subparsers.add_parser("cmntbl")
    tb_prs = subparsers.add_parser("table")
    tb_prs.add_argument("parameter", nargs="?")
    tb_prs.add_argument("-w","--write", action="store_true")
    tb_prs.add_argument("-a","--all", action="store_true")
    sl_prs = subparsers.add_parser("select")
    sl_prs.add_argument("property")
    sl_prs.add_argument("value")
    st_prs = subparsers.add_parser("stats")
    st_prs.add_argument("modifier", nargs="?")
    st_prs = subparsers.add_parser("listdag", help="list disagreed exercises for a given parameter")
    st_prs.add_argument("property")
    st_prs.add_argument("-f", "--file", default=ANONYMIZED_DATA_R2)
    st_prs = subparsers.add_parser("difficulty")
    st_prs.add_argument("filename", nargs="?", default=DIFFICULTY_DATA_R2)
    ad_prs = subparsers.add_parser("alldiff", help="show all difficulties")

    args = parser.parse_args()


    if args.subcommand == "testan":
        #test_anonimize()
        print("test_anonimize(): Not implemented.") 
        pass
    elif args.subcommand == "alldiff":
        show_all_difficulties() 
    elif args.subcommand == "difficulty":
        difficulty_stats(args.filename) 
    elif args.subcommand == "cmntbl":
        write_common_table()
    elif args.subcommand == "table":
        if args.all:
            write_detailed_tables()
        else:
            assert args.parameter is None or type(args.parameter) == str, "parameter is not a string"
            if args.parameter is None:
                agreement_table(output_filename="agreement_table.csv")
            else:
                agreement_table(parameters=[args.parameter], output_filename=f"agt_table_{args.parameter}.csv")

    elif args.subcommand == "listdag":
        df = pd.read_csv(args.file)
        list_disagreed(df, args.property)
        
    elif args.subcommand == "stats":
        print("statistics")
        if args.modifier is None:
            general_statistics()
        elif args.modifier == "disp":
            df = pd.read_csv(ANONYMIZED_DATA_R2)
            print("analizing disparities")
            disparity(df)
        else:
            print("Unknown modifier:", args.modifier)
    elif args.subcommand == "select":
        print(args.property)
        print(args.value)
        df = pd.read_csv(ANONYMIZED_DATA_R2)
        value = type_unescape(args.value)
        if not type(value) == bool:
            print(type(value), "wrong type")
            print(f"src='{args.value}' value='{value}'")
            sys.exit(1)
        #if value
        selected = query(df, args.property, value)
        exercises = selected['exercise'].unique() 
        print(exercises)
        print("count:", len(exercises))
    else:
        pass
