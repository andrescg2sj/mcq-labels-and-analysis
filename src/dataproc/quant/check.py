

import argparse
import os
import pandas as pd
from dataproc.quant.sources import ANONYMIZED_DATA_R2
from dataproc.quant.sources import ANONYMIZED_DATA_R2
from dataproc.round1.r1original import R1_CHECKBOX_IDS
from dataproc.users import anonymize_df, extract_user_map


def check_anonimization():
    df = pd.read_csv(ANONYMIZED_DATA_R2)
    a_df = pd.read_csv(ANONYMIZED_DATA_R2)

    user_map = extract_user_map(df, a_df)
    if user_map is None:
        print("No user map found")
    else:
        print("User map found:")
        print(len(user_map), "users")
        print(list(user_map.keys()))
        for original, anonymized in user_map.items():
            print(f"  {original} -> {anonymized}")


def accumulate_by_exercise(df: pd.DataFrame):

    data = dict([(field, []) for field in ['exercise', 'users'] + R1_CHECKBOX_IDS])
    

    for exercise, ex_df in df.groupby('exercise'):
        print(f"Exercise: {exercise}, {len(ex_df)} entries")
        #exercises.append(exercise)
        data['exercise'].append(exercise)

        for field in R1_CHECKBOX_IDS:
            value = ex_df[field].sum()
            data[field].append(value)
            #data[field].extend(ex_df[field].dropna().tolist())
        users = ex_df['username'].unique()
        print(" Users:", users)
        data['users'].append(len(users))

    new_df = pd.DataFrame(data)

    return new_df



if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument("command")
    parser.add_argument("-p","--path")
    parser.add_argument("-o","--output")
    

    args = parser.parse_args()

    if args.command == "anonim":
        check_anonimization()
    elif args.command == "accumulate":
        df = pd.read_csv(args.path)
        data = accumulate_by_exercise(df)
        data.to_csv(args.output, index=False)
