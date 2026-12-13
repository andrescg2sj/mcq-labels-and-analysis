"""

This module manages agreements between reviews.

"""

import os
from dataproc.groupstats import group_table
from dataproc.quant.sources import CHECKBOX_IDS


import pandas as pd



def agreed(exercise_df, property : str):
    values = exercise_df[property].unique()
    return len(values) == 1


def disparity_table(df, properties=CHECKBOX_IDS):
    """
    Creates a dataframe that for each exercise (index) and checkbox ids (columns) tells 
    whether there is full agreement (True) or not (False)   
    """
    disp_df = pd.DataFrame(index=df['exercise'].unique(), columns= properties)
    disp_df.index.name = "exercise"
    for exercise in df['exercise'].unique():
        exercise_df = df[df['exercise'] == exercise]
        #agree_count = count_agreed_items(exercise_df, CHECKBOX_IDS)
        for cbx in properties:
            disp_df.at[exercise, cbx] = agreed(exercise_df, cbx)
    return disp_df


def list_disagreed(df, property):

    disp_df = disparity_table(df)
    count = 0
    print("# property:", property)


    for exercise in disp_df.index:
        #exercise_df = disp_df[disp_df['exercise'] == exercise]
        if disp_df.at[exercise, property] == False:
            print(exercise)
            count += 1
    print("# disparities:", count)


def count_agreed_items(exercise_df, properties : list[str]):
    """
    Count how many items agree on the properties.
    """
    counts = {}
    for prop in properties:
        if agreed(exercise_df, prop):
            counts[prop] = 1
        else:
            counts[prop] = 0
    return sum([counts[key] for key in counts])


def get_agreed_exercises(df, properties):
    """
    Get exercises where all users agree on the properties.
    """
    agreed_exercises = []
    for exercise in df['exercise'].unique():
        exercise_df = df[df['exercise'] == exercise]
        if all(exercise_df[prop].nunique() == 1 for prop in properties):
            agreed_exercises.append(exercise)
    return agreed_exercises


def get_agreed_data(df, properties, exercises=None):
    """
    Get a DataFrame with exercises where all users agree on the properties.
    """
    agreed_data = []
    if exercises is None:
        exercises = get_agreed_exercises(df, properties)
    for exercise in exercises:
        exercise_df = df[df['exercise'] == exercise]
        if all(exercise_df[prop].nunique() == 1 for prop in properties):
            row = [exercise] + [exercise_df[prop].iloc[0] for prop in properties]
            agreed_data.append(row)
    return pd.DataFrame(agreed_data, columns=['exercise'] + properties)


def  build_agreed_table(data_path, out_filename="out/agreed_exercises.csv"):
    """
    Build a table of exercises where all users agree on the properties.
    """
    df = pd.read_csv(data_path)
    properties = df.columns.tolist()
    properties.remove('username')
    properties.remove('exercise')

    agreed_df = get_agreed_data(df, properties)

    # Save to CSV
    agreed_df.to_csv(out_filename, index=False)
    print(f"Agreed exercises saved to {out_filename}")


def count_agreed_reviews(df : pd.DataFrame, username_A, username_B, parameters=CHECKBOX_IDS):

    common_exercises = get_common_exercises(df, username_A, username_B)

    agreed_count = 0
    reviewed_count = 0
    for exercise in common_exercises:
        exercise_df = df[df['exercise'] == exercise]
        agreed_count += count_agreed_items(exercise_df, parameters)
        reviewed_count += len(parameters)

    return agreed_count, reviewed_count


def agreement_table(parameters= CHECKBOX_IDS, output_filename=None,common_filename=None):

    df = pd.read_csv("out/full-anonimized.csv")  # Load the full anonymized DataFrame

    usernames = df['username'].unique()

    agreement_matrix = pd.DataFrame(index=usernames, columns=usernames, dtype=int)
    common_matrix = pd.DataFrame(index=usernames, columns=usernames, dtype=int)

    for i, user_A in enumerate(usernames):
        for j, user_B in enumerate(usernames):
            agreed_count, reviewed_count = count_agreed_reviews(df, user_A, user_B,parameters=parameters)
            agreement_matrix.at[user_A, user_B] = agreed_count / reviewed_count if reviewed_count > 0 else 0
            common_matrix.at[user_A, user_B] = reviewed_count / len(parameters) if len(parameters) > 0 else 0

    usernames.sort()
    agreement_matrix = agreement_matrix.reindex(index=usernames, columns=usernames)
    common_matrix = common_matrix.reindex(index=usernames, columns=usernames)

    print("Common matrix:")
    print(common_matrix)
    print("Agreement matrix:")
    print(agreement_matrix)
    if common_filename is not None:
       common_matrix.to_csv(os.path.join("out", common_filename))
    if output_filename is not None:
        agreement_matrix.to_csv(os.path.join("out", output_filename))
    return agreement_matrix


def compare(df, users=None, filename="out/compare.csv"):

    if users is None:
        users = df['username'].unique()

    properties = df.columns.tolist()
    properties.remove('username')
    properties.remove('exercise')

    exercises = df['exercise'].unique()

    #users_present = [[False]*len(exercises)] * len(users)
    users_present = dict()
    for user in users:
        users_present[user] = [0]*len(exercises)

    properties_equal = dict()
    for prop in properties:
        properties_equal[prop] = [0]*len(exercises)


    for i, exercise in enumerate(exercises):
        # assign user to the content of username column at row exercise in df
        exercise_df = df[df['exercise'] == exercise]
        for user in users:
            if user in exercise_df['username'].values:
                users_present[user][i] = 1
            else:
                users_present[user][i] = 0

        for prop in properties:
            # check if all values in the column prop for the exercise are equal
            values = exercise_df[prop].unique()
            if len(values) == 1:
                properties_equal[prop][i] = 1
            else:
                properties_equal[prop][i] = 0

        pass

    df2 = pd.DataFrame(properties_equal | users_present, index=exercises)
    df2.to_csv(filename)

    pass


def get_common_exercises(df : pd.DataFrame, username_A, username_B):
    """
    Get common exercises between two users.
    """
    exercises_A = set(df[df['username'] == username_A]['exercise'])
    exercises_B = set(df[df['username'] == username_B]['exercise'])

    common_exercises = exercises_A.intersection(exercises_B)

    #print(f"Common exercises between {username_A} and {username_B}: {len(common_exercises)}")
    return common_exercises


def disparity(df, filename=None):
    """
    Return a dictionary that maps checkbox ids to disparity ratio (coincidences/total).
    """
    #disp_df = disparity_table(df)
    grp_df = group_table(df)

    #Summary
    disp_dict ={}
    #print("property coincidences agreed_true total disparity")

    keys = ["coincidences","agreed_true", "total","disparity"]
    data = dict([(key, []) for key in keys])
    data["checkbox-id"] = CHECKBOX_IDS

    for cbx in CHECKBOX_IDS:

        values = list(grp_df[cbx].values)
        agreed_true = values.count("T")
        data["agreed_true"].append(agreed_true)
        agreed_false = values.count("F")
        total = len(values)
        data["total"].append(total)
        coincidence = agreed_true+ agreed_false
        data["coincidences"].append(coincidence)
        disp = 1- coincidence / total
        data["disparity"].append(disp)
        disp_dict[cbx] = disp
        #print(f"{cbx} {coincidence} {agreed_true} {len(values)} {disp:.3f}")

    analysis_df = pd.DataFrame(data)
    analysis_df.set_index([pd.Index(CHECKBOX_IDS), "checkbox-id"])
    print(analysis_df)
    if filename is not None:
        analysis_df.to_csv(filename)

    return disp_dict