

import pandas as pd
import io
import os


from dataproc.round3.basic import PARTIAL_USERS
from dataproc.round3.config import EXC_PREFIX, R3_FIELD_IDS

# Define names for the new columns
VAL_COL_NAME = 'Measurement'
ATTR_COL_NAME = 'Attribute'


RP_HEADING = os.path.join(EXC_PREFIX, "result-")


TABLE_PATH_PATTERN = os.path.expanduser("~/Documentos/Doctorado/Datos2026/round3/solve/{username}/order-{username}.csv")



def reshape_to_stacked(table_path, id_vars, value_vars):
    """
    Reshapes a CSV from wide (register) to long (stacked) format.
    
    :param csv_data: String or file path of the CSV
    :param id_vars: Columns to keep as identifiers (e.g., 'ID', 'Name')
    :param value_vars: Columns to unpivot (e.g., 'Jan', 'Feb', 'Mar')
    """
    # 1. Load the data
    #df = pd.read_csv(io.StringIO(csv_data))
    df = pd.read_csv(table_path)
    
    # 2. Filter for only the accepted columns
    accepted_columns = id_vars + value_vars
    # We only keep columns that actually exist in the CSV to avoid errors
    existing_columns = [col for col in accepted_columns if col in df.columns]
    df_filtered = df[existing_columns]
    

    # 4. Reshape using melt
    # id_vars: columns that stay put
    # value_vars: columns that get "stacked"
    stacked_df = pd.melt(
        df_filtered, 
        id_vars=[col for col in id_vars if col in df_filtered.columns],
        value_vars=[col for col in value_vars if col in df_filtered.columns],
        var_name=VAL_COL_NAME, 
        value_name=ATTR_COL_NAME
    )
    
    # 5. Remove Missing Values
    # subset=[val_col_name] ensures we only drop rows where the measurement is missing,
    # keeping rows where the ID might be known but the value isn't.
    stacked_df_cleaned = stacked_df.dropna(subset=[ATTR_COL_NAME])

    #return stacked_df
    return stacked_df_cleaned

def create_integrated_invertviews_df():
    """
    Aggregates all interviews data and generates a full stacked frame.
    """
    # Define your "Accepted" columns
    ids = ['exercise',"type"]
    #metrics = ['Height', 'Weight']
    metrics = R3_FIELD_IDS 


    dataframes = []

    for user in PARTIAL_USERS:

        path = TABLE_PATH_PATTERN.format(username=user)
        result = reshape_to_stacked(path, ids, metrics)
        print("Username:", user)
        print("lines:", len(result))
        #print(result["exercise"].values)
        result['exercise'] = result['exercise'].apply(lambda x: RP_HEADING + x)
        result["username"] = [user] * len(result)
        dataframes.append(result)
        #print("### Stacked Table ###")
        #print(result)

    #See: https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.concat.html
    return pd.concat(dataframes, ignore_index=True)

def analyize_full_frame(full):
    #Next step: check coincidences.
    # ¿does the measure match for a given exercise and rubric item?

    for exercise in full["exercise"].unique():
        sub = full[full["exercise"] == exercise]
        users = sub["username"].unique()
        #print(f"{exercise}: users:{len(users)} items:{len(sub)}")
        match = 0
        conflicts = 0
        if len(users) == 2:
            print()
            print(sub)
            for item in R3_FIELD_IDS:
                if item in sub:
                    values = sub[item].unique().values
                    if len(values > 1):
                        print(f"  conflict: {item}:", values)
                        conflicts +=1
                    else:
                        match +=1

    print("matches:", match)
    print("conflict:", conflicts)




if __name__ == "__main__":

    full = create_integrated_invertviews_df()
    full.to_csv("out/round3/full-stacked-interviews.csv")
    #analyize_full_frame(full)

