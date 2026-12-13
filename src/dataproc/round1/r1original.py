
import pandas as pd

from dataproc.quant.sources import CHECKBOX_IDS

R1_CHECKBOX_IDS = CHECKBOX_IDS[:-1] 

#Not included
ROUND1_PATH = "round1-stats.ods"

def show_data_summary(data):
    print("Data Summary:")
    print(data.describe(include='all'))

    for item in CHECKBOX_IDS:
        if item in data.columns:
            print(f"\nValue counts for '{item}':")
            print(data[item].value_counts(dropna=False))
            print("Sum:", data[item].sum())
        else:
            print(f"\nColumn '{item}' not found in data.")


def calc_r1_exercise_scores(data: pd.DataFrame):
    # Example derived variable: total score as sum of CHECKBOX_IDS
    for item in R1_CHECKBOX_IDS:
        if item not in data.columns:
            print(f"Column '{item}' not found in data. Cannot compute derived variables.")
            return None


    data['brute_sum'] = data[R1_CHECKBOX_IDS].sum(axis=1) 
    sums = data['brute_sum'].values
    users = data['users'].values
    score = [s/u if u > 0 else 0 for s, u in zip(sums, users)]
    print("calculated values:", len(score))
    data['total_score'] = score

    print("\nDerived variable 'total_score' added.")
    print(data[['total_score'] + R1_CHECKBOX_IDS].head())
    return data

if __name__ == "__main__":

    #test_load_data()
    data = pd.read_excel(ROUND1_PATH)
    show_data_summary(data)

    #print()