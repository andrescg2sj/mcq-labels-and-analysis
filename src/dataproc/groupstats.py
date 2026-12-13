from dataproc.quant.sources import CHECKBOX_IDS, DATA_WITH_COMMENTS


import pandas as pd


def encode_agreement(exercise_df, property : str):
    """
    'T': all True
    'F': all False
    'D': debated
    """
    values = exercise_df[property].unique()

    if len(values) == 1:
        if type(values[0]) != bool:
            return str(values[0])

        if values[0] == True:
            return "T"
        return "F"
    return "D"


def group_table(df, cmp_columns=CHECKBOX_IDS, average_cols=[], count=False):
    """
    Creates a dataframe that for each exercise (index) and checkbox ids (columns) tells 
    contains either the agreed value or 'D' when there is disagreement.

    Returns:
        pd.DataFrame: where the exercise is the index.
    """
    columns = cmp_columns.copy()

    if count:
        columns.append("users")
    disp_df = pd.DataFrame(index=df['exercise'].unique(), columns= columns)
    disp_df.index.name = "exercise"
    for exercise in df['exercise'].unique():
        exercise_df = df[df['exercise'] == exercise]
        #agree_count = count_agreed_items(exercise_df, CHECKBOX_IDS)

        for cbx in cmp_columns:
            disp_df.at[exercise, cbx] = encode_agreement(exercise_df, cbx)

        for cbx in average_cols:
            disp_df.at[exercise, cbx] = sum(exercise_df[cbx])/len(exercise_df[cbx])

        if count:
            disp_df.at[exercise, "users"] = len(exercise_df)
    return disp_df


def group(field_id):
    path = DATA_WITH_COMMENTS
    df = pd.read_csv(path)

    columns = ["exercise", field_id, "comments"]
    filtered = df[columns]
    #print(filtered)
    #print(list(df))

    #show differentg
    different = []
    equal_true = []
    equal_false = []

    exercises = filtered['exercise'].unique()
    for exercise in exercises:
        #print("exercise:", exercise)
        exercise_df = filtered[filtered['exercise'] == exercise]

        values = set(exercise_df[field_id])

        if len(values) > 1:
            different.append(exercise)

        else:
            if True in values:
                equal_true.append(exercise)
                pass
            else:
                equal_false.append(exercise)
                pass
    #write_csv("out/different.csv", different)
    #write_csv("out/equal_true.csv", equal_true)
    #write_csv("out/equal_false.csv", equal_false)

    df_diff = filtered[filtered["exercise"].isin(different)]
    #df_diff.to_csv("out/different.csv")
    df_true = filtered[filtered["exercise"].isin(equal_true)]
    #df_true.to_csv("out/equal_true.csv")
    df_false = filtered[filtered["exercise"].isin(equal_false)]
    #df_false.to_csv("out/equal_false.csv")

    print("different: %d exercises, %d entries" % (len(different), len(df_diff)))
    print("true: %d exercises, %d entries" % (len(equal_true), len(df_true)))
    print("false: %d exercises, %d entries" % (len(equal_false), len(df_false)))