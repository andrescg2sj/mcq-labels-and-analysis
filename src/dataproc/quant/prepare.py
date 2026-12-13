
import os
import sys
import numpy as np
import pandas as pd
from scipy import stats

#import anonomized data path
from dataproc.round1.r1original import R1_CHECKBOX_IDS, calc_r1_exercise_scores
from dataproc.quant.sources import ANONYMIZED_DATA_R2
from dataproc.quant.sources import CHECKBOX_IDS
from dataproc.utils import get_timestamp

N = 43

WORKING_FOLDER = "out/quant"

def prepare_data(r1parameters=False, selected_exercises=None):
    # load anonimized data 
    anonimized_data = pd.read_csv(ANONYMIZED_DATA_R2)

    # extract sample of N exercises from anonimized data
    # get list of all exercises
    all_exercises = anonimized_data['exercise'].unique()

    # - from all exercises, randomly select N exercises
    if selected_exercises is None:
        selected_exercises = np.random.choice(all_exercises, size=N, replace=False)

    sample = anonimized_data[anonimized_data['exercise'].isin(selected_exercises)]

    # calculate proxy variables
    # add a new variable, 'score', with is the sum of CHECKBOX_IDS columns
    parameters = R1_CHECKBOX_IDS if r1parameters else CHECKBOX_IDS
    sample['user_score'] = sample[parameters].sum(axis=1)


    return sample

def calc_exercise_scores(sample):
    print("Calculating exercise scores...")
    print("sample size:", len(sample))
    # calculate exercise scores as the mean of user_score per exercise
    exercise_scores = sample.groupby('exercise')['user_score'].mean().reset_index()
    exercise_scores.rename(columns={'user_score': 'exercise_score'}, inplace=True)

    # merge back to sample
    sample = sample.merge(exercise_scores, on='exercise', how='left')
    print("final sample size:", len(sample[~sample['exercise_score'].isna()]))

    return sample

def calc_exercise_scores_impl2(sample):
    print("Calculating exercise scores (impl2)...")
    print("sample size:", len(sample))

    exercises = sample['exercise'].unique()
    scores = []
    for ex in exercises:
        ex_df = sample[sample['exercise'] == ex]
        mean_score = ex_df['user_score'].mean()
        scores.append((ex, mean_score))

    # create a DataFrame from the scores
    scores_df = pd.DataFrame(scores, columns=['exercise', 'exercise_score'])

    return scores_df


def save_data(r1parameters=False, selected_exercises=None):
    sample = prepare_data(r1parameters=r1parameters, selected_exercises=selected_exercises)
    df = calc_exercise_scores_impl2(sample)
    filename = os.path.join(WORKING_FOLDER, f"sample_data_{get_timestamp()}.csv")
    df.to_csv(filename, index=False)
    print(f"Sample data saved to '{filename}'")


def test_data(filename="sample_data_20250930-121456.csv"):
    
    
    #sample = prepare_data()

    sample = pd.read_csv(filename)

    r1_data = calc_r1_exercise_scores()

    assert len(r1_data) > 0, "R1 data is empty"
    assert len(sample) > 0, "Sample data is empty"
    N_R1 = len(r1_data)
    N_R2 = len(sample)
    assert N_R1 == N_R2, "Different number of scores (R1: %d, R2: %d)" % (N_R1, N_R2)

    r1_scores = r1_data['total_score'].values
    r2_scores = sample['exercise_score'].values

    result = stats.ttest_ind(r1_scores, r2_scores, equal_var=False)
    print("Statistical test result: statistic=%f, pvalue=%f" % (result.statistic, result.pvalue))


def boolean_to_numeric(df : pd.DataFrame, fields: list[str]):
    df2 = df.copy()

    for field in fields:
        df2[field] = df[field].apply(lambda x : np.int8(x))
    return df2 


if __name__ == "__main__":

    command = sys.argv[1] if len(sys.argv) > 1 else "test"
    if command == "save":
        save_data(True)
    elif command == "recalc":
        exercise_list = "sample_data_20250930-122810.csv"
        selected_exercises = pd.read_csv(os.path.join(WORKING_FOLDER, exercise_list))['exercise'].unique()
        save_data(True, selected_exercises=selected_exercises)
    elif command == "test":
        filename = sys.argv[2] if len(sys.argv) > 2 else "out/quant/sample_data_20250930-122810.csv"
        test_data(filename)
    