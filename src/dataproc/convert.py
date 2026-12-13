"""

Convert data files.

Initially intented to transform labels from the Labeler platform into Ramesh et al.'s gold_labels.

"""
import argparse
import pandas as pd

from dataproc.round3.basic import DATA_FILE_R3
# Convertir de stacked

DEFAULT_CODE = {
    "enough-info" : "criteria 6",
    "correct-answer": "criteria 7",
    "distinct-options": "criteria 8",
    "obviously-wrong": "criteria 9",
    "code-correctness": "criteria 10",
    "difficulty": "criteria 11"
}

TEST_DATA = "data/round3/merged/merge-resolve-20260506.csv"


def extract_columns(df : pd.DataFrame, code : dict, retype=False):
    data_columns = list(code.keys())
    df = df[["exercise"] + data_columns]

    #las gold_labels comienzan a partir de 1
    for col in data_columns:
        if retype:
            df[col] = df[col].astype(int) + 1
        else:
            df[col] = df[col] + 1


    code["exercise"] = "questionID"

    df.rename(columns=code, inplace=True)
    df["questionID"] = df["questionID"].apply(lambda x: x[:-len(".json")])
    df.set_index("questionID",inplace=True)
    return df

def extract_user_to_gold_labels(datafile_path : str, output_path: str,
                                username : str, 
                                code : dict  = DEFAULT_CODE):
    #code
    df = pd.read_csv(datafile_path)
    user_df = df[df["username"] == username]

    user_df = extract_columns(user_df, code)

    

    user_df.to_csv(output_path)


def check_data(df: pd.DataFrame):

    data_columns = list(DEFAULT_CODE.keys())
    #print(df)
    #for col in columns:
    #    values = df[col].values
        
    #data_columns = list(code.keys())
    df = df[["exercise"] +data_columns]

    #las gold_labels comienzan a partir de 1
    col = data_columns[0]
    
    df[col] = df[col].astype(int) + 1

    code = DEFAULT_CODE.copy()
    code["exercise"] = "questionID"

    df.rename(columns=code, inplace=True)
    df["questionID"] = df["questionID"].apply(lambda x: x[:-len(".json")])
    df.set_index("questionID",inplace=True)



def extract_average_to_gold_labels(merged_path : str, output_path: str, code : dict = DEFAULT_CODE):
    df = pd.read_csv(merged_path) #TODO: load grouped data.
    
    out_df = extract_columns(df.copy(), code,retype=True)

    out_df.to_csv(output_path)








if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    subparsers = parser.add_subparsers(dest="subcommand")
    parser_us = subparsers.add_parser("user", help="Extract a specific user")
    parser_us.add_argument("-s","--source", default=DATA_FILE_R3, help="source data file path (.csv)")
    parser_us.add_argument("username", help="Username whose data will be extracted.")
    parser_us.add_argument("output", help="Output file path (.csv)")

    parser_mg = subparsers.add_parser("merged", help="Data and procedure checks")
    parser_mg.add_argument("-s","--source", default=TEST_DATA, help="source data file path (.csv)")
    parser_mg.add_argument("output", help="Output file path (.csv)")

    args = parser.parse_args()
    if args.subcommand == "user":
        extract_user_to_gold_labels(args.source, args.output, args.username)
    elif args.subcommand == "merged":
        extract_average_to_gold_labels(args.source, args.output)


    pass
