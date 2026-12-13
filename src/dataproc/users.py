import random
from dataproc.quant.sources import ANONYMIZED_DATA_R2
import argparse

import pandas as pd

from dataproc.utils import reverse_map


def encode(df : pd.DataFrame, user_map : dict):
    """Count number of unique usernames, and create a new dataframe where each username
    is substituted by a number within that range.
    Numbers are mapped to usernames randomly."""

    # Replace usernames with numbers
    df2 = df.copy()
    df2['username'] = df2['username'].map(user_map)
    return df2


def create_usermap(unique_users: list[str], randomize = False):
    usernames = unique_users.copy()
    if randomize:
        random.shuffle(usernames)  # Shuffle to randomize the mapping
    return {user: f"user{i}" for i, user in enumerate(usernames,1)}


def anonymize(df : pd.DataFrame, user_map : dict = None, randomize=False):
    """
    Anonymize user identifiers in the DataFrame.

    Parameters:
    - df: DataFrame with a 'username' column.

    Returns:
    - df2: DataFrame with anonymized 'username' column.
    - user_map: Dictionary mapping original usernames to anonymized identifiers.
    - randomize: randomize user map (Used only if user_map is None).
    """
    if user_map is None:
        unique_users = list(df['username'].unique())
        user_map = create_usermap(unique_users, randomize=randomize)
    df2 = encode(df, user_map)
    return df2, user_map




def load_user_map(filename):
    user_map = dict()
    with open(filename, "rt") as file_in:
        for line in file_in:
            line = line.strip()
            tokens = line.split(",")
            
            username = tokens[0]
            pseudonym = tokens[1]
            user_map[username] = pseudonym
    return user_map




def anonymize_df_with_map(input_filename, output_filename, in_user_map_filename):
    df = pd.read_csv(input_filename)
    user_map = load_user_map(in_user_map_filename)
    df2,_ = anonymize(df, user_map)
    df2.to_csv(output_filename, index=False)

def anonymize_df(input_filename, output_filename,  out_user_map_filename = None, randomize = False):
    df = pd.read_csv(input_filename)
    df2,user_map = anonymize(df, user_map, randomize=randomize)
    if out_user_map_filename is not None:
        with open(out_user_map_filename, "wt") as file_out:
            for user in user_map.keys():
                print(user+","+ user_map[user], file=file_out)
    df2.to_csv(output_filename, index=False)



def extract_user_map(df : pd.DataFrame, anomimized_df : pd.DataFrame):
    """
    Extract the user map from the DataFrame.

    Parameters:
    - df: DataFrame with a 'username' column.

    Returns:
    - user_map: Dictionary mapping original usernames to anonymized identifiers.
    """
    user_map = {}
    for row, a_row in zip(df.itertuples(), anomimized_df.itertuples()):
        if row.exercise != a_row.exercise:
            # Exercises do not match, cannot extract user map
            return None
        original_username = row.username
        anonymized_username = a_row.username
        if original_username not in user_map:
            user_map[original_username] = anonymized_username
        else:
            if user_map[original_username] != anonymized_username:
                # Inconsistent mapping found
                return None
    return user_map


def de_anonimize(anonimized_df : pd.DataFrame, user_map : dict):
    """
    De-anonymize user identifiers in the DataFrame.

    Parameters:
    - anonimized_df: DataFrame with an anonymized 'username' column.
    - user_map: Dictionary mapping original usernames to anonymized identifiers.

    Returns:
    - df2: DataFrame with de-anonymized 'username' column.
    """
    
    rev_map = reverse_map(user_map)
    df2 = encode(anonimized_df, reverse_map)
    return df2


if __name__ == "__main__":

    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="subcommand")
    parser_an = subparsers.add_parser("anonimize", help="Anonimize a .csv file with a 'username' column.")
    parser_an.add_argument("input", help="Input file path")   
    parser_an.add_argument("output", help="Output file path")
    parser_an.add_argument("-m", "--map", help="User map file path to be loaded.")
    parser_an.add_argument("-w", "--write", help="File path to write user map to.")



    args = parser.parse_args()

    if args.subcommand == "anonimize":
        if args.map is None:
            anonymize_df(args.input, args.output, args.write)
        else:
            anonymize_df_with_map(args.input, args.output, args.map)

        pass
