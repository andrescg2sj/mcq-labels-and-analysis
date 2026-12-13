"""Show information about exercises in dataset
"""
import argparse
import pandas as pd

from dataproc.autorev.rameshmetrics import DISCARD_LIST
from dataproc.round3.basic import DATA_FILE_R3
from dataproc.round3.config import R3_CORE_FIELDS
from dataproc.round3.extended import load_r3_merged_reviews_red
from dataproc.utils import load_list



def show_all_exercises():
    df = pd.read_csv(DATA_FILE_R3)
    exercises = (df["exercise"].unique())
    for exercise in exercises:
        print(exercise)

def load_discarded_exercises():
    return load_list(DISCARD_LIST)

def select_non_redundant(df: pd.DataFrame):
    """

    Args:
        df: pd.DataFrame: a dataframe that contains the column 'username'
    """
    user_count_sr = df.groupby("exercise")["exercise"].value_counts()
    #print(user_count_sr)
    return list(user_count_sr[user_count_sr.isin([1])].index)

def show_non_redundant_exercises():
    all_df = pd.read_csv(DATA_FILE_R3)
    non_rdt_exercises = select_non_redundant(all_df)
    for exercise in non_rdt_exercises:
        print(exercise)

def show_conflict_exercises():
    all_df = pd.read_csv(DATA_FILE_R3)
    discarded_exercises = load_discarded_exercises()
    non_rdt_exercises = select_non_redundant(all_df)
    
    conflict_exercises = discarded_exercises.copy()
    for exercise in non_rdt_exercises:
        conflict_exercises.remove(exercise)
    
    for exercise in conflict_exercises:
        print(exercise)

def show_exercise_info(exercise: str):
    all_df = pd.read_csv(DATA_FILE_R3)

    selected_df = all_df[all_df["exercise"] == exercise]
    print(selected_df[R3_CORE_FIELDS+ ["username"]])



if __name__ == "__main__":
    #register_format_test()
    #clean_data()
    #test_resolve(False)
    #test_df()
    
    parser = argparse.ArgumentParser()
    #parser.add_argument("-i", "--images", choices=["file","browser", "none"],nargs="?", default="none")
    #parser.add_argument("-d", "--datasource", choices=["redundant","discard", "resolve"],nargs="?", default="discard")
    subparsers = parser.add_subparsers(dest="subcommand")
    
    parser_al = subparsers.add_parser("list", help="Show list of exercises")
    parser_al.add_argument("subset", choices=["all","selected","non-redundant","conflicts","discarded"], help="Selects the subset of exercises to be shown")
    parser_sh = subparsers.add_parser("show", help="Show exercise details")
    parser_sh.add_argument("exercise", help="Exercise identifier.")

    args = parser.parse_args()

    if args.subcommand == "list":
        if args.subset == "conflicts":
            show_conflict_exercises()
        elif args.subset == "non-redundant":
            show_non_redundant_exercises()
    elif args.subcommand == "show":
        show_exercise_info(args.exercise)



    
