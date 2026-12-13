import argparse
import os

import pandas as pd
import numpy as np

from dataproc.round3.config import EXC_PREFIX, R3_CORE_FIELDS, SOLVED_PATH_R3
from dataproc.round3.extended import load_r3_merged_reviews_red
from dataproc.reports.common import _OLD_calculate_global_correction
from dataproc.reports.config import AUTOEVAL_PATH, bool_field

from sklearn.metrics import f1_score
from sklearn.metrics import accuracy_score

from  itertools import combinations

from dataproc.utils import load_list, save_list, separator, show_list

LABELS = os.path.join(AUTOEVAL_PATH, "data/model_labels/gpt-o4m-round3-tst1/evaluation.csv")

DISCARD_LIST = "data/round3/merged/discarded.txt"



def inverse_qID(ramesh_qID):
    """Convert questionID identifiers used for exercises in Ramesh Experiment to references used in Labeler/LabeLearn
    """
    return EXC_PREFIX + ramesh_qID[:-len("_rms")]+".json" 

def qID_from_excrp(rel_path):
    """Transform relative_path (LabeLearn)"""
    filename = rel_path[len(EXC_PREFIX):]
    basename = filename[:-len(".json")] 
    return basename + "_rms"

def reencode(vector : pd.Series, target="labelearn"):
    """_summary_

    Args:
        vector (pd.Series): _description_
        target (str, optional): _description_. Defaults to "labelearn".

    Raises:
        NotImplementedError: _description_

    Returns:
        pd.Series: re-encoded vector of values
    """
    if target == "labelearn":
        return vector - 1
    elif target == "Ramesh":
        return vector + 1
    raise NotImplementedError(f"Unknown target: {target}")

def extract_items_R2LLfmt(df, columns):
    """Extract columns from 'evaluations.csv'-formatted dataframe and convert
    to LabeLearn encoding (column names for 'criteria' are preserved).

    Args:
        df (pd.DataFrame): 'evaluations.csv' (Ramesh et al. format)  dataframe.
        columns (_type_): _description_

    Returns:
        _type_: LabeLearn encoded DataFrame.
    """
    new_df = df[columns + ["questionID"]].copy()

    question_ids = df["questionID"].values
    exercises = [inverse_qID(item)for item in question_ids]
    new_df["exercise"] = exercises

    for src_column, item in zip(columns, R3_CORE_FIELDS):
        #new_df[item] = new_df[src_column] - 1
        new_df[item] = reencode(new_df[src_column], target="labelearn")

    return new_df


def get_global_correction_from_Rfmt(df: pd.DataFrame, selected_fields : list = None):
    """Generate two dataframes with a global correction ("correct") column, from human ratings and automatic predictions
    containead in a dataframe in `evaluations.csv` (Ramesh et al.) format.

    Args:
        df (pd.DataFrame): DataFrame in `evaluations.csv` (Ramesh et al.) format.
        selected fields (list): sublist of R3_CORE_FIELDS. If None, all are useda.

    Return:
        pd.DataFrame, pd.DataFrame: human and automatic ratings, with "correct" column (global prediction)
    """
    human_df = extract_items_R2LLfmt(df, [f"criteria {i}" for i in range(6,11)])
    auto_df = extract_items_R2LLfmt(df, [f"auto {i}" for i in range(6,11)])

    # calculate errors (see rqsfactory)
    _OLD_calculate_global_correction(human_df, code_mask = True, selected_fields= selected_fields)
    _OLD_calculate_global_correction(auto_df, code_mask = True, selected_fields= selected_fields)
    #df.to_csv("out/processed-eval-autorev.csv")

    return human_df, auto_df

