
#revisar con los indicadores 2 y 3 (es decir:  distractor-valid, wrong-proposed)
import pandas as pd
from dataproc.agreements import get_agreed_exercises
from dataproc.quant.sources import ANONYMIZED_DATA_R2, CHECKBOX_IDS
from dataproc.statistics import group_exercises_per_user_count_impl2   


def count_valid_exercises():
    df = pd.read_csv(ANONYMIZED_DATA_R2)

    #Obs. each row is a reviewer's evaluation
    # So, first we need a criterion to choose an exercise if the reviwers disagree. 

    
def get_specific_indices():
    #pass
    df = pd.read_csv(ANONYMIZED_DATA_R2)
    all_exercises = set(set(df['exercise'].tolist()))
    print("Total exercises:", len(all_exercises))

    epc = group_exercises_per_user_count_impl2(df)
    for k, v in epc.items():
        print(f"Number of exercises with {k} reviews: {len(v)}")

    parameters = ['distractor-valid', 'wrong-proposed']
    assert set(parameters).issubset(set(CHECKBOX_IDS)), "unknown parameters"     
    agreed_exercises = get_agreed_exercises(df, parameters)

    print("Exercises where parameters ", parameters, " are agreed:", len(agreed_exercises))
    #for item in agreed_exercises:
    #    print(item)

    #get those exercises where the agreed value is false
    false_df = df[df['exercise'].isin(agreed_exercises) & (df['distractor-valid'] == False) & (df['wrong-proposed'] == False)]
    false_exercises = set(false_df['exercise'].tolist())
    print("Exercises where the agreed value is false for both parameters:", len(false_exercises))
    
    print("percentage:", len(false_exercises)/len(agreed_exercises)*100)

    epc = group_exercises_per_user_count_impl2(false_df)
    for k, v in epc.items():
        print(f"Number of exercises with {k} reviews: {len(v)}")

if __name__ == "__main__":
    #count_valid_exercises()
    get_specific_indices()