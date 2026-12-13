import krippendorff
import numpy as np

import pandas as pd

def int_vector(vector):
    return [(np.nan if np.isnan(x) else int(x)) for x in vector]


#def transpose(table):
#    first_row = table[0]
#    return [[row[i] for row in table] for i in range(len(first_row))]



def get_reliability_data(df: pd.DataFrame, item, vertical = True):
    """This function transforms a dataframe that contains the columns 'exercise', item, and 'username'.
    Each row contains a rating of an 'item' by an user (username) for a given exercise.    

    Args:
        df (pd.DataFrame): _description_
        item (_type_): _description_
        horizontal (bool, optional): _description_. Defaults to True.

    Returns:
        list[list]: A matrix
            if vertical == False, each row represents a rater.
    """
    assert "username" in df.columns, "No username column"
    users = df["username"].unique()
    #print("users:", users)
    selected_df = df[["exercise",item,"username"]]
    #print(selected_df)
    pivoted_df = selected_df.pivot(index="exercise",columns="username", values=item)
    if vertical:
        #FIXME: comprobar qué es lo que devuelve 'iterrows()'
        vertical_table = [int_vector(row) for row in pivoted_df.iterrows()]
        return vertical_table
    else:
        #return [[(np.nan if np.isnan(x) else int(x)) for x in pivoted_df[username].values] for username in users]
        return [int_vector(pivoted_df[username].values) for username in users]
        #return transpose(vertical_table)
    


def calculate_krippendorff_for_item(df : pd.DataFrame, item):
    """_summary_

    Args:
        df (pd.DataFrame): _description_
        item (_type_): _description_

    Returns:
        _type_: _description_
    """
    ##############
    ## IMPORTANT: The author of the library asks to cite Fast Krippendorf (See: https://github.com/pln-fing-udelar/fast-krippendorff)
    ##############
    reliability_data = get_reliability_data(df, item, vertical = False)

    nominal_alpha = krippendorff.alpha(reliability_data=reliability_data, level_of_measurement="nominal")
    #print(f"{item}: Krippendorff's alpha for nominal metric: ",nominal_alpha)
    
    interval_alpha = krippendorff.alpha(reliability_data=reliability_data)
    #print(f"{item}: Krippendorff's alpha for interval metric: ", interval_alpha)
    return nominal_alpha, interval_alpha