def global_stats_from_Rfmt(df : pd.DataFrame, selected_fields: list = None):
    """Extract data from an `evaluation.csv` type DataFrame (Ramesh evaluator), convert to LabeLearn format,
      calculate global correction and show statistics.

    Args:
        df (pd.DataFrame): in `evaluation.csv` format (Ramesh evaluations.)
        items (list, optional): Restrict processed fields to those in the list. If the variable contains None, al fields are processed.

    Returns:
        _type_: _description_
    """

    #- rename columns &  reencode 1 -> 0, etc.
    #  (or create new columns)

    #df["exercise"] = df["ID"]
    human_df, auto_df = get_global_correction_from_Rfmt(df, selected_fields=selected_fields)



    #count correct
    print("  Exercises:", len(df))
    human_correct = list(human_df["correct"].values)
    print("  (Human) correct exercises:", human_correct.count(True))
    auto_correct = list(auto_df["correct"].values)
    print("  (Auto) correct exercises:", auto_correct.count(True))

    for item in R3_CORE_FIELDS:
        field = bool_field(item)
        values = list(auto_df[field].values)
        print(f"  {item} ->",values.count(False))

    
    accuracy = accuracy_score(human_correct, auto_correct)
    print("  accuracy:", accuracy)
    f1 = f1_score(human_correct, auto_correct, average="weighted")
    print("  F1-Score:", f1)
    return f1



def correct_mask_combinations():

    pass
    #- load CSV
    df = pd.read_csv(LABELS)

    max_f1 = -1
    selected = None
    for n in range (2,6):
        #subsets of n elements in R3_CORE_FIELDS
        for x in combinations(R3_CORE_FIELDS, n):
            f1 = global_stats_from_Rfmt(df, x)
            print (x, "->", f1)
            if f1 > max_f1:
                max_f1 = f1
                selected = x

    print("selected:", selected, max_f1)

def select_relevant(df):
    discard_exc = load_list(DISCARD_LIST)
    discrad_qid = [qID_from_excrp(item) for item in discard_exc]
    df = df[~df["questionID"].isin(discrad_qid)]
    return df

def check_qID_list(qid_list : list[str]):
    exc_list = [inverse_qID(item) for item in qid_list]
    df = load_r3_merged_reviews_red("discard")
    reference_exc = set(df["exercise"].values)
    return set(exc_list) == reference_exc

def simple_test(path = LABELS):
    
    df = pd.read_csv(path)
    print("Selected items:", len(df))
    global_stats_from_Rfmt(df)
    print(separator())

    df = select_relevant(df)
    print("Selected items:", len(df))
    global_stats_from_Rfmt(df)

def remove_distinct_options_test():
    
    df = pd.read_csv(LABELS)
    df = select_relevant(df)
    print("Selected items:", len(df))


    fields = R3_CORE_FIELDS.copy()
    fields.remove("distinct-options")
    global_stats_from_Rfmt(df, fields)



def compute_discarded():
    df = load_r3_merged_reviews_red(mode = "discard")
    full_df = pd.read_csv(SOLVED_PATH_R3)

    all_exercises = set(full_df["exercise"].unique())
    selected_exc = set(df["exercise"].values)

    discarded = all_exercises.difference(selected_exc)
    save_list(discarded, DISCARD_LIST)
    show_list(discarded)
    print("Count:",len(discarded))


def assign_random_order(df: pd.DataFrame):
    df["order"] = np.random.rand(len(df))
    df.sort_values(by=["order"], inplace=True)
    del df["order"]

def prepare_criteria(output_filename : str, 
                        src_crit_num, dst_crit_num, 
                        add_auto = False, 
                        decimate = 1, randomize_order = False):
    
    df = pd.read_csv(LABELS)
    new_df = df[["questionID", f"criteria {src_crit_num}"]].copy()
    new_df.rename(columns={f"criteria {src_crit_num}":f"criteria {dst_crit_num}"},
                    inplace=True)
    if randomize_order:
        new_df["order"] = np.random.rand(len(new_df))
        new_df.sort_values(by=[f"criteria {dst_crit_num}", "order"], inplace=True)

    if f"criteria {dst_crit_num}" in new_df:
        if add_auto:
            new_df[f"auto {dst_crit_num}"] = [None] * len(new_df)
        output_path = os.path.expanduser(output_filename)
        if randomize_order:
            del new_df["order"]
            pass
            #new_df.drop("order", axis=1)
        new_df.to_csv(output_path)
    else:
        print("Error: columns:", list(new_df.columns))



