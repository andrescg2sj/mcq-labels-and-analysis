import csv
import pandas as pd

def zero_matrix(size):
    rows = [([0]*size) for i in range(size)]
    return rows




def get_users_for_exercise_in_dist(distribution: dict, exercise : str):
    """_summary_

    Args:
        distribution (dict): {user : [exercise1, ...], ...}
        exercise (str): _description_
    """
    return [user for user, exercises in distribution.items() if exercise in exercises]


def get_exercise_distribution(df: pd.DataFrame):

    distribution = dict()
    for username in df["username"].unique():
        user_df = df[df["username"] == username]
        exercises = user_df["exercise"].unique()
        distribution[username] = exercises
    return distribution



def get_users_for_exercise_in_df(df : pd.DataFrame, exercise : str):
    """
    Find out which users reviewed a given exercise

    Arguments:
        df: stacked dataframe    
        exercise: 
    """
    reviews_df = df[df['exercise'] == exercise]
    
    #print("columns:", reviews_df.columns)
    return reviews_df["username"].values

def reviewed_matrix(df, users):
    matrix = zero_matrix(len(users))

    for exercise in list(df["exercise"].unique()):


        ex_users =get_users_for_exercise_in_df(df, exercise)

        if len(ex_users) == 2:
            i = users.index(ex_users[0])
            j = users.index(ex_users[1])
            matrix[i][j] += 1
            matrix[j][i] += 1
        elif len(ex_users) == 1:
            i = users.index(ex_users[0])
            matrix[i][i] += 1
    return matrix


def diff_exercise_matrix(grp_df, distribution: dict, users : list[str] = None, fields : list[str] = None):
    """
    Builds a matrix that counts the differences in exercisses between each pair of users

    Obs: each row (and column) adds up to the total number of exercises 
    reviewed by each user. That means that the values in the main diagonal
    count the exercises that each user has reviewed but nobody else has.

    :param df: Description
    :param grp_df: Description
    """
    if users is None:
        users = list(distribution.keys())

    matrix = zero_matrix(len(users))
    for exercise in list(grp_df.index.values):

        ex_users = get_users_for_exercise_in_dist(distribution, exercise)

        if fields is None:
            row = grp_df.loc[exercise,:].values.tolist()
        else:
            row = grp_df.loc[exercise,fields].values.tolist()

        differences = row.count("D")

        if differences > 0 and len(ex_users) == 2:
            i = users.index(ex_users[0])
            j = users.index(ex_users[1])
            matrix[i][j] += 1
            matrix[j][i] += 1
    return matrix


def diff_indicator_matrix(grp_df, distribution, users : list[str] = None , fields : list[str] = None):

    if users is None:
        users = list(distribution.keys())
    matrix = zero_matrix(len(users))
    for exercise in list(grp_df.index.values):


        if fields is None:
            row = grp_df.loc[exercise,:].values.tolist()
        else:
            row = grp_df.loc[exercise,fields].values.tolist()
        differences = row.count("D")
        
        ex_users = get_users_for_exercise_in_dist(distribution, exercise)

        if len(ex_users) == 2:
            i = users.index(ex_users[0])
            j = users.index(ex_users[1])
            matrix[i][j] += differences
            matrix[j][i] += differences
        elif len(ex_users) == 1:
            i = users.index(ex_users[0])
            matrix[i][i] += differences #should not happen...
    return matrix

def str_row(row, decimals = 3):
    texts = []
    for item in row:
        if type(item) == float:
            texts.append(f"{item:.{decimals}f}")
        else:
            texts.append(str(item))
    return texts


def print_matrix(matrix, titles = None, adjust = True):
    sums = [sum(row) for row in matrix]

    if adjust:
        matrix = [str_row(r) for r in matrix]
        sizes = [max([len(row[i]) for row in matrix]) for i  in range(len(matrix[0]))]

    
    if titles is  None:
        first_column = ["" for _ in matrix]
    else:
        title_size = max([len(t) for t in titles])
        first_column = [title.ljust(title_size+1,' ') for title in titles]

    for title, row_sum, row in zip(first_column,sums, matrix):
        if adjust:
            jrow = [item.rjust(size) for item ,size in zip(row,sizes)]
            print(f"{title}[{",".join(jrow)}] -> ", row_sum)
        else:
            print(f"{title}{row} -> {row_sum}")


def write_csv(filename, matrix):
    with open(filename, "wt") as file_out:
        csvwriter = csv.writer(file_out)
        for row in matrix:
            csvwriter.writerow(row)


def df_to_matrix(exercise, exercise_df, field_id):
    print("here")
    print(len(exercise_df["username"].unique()))
    for user in exercise_df["username"].unique():
        print(user)
        user_df = exercise_df[exercise_df["username"] == user]
        assert len(user_df) == 1

        value = user_df[field_id].values[0]
        comments = user_df["comments"].values[0]

        row = [exercise, value, comments, user]


def transpose(vectors):
    t = []
    for i in range(len(vectors[0])):
        row = [v[i] for v in vectors]
        t.append(row)
    return t


        #TODO
