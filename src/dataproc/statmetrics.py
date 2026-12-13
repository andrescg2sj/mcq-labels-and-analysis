import pandas as pd

from dataproc.quant.sources import ALL_USERS_R2, CHECKBOX_IDS
from dataproc.round3.config import R3_FIELD_IDS


def average_bools(exercise_df : pd.DataFrame, property : str):
    values = list(exercise_df[property].values)
    trues = values.count(True)
    return trues / len(values)


def count_users_per_exercise(df, save=False):
    userc_df  = pd.DataFrame(columns=ALL_USERS_R2, index=df['exercise'].unique())
    # for each exercise, count how many times each user has labeled it
    for exercise in df['exercise'].unique():
        exercise_df = df[df['exercise'] == exercise]
        counts = exercise_df['username'].value_counts()
        for user in ALL_USERS_R2:
            if user in counts:
                userc_df.at[exercise, user] = counts[user]
            else:
                userc_df.at[exercise, user] = 0

    print("--counts--")
    #print(userc_df)
    if save:
        userc_df.to_csv("out/user_counts.csv")
    return userc_df


def count_exercises_per_user_count(user_count_df):
    """
    Classify exercises based on the number of users who have labeled them.

    Parameters:
    - user_count_df: DataFrame where rows are exercises and columns are users, with counts of labels (see count_users_per_exercise()).

    returns: a lists of lists, that contains, in each position `n`, the list of exercises 
    reviewed by n users.
    """
    counts = user_count_df.sum(axis=1)
    #print("--counts--")
    #print(counts)

    num_users = len(user_count_df.columns)

    exercises_by_user_count = []
    for user_count in range(num_users):
        exercises = counts[counts == user_count].index.tolist()
        num_exercises = len(exercises)
        exercises_by_user_count.append(exercises)

        if num_exercises > 0:
            print(f"Exercises labeled by {user_count} users: {num_exercises}")

    return exercises_by_user_count


def count_exercises(df, save=False):
    """
    Count how many exercises each user has labeled.
    """
    counts = df['username'].value_counts()
    print("--counts--")
    print(counts)
    if save:
        counts.to_csv("out/user_exercise_counts.csv")


def average_table(df, fields : list[str]):
    """
    Creates a dataframe that for each exercise (index) and checkbox ids (columns) tells 
    the "average value". 
    0.0: all users marked False
    1.0: all users marked true    
    """
    disp_df = pd.DataFrame(index=df['exercise'].unique(), columns= fields)
    disp_df.index.name = "exercise"
    for exercise in df['exercise'].unique():
        exercise_df = df[df['exercise'] == exercise]
        #agree_count = count_agreed_items(exercise_df, CHECKBOX_IDS)
        for cbx in fields:
            disp_df.at[exercise, cbx] = average_bools(exercise_df, cbx)
    return disp_df



def show_disparities(grp_df : pd.DataFrame, fields: list[str], show_stats, show_list):
    if show_stats:
        for cbx in fields:
            items = list(grp_df[cbx].values)
            differences = items.count("D")
            percent = differences / len(grp_df)*100
            if show_stats:
                print(cbx,":", items.count("D"), "({:.2f}%)".format(percent))


    diff_fields = count_disparities(grp_df, fields=fields)

    diff_exercises = set([exercise for exercise, _ in diff_fields])
    print("Exercises:", len(grp_df.index.values))
    print("Exercises with differences:", len(diff_exercises))
    print("Number of differences:", len(diff_fields))


    if show_list:
        for exercise in diff_exercises:
            print(exercise)
    return diff_exercises



def _old_count_disparities(grp_df : pd.DataFrame, fields: list[str]):

    diff_exercises = []
    acc_differences = 0

    for exercise in list(grp_df.index.values):
        row = grp_df.loc[exercise,:].values.tolist()


        differences = row.count("D")
        if differences > 0:
            acc_differences += differences
            #diff_exercises += 1
            diff_exercises.append(exercise)


    return diff_exercises, acc_differences    
    

#TODO: this method is probably redundant, see `show_disparities()`.
# A better approach may be creating a "DisparityStats" class.
def count_disparities(grp_df : pd.DataFrame, fields: list[str]):

    diff_fields = []

    for exercise in list(grp_df.index.values):
        row = grp_df.loc[exercise,:]


        for field in fields:
            if row[field] == "D":
                diff_fields.append((exercise,field))


    return diff_fields



#TODO: compare with previous functions. Are there duplicates?
def count_differences_by_indicator(grp_df : pd.DataFrame, fields : list[str]):
    """
    Docstring for count_differences_by_indicator

    Args:    
    - grp_df: grouped dataframe
    :param fields: Description
    :type fields: list[str]
    """
    differences = {}
    for field in fields:

        differences[field] = list(grp_df[field] == "D").count(True)
        #differences[field] = grp_df[field].value_counts()
    return differences