def prepare_subcriteria(output_filename : str, 
                        src_crit_num, dst_crit_num, 
                        add_auto = False, 
                        decimate = 1, randomize_order = False):
    
    df = pd.read_csv(LABELS)
    new_df = df[["questionID", f"criteria {src_crit_num}"]].copy()

    encoding = {1: (2,0), 
                2: (0,1),
                3: ('x','y'),
                4: (0,0)}
    

    output_criteria = [[],[]]
    for item in df[f"criteria {src_crit_num}"]:
        values = encoding[item]
        for i in range(len(values)):
            output_criteria[i].append(values[i])
    
    for i in range(len(output_criteria)):
        new_df[f"criteria {i+int(dst_crit_num)}"] = output_criteria[i]
    if add_auto:
        for i in range(len(output_criteria)):
            new_df[f"auto {i+int(dst_crit_num)}"] = [None] * len(new_df)

    if randomize_order:
        assign_random_order(new_df)
        pass
        #new_df.drop("order", axis=1)
    output_path = os.path.expanduser(output_filename)
    new_df.to_csv(output_path)




def check_values(merged_src, eval_src, key):
    """Check if an `evaluations.csv` dataframe has the same values as the merged dataframe for a given column

    Args:
        src_a (_type_): _description_
        src_b (_type_): _description_
        key (_type_): _description_
    """
    df1 = pd.read_csv(merged_src)
    df2 = pd.read_csv(eval_src)
    if len(df1) == len(df2):
        #OBs: criteria van de 1 a n; correct-answer... van de 0 a n-1,
        #No sabemos si tienen el mismo orden de índice (además, los nombres son distintos)

        test1 = dict()
        for id in df1.index.values:
            key = df1.at[id,"exercise"]
            test1[key] = df1.at[id,"correct-answer"]

        test2 = dict()
        for id in df2.index.values:
            key = inverse_qID(df2.at[id, "questionID"])
            test2[key] = reencode(df2.at[id,"criteria 7"])
    

        if set(test1.keys()) != set(test2.keys()):
            print("Key sets are different")

        diff = 0
        for key in test1.keys():
            if test1[key] != test2[key]:
                print(f"different ({key})", test1[key], test2[key])
                diff+=1

        print("Differences:", diff)
        print("Values:", len(test1.keys()))

        
        #result = list(df1["criteria 7"] == df2["correct-answer"])
        #print("Coincidences:", result.count(True))
    else:
        print("1: ", len(df1))
        print("2: ", len(df2))


def random_sample(in_filename, out_filename, number):
    df = pd.read_csv(in_filename)

    assign_random_order(df)
    new_df = df.head(number)

    new_df.to_csv(out_filename)



if __name__ == "__main__":

    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="subcommand")
    parser_ck = subparsers.add_parser("check", help="")
    parser_sm = subparsers.add_parser("sample", help="Extract a random sample from a dataframe")
    parser_sm.add_argument("input", help="Input filename (CSV).")
    parser_sm.add_argument("output", help="Output filename (CSV).")
    parser_sm.add_argument("number",type=int, help="number of items in the sample.")

    parser_pp = subparsers.add_parser("prepare", help="prepare criteria evaluations.file")
    parser_pp.add_argument("src", help="source criteria (number)")
    parser_pp.add_argument("dst", help="destination criteria (number)")
    parser_pp.add_argument("output", help="Output file path.")
    parser_pp.add_argument("-a", "--auto", action="store_true",
                           help="Add 'auto' column")
    parser_pp.add_argument("-s", "--subcriteria", action="store_true",
                           help="Prepare subcriteria, rather than criteria.")
    
    parser_gp = subparsers.add_parser("global", help="Calculate global performance")
    parser_gp.add_argument("path", help="path to evaluations.csv")


    args = parser.parse_args()
    #measure_Ramesh_et_al()
    #correct_mask_combinations()
    #simple_test(path)
    #remove_distinct_options_test()
    #compute_discarded()
    if args.subcommand == "check":
        check_values(SOLVED_PATH_R3, LABELS, "criteria 7")
    elif args.subcommand == "sample":
        random_sample(args.input, args.output, args.number)
    elif args.subcommand == "prepare":
        if args.subcriteria:
            prepare_subcriteria(args.output, args.src, args.dst,
                add_auto=args.auto,
                randomize_order=False)
        else:
            prepare_criteria(args.output, args.src, args.dst,
                add_auto=args.auto,
                randomize_order=False)
    
    elif args.subcommand == "global":
        simple_test(args.path)
