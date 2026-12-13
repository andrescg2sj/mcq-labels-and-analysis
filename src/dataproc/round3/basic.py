"""

ROUND 3

Basic tools for analysis.

"""


import argparse
import os
from typing import Iterable
import pandas as pd
import numpy as np

from dataproc.matrices import get_exercise_distribution, reviewed_matrix
from dataproc.matrices import diff_exercise_matrix
from dataproc.matrices import diff_indicator_matrix
from dataproc.matrices import print_matrix
from dataproc.round3.config import COORD_USER, NC_R3_USERS, R3_EXTENDED_FIELDS, R3_FIELD_IDS, R3_LIKERT_FIELDS, ROUND3_USERS
from dataproc.groupstats import group_table
from dataproc.statmetrics import count_disparities, show_disparities
from dataproc.utils import load_list, separator

"""Stacked exercise reviews.

Fields: exercise,enough-info,correct-answer,distinct-options,obviously-wrong,code-correctness,appropriateness,clarity,difficulty,quality,comments,username
"""
DATA_FILE_R3 = "data/labels/rnd3-reviews-stacked-20260126-anonym.csv"

FINAL_DATASET_EXERCISES = "data/round3/final-exercises.txt"

FINAL_DATASET_N = 154


PARTIAL_USERS = ['user7',  'user5', 'user3',
               'user4', 'user1']




def user_stats(df: pd.DataFrame):
    single = 0
    coord = []
    reviews = {n: [] for n in range(3)}
    for exercise in list(df["exercise"].unique()):

        reviews_df = df[df['exercise'] == exercise]
        
        #print("columns:", reviews_df.columns)
        users = reviews_df["username"].values

        n = len(users)
        reviews[n].append(exercise)
        if COORD_USER in users:
            coord.append(exercise)

    print("mine:", len(coord))
    for n in reviews:
        print(f"{n} reviews: {len(reviews[n])} exercises")

    #return single


    pass

def round3_disparities_from_file(source=DATA_FILE_R3, show_stats =True, show_list=False, groups_filename=None):
    df = pd.read_csv(source)

    grp_df = group_table(df, cmp_columns=R3_FIELD_IDS, count=True)
    if groups_filename is not None:
        grp_df.to_csv(groups_filename)

    if show_stats:
        print("entries:", len(grp_df))

    user_stats(df)
    show_disparities(grp_df,  R3_FIELD_IDS, show_stats, show_list)    
    if show_stats:    
        #exercises
        matrix = reviewed_matrix(df, ROUND3_USERS)
        print("==reviewed exercises==")
        print_matrix(matrix, titles = ROUND3_USERS)

        distribution = get_exercise_distribution(df)

        matrix = diff_exercise_matrix(grp_df, distribution, ROUND3_USERS)
        print("==exercise differences==")
        print_matrix(matrix, titles = ROUND3_USERS)
        print()
        matrix = diff_indicator_matrix(grp_df, distribution, ROUND3_USERS)
        print("==indicator differences==")
        print_matrix(matrix, titles = ROUND3_USERS)
    return grp_df

   
    #print(grp_df)
    pass

#def conflict_list(df):




# see statistics.group_table()
def expand_conflicting(df, list_only=False):
    """
    """ 

    out_columns = ["exercise", "field_id", "username1", "username2", "value1", "value2"]

    output = []
    count_exercises = 0
    for exercise in df['exercise'].unique():

        exercise_df = df[(df['exercise'] == exercise) & df['username'].isin(ROUND3_USERS)]
        #agree_count = count_agreed_items(exercise_df, CHECKBOX_IDS)

        if len(exercise_df) < 2:
            print(f"Skipping {exercise}")
            continue
        if len(exercise_df) > 3:
            print(f"Warning! too many users for {exercise}: {len(exercise_df)}")

        any = False
        for cbx in R3_FIELD_IDS:
            users = list(exercise_df['username'].values)
            values = [int(x) for x in exercise_df[cbx].values]
            if values[0] != values[1]:
                any = True
                count_exercises = 0
                row = [exercise, cbx, users[0], users[1], 
                       values[0], values[1]]          
                output.append(row)

        #export comments
        if any:
            users = list(exercise_df['username'].values)
            values = list(exercise_df["comments"].values)
            row = [exercise, "comments", users[0], users[1], 
                    values[0], values[1]]          
            output.append(row)


    print(f"{len(output)} rows")

    conf_df = pd.DataFrame(columns= out_columns, data=output)
    return conf_df




def report_conflict(modifier, stats=False, write=False):

    if modifier == "list":
        grp_df = round3_disparities_from_file(show_stats=stats,show_list=True)
        if write:
            diff_fields = count_disparities(grp_df, fields=R3_FIELD_IDS)
            exercises = []
            fields = []
            data = {}
            data["exercise"] = [e for e, _ in diff_fields]
            data["field_id"] = [f for _,f in diff_fields]
            fields_df = pd.DataFrame(data)
            fields_df.to_csv("out/conflict-detailed.csv")



    else:
        df = pd.read_csv(DATA_FILE_R3)
        conf_df = expand_conflicting(df)
        if write:
            conf_df.to_csv("out/conflict02.csv")

def show_crossings(df, usernames):
    df = pd.read_csv(DATA_FILE_R3)
    if len(usernames) == 1:
        user = usernames[0]
        others = ROUND3_USERS.copy()
        others.remove(user)
        correspondences = {user : [] for user in others}

        for exercise in df['exercise'].unique():
            exercise_df = df[df["exercise"] == exercise]
            users = set(exercise_df["username"].values)
            if user in users:
                users.remove(user)
                for other in users:
                    correspondences[other].append(exercise)
                    

        for other in correspondences:
            print(other,":", len(correspondences[other]))
            for exercise in correspondences[other]:
                print("  ", exercise)


        pass
    elif len(usernames) == 2:
        unames_set = set(usernames)
        selected = []
        for exercise in df['exercise'].unique():
            exercise_df = df[df["exercise"] == exercise]
            users = set(exercise_df["username"].values)
            if users == unames_set:
                selected.append(exercise)
        print(f"commom exercises to {usernames[0]} and {usernames[1]}")
        for item in selected:
            print(item)



def count_diff_indicators(grp_df, fields= None):
    """
    Show differences by exercise
    
    Arguments:
    - grp_df: Description
    - exercises: Description
    """
    if fields is None:
        fields = grp_df.columns.to_list()
    else:
        grp_df = grp_df[fields]

    deltas = pd.DataFrame(index =grp_df.index)
    deltas['differences'] = (grp_df.values == 'D').sum(axis=1)
    return deltas 



def legacy_diff_indicators(grp_df, exercises = None):

    if exercises is None:
        exercises = grp_df.index.values
    
    total = 0
    no_diff = []


    for exercise in exercises:
        row = grp_df.loc[exercise,:].values.tolist()
        differences = row.count("D")
        total += differences
        if differences > 0:
            print(exercise, ",", differences)
        else:
            no_diff.append(exercise)
    print("exercises with differences:", total)
    print()
    for exercise in no_diff:
        print(exercise)
    print("no differences:", len(no_diff))




def compare_diff_indicators(df, exercises = None, 
                            third_filename=None,
                            exercises_filename=None):
    """
    Docstring for compare_diff_indicators
    
    :param df: Description
    :param exercises: Description
    :param third_filename: Description
    :param exercises_filename: Name of the file where the list of affected exercises will be written (.txt) 
    """
    grp_df = group_table(df, cmp_columns=R3_FIELD_IDS, count=True)
    

    if exercises is None:
        exercises = grp_df["exercise"].unique()
    
    headers = ["exercise","field_id", "value1","value2"]
    
    #total = 0
    table = []
    for exercise in exercises:
        row = grp_df.loc[exercise,:] #.values.tolist()
        for field_id in R3_FIELD_IDS:
            exercise_df = df[df["exercise"] == exercise]
            if row[field_id][0] == "D":
                values = [int(x) for x in exercise_df[field_id].values]
                data_out = [exercise, field_id]+values
                table.append(data_out)
                #print(f"{exercise},{field_id}")
                print(data_out)
                #total+= 1
            
    print("total:", len(table))
    #cbx_column = [row[1] for row in table]
    #for ind in R3_CHECKBOX_IDS:
    #    print(ind,":", cbx_column.count(ind))
    
    out = pd.DataFrame(columns=headers, data=table)
    if third_filename is not None:
        out.to_csv(third_filename)
    if exercises_filename is not None:
        exercises = out["exercise"].unique()
        with open(exercises_filename, "wt") as file_out:
            for item in exercises:
                file_out.write(item + "\n")
            
    
def get_review_users(df : pd.DataFrame):
    """
    
    Returns:
        dict {exercise : list of usernames, ...}
    """
    exercises = df["exercise"].unique()
    users = {ex: [] for ex in exercises}
    for exercise in exercises:
        ex_df = df[df["exercise"] == exercise]
        users[exercise] = list(ex_df["username"].values)
    return users
        


def count_username_in_reviews(df, skip : list):
    counts = {n: [] for n in range(3)}    
    for exercise in df['exercise'].unique():
        exercise_df = df[df["exercise"] == exercise]
        users = set(exercise_df["username"].values).difference(skip)
        counts[len(users)].append(exercise)
    for n in counts:
        print(n,":", len(counts[n]))

    return counts

def third_reviewer_needed(username, 
                          third_filename, exercises_filename, 
                          input_filename=DATA_FILE_R3,include_user=False):
    """
    Docstring for third
    
    :param username: Username that can serve as third reviewed.
    :param third_filename: filename of data prepared for the third reviewer. (.csv)
    :param exercises_filename: filename that will contain
    :param include_user:
    """
    df = pd.read_csv(input_filename)

    if include_user:
        #find all exercises that have two reviewers, and one is 'username'
        exercise_users = get_review_users(df)
        exercises = [key for key in exercise_users.keys() if username in exercise_users[key]]
    else:
        #find all exercises that have two reviewers, and none is 'username'
        counts = count_username_in_reviews(df, [username])
        exercises = counts[2]

    #grp_df = group_table(df, cmp_columns=R3_CHECKBOX_IDS, count=True)
    #count_diff_indicators(grp_df, counts[2])
    compare_diff_indicators(df, exercises, 
                            third_filename=third_filename, 
                            exercises_filename=exercises_filename)

def dump_list(elems: Iterable, filename):
    with open(filename, "wt") as file_out:
        for item in elems:
            print(item, file=file_out)


def show_critical_conflicts():
    df = pd.read_csv(DATA_FILE_R3)
    grp_df = group_table(df, cmp_columns=R3_FIELD_IDS, count=True)
    usernames = NC_R3_USERS

    CODES = 7
    full_data = [[]] * CODES

    for uname in usernames:
        print("Cr. conflicts for", uname)
        data = critical_conflicts(df, grp_df, uname)
        for code in range(1,CODES+1):
            exercises = [item for item in data if data[item] == code]
            print(f"code:{code} ", len(exercises))
            full_data[code] = exercises 

    for code in range(1,CODES+1):
        #exercises = [item for item in data if data[item] == code]
        print(f"code:{code} ", len(full_data[code]))
        dump_list(full_data[code],f"out/r3-code-{code}.txt")
    #dump_list(all_crit, "out/r3-critical.txt")
    #imp2 = [e for e in all_imp if all_imp[e] == 2]
    #dump_list(imp2, "out/r3-important.txt")
    #imp3plus = [e for e in all_imp if all_imp[e] > 2]
    #dump_list(imp3plus, "out/r3-relevant.txt")
    #dump_list(all_others, "out/r3-others.txt")
    

def classify_divergence(ext_values, differences):
    correct = ext_values.count("0")
    if differences > 0:
        if correct == len(ext_values) - differences:
            if differences == 1:
                return 1
            elif differences == 2:
                return 2
            else:
                return 3
                #important[exercise] = differences
        else:
            return 4 # Non-determining differences
    else:
        return 5

def classify_divergence_ext(reviews_df, group_row_values, differences):
    #TODO
    pass



def critical_conflicts(df, grp_df, username, included=None):
    """
    Find critical conflicts for this username.
    Critical conflicts are those in exercises where 
    there is consensus on everyother indicator being correct.
    
    :param username: Username involved in the conflicts.
    """



    data = dict()

    for exercise in list(grp_df.index.values):
        row = grp_df.loc[exercise,:].values.tolist()

        reviews_df = df[df['exercise'] == exercise]
        
        #print("columns:", reviews_df.columns)
        users = reviews_df["username"].values

        if username in users:
            if len(users) == 2:




                ext_values = row[:len(R3_EXTENDED_FIELDS)]
                differences = ext_values.count("D")
                code = classify_divergence(ext_values, differences)


                data[exercise] = {"code": code, "differences": differences}
                if included is not None:
                    data[exercise]["included"] = included in users

                

            else:
                print("exercise",exercise)
                print("Unexpected number of reviewers:", len(users))
    return data



def show_user_cconfs(username):
    df = pd.read_csv(DATA_FILE_R3)
    grp_df = group_table(df, cmp_columns=R3_FIELD_IDS, count=True)
    data = critical_conflicts(df, grp_df, username, included=COORD_USER)
    included_items = [(exercise,pack["code"]) for exercise,pack in data.items() if pack["included"]]
    excluded_items = [(exercise,pack["code"]) for exercise,pack in data.items() if not pack["included"]]


    included_items.sort(key=lambda x:x[1])
    print("included")
    with open(f"out/included-{username}.csv","wt") as file_out:
        for ex, code in included_items:
            print(f"{ex},{code}",file=file_out)

    excluded_items.sort(key=lambda x:x[1])
    print("excluded")
    with open(f"out/excluded-{username}.csv","wt") as file_out:
        for ex, code in excluded_items:
            print(f"{ex},{code}",file=file_out)
 

    
def test():
    df = pd.read_csv(DATA_FILE_R3)
    param = R3_FIELD_IDS[0]
    print(param)
    values = df[param].unique()
    print(type(values[0]))

def merge_from_files(data_filename, solve_filename, output_filename, values_col="result"):
    """
    Docstring for merge_from_files
    
    Args:
        data_filename: Filename of the original data.
        solve_df: Filename for the data that contains the solved conflicts (.csv)
        output_filename: Filename for the merged data (.csv)
    """
    df = pd.read_csv(data_filename)
    solve_df = pd.read_csv(solve_filename)

    merged = _old_merge(df, solve_df, values_col=values_col)
    merged.to_csv(output_filename)



def get_different_fields(row, solve_fields = R3_EXTENDED_FIELDS):
    """Given a row from a grouped table (see group_table()), it returns the names of the fields where there was disagreement.

    Returns:
        list[str]: with the names of the fields.
    """
    fields = []
    for field_id in solve_fields: 
        if row[field_id] == "D":
            fields.append(field_id)
    return fields


def get_field_solution(exercise_df, field_id, values_col = "result"):
    """Given a dataset with the columns "field_id" and <values_col> (for the same exercise), get the value of the field specified by <field_id> in column <values_col>. 

    Args:
        exercise_df (pd.DataFrame): tuples "exercise", "field_id",<values_col>, for the same exercise. 
        field_id (str): selected field_ide
        values_col (str, optional): _description_. Defaults to "result".

    Returns:
        _type_: _description_
    """
    field_df =  exercise_df[exercise_df["field_id"] == field_id]
    values = field_df[values_col].values
    if len(values) > 0:
        assert len(values) == 1, f"Found values: {len(values)}"
        value = values[0]
        return int(value)
    return None



def merge_grouped(grp_df, solve_df):
    """grp_df is a DataFrame grouped table (see group_table()). It is updated with the tuples "exercise","field_id","result" given in solve_df 
    

    Args:
        grp_df (pd.DataFrame): grouped dataframe (see group_table())
            Index=exercise. Columns
        solve_df (pd.DataFrame): tuples: "exercise", "field_id", "result"
    """
    for exercise in grp_df.index:
        
        row = grp_df.loc[exercise,:] #.values.tolist()
        exercise_df = solve_df[solve_df["exercise"] == exercise]
        #selected_df = df[df["exercise"] == exercise]
        
        #In which fields of this row there was disagreement?
        fields = get_different_fields(row)
        for field_id in fields:
            #TODO: solve
            value = get_field_solution(exercise_df, field_id)
            if value is None:
                #unsolved
                pass
            else:
                grp_df.at[exercise,field_id] = value




def solve_coflicts(df: pd.DataFrame, solve_df : pd.DataFrame, values_col="result", verbose_level=1):
    """
    Merge brute data with solved conflicts, and write result.
    The result is writen to a file where rows are indexed by the exercise identifier (relative path).
    
    Args:
        df: DataFrame with the original data.
        solve_df: DataFrame that contains the solved conflicts. Contains 'exercise', 'field_id' and 'result' (or values_col)

    Returns:
        dataframe containing merged table.
    """
    for column in ["exercise", "field_id", values_col]:
        if not column in solve_df:
            raise ValueError(f"Column {column} not found in 'solve_df'")


    solved_ex = list(solve_df["exercise"].unique())

    print("Original exercises:", len(df["exercise"].unique()))
    print(" - exercises possibly affected by updates:", len(solved_ex))


    compare_fields = R3_EXTENDED_FIELDS+ ["comments"]
    grp_df = group_table(df, cmp_columns=R3_FIELD_IDS,average_cols=R3_LIKERT_FIELDS, count=True)

    print("grp columns")
    print(grp_df.columns)

    print("Pre-merge:")
    show_disparities(grp_df, R3_EXTENDED_FIELDS, False, False)
    
    print(separator())
    print("Merge:")
    merge_grouped(grp_df, solve_df)
    return grp_df




def _old_merge(df: pd.DataFrame, solve_df : pd.DataFrame, values_col="result", verbose_level=1):
    """
    Merge brute data with solved conflicts, and write result.
    The result is writen to a file where rows are indexed by the exercise identifier (relative path).
    
    Args:
        df: DataFrame with the original data.
        solve_df: DataFrame that contains the solved conflicts. Contains 'exercise', 'field_id' and 'result' (or values_col)

    Returns:
        dataframe containing merged table.
    """
    for column in ["exercise", "field_id", values_col]:
        if not column in solve_df:
            raise ValueError(f"Column {column} not found in 'solve_df'")


    solved_ex = list(solve_df["exercise"].unique())

    print("Original exercises:", len(df["exercise"].unique()))
    print("exercise with solutions:", len(solved_ex))



    grp_df = group_table(df, cmp_columns=R3_FIELD_IDS, count=True)

    print("grp columns")
    print(grp_df.columns)

    solve_fields = R3_FIELD_IDS.copy()
    solve_fields.remove("difficulty")
    solve_fields.remove("quality")
    solved = 0
    unsolved = 0

    for exercise in grp_df.index:
        
        row = grp_df.loc[exercise,:] #.values.tolist()
        exercise_df = solve_df[solve_df["exercise"] == exercise]
        selected_df = df[df["exercise"] == exercise]
        
        for field_id in solve_fields: 
            try:
                if row[field_id][0] == "D":
                    # Look for solve.

                    field_df =  exercise_df[exercise_df["field_id"] == field_id]
                    values = field_df[values_col].values
                    if len(values) > 0:
                        assert len(values) == 1, f"Found values: {len(values)}"
                        value = values[0]
                        grp_df.at[exercise,field_id] = int(value)
                        solved += 1

                        if exercise in solved_ex:
                            solved_ex.remove(exercise)

                    else:
                        #selected_df = df[df["exercise"] == exercise]
                        users = list(selected_df["username"].values)
                        assert len(users) == grp_df.at[exercise,"users"]
                        if not COORD_USER in users:
                            print(f"Warning! No resolution for {exercise}, {field_id} users: "+", ".join(users))
                        
                        unsolved +=1
                    

            except Exception as e:
                print("exercise:", exercise)
                print("field:", field_id)
                print("Error happened:", str(e))

        for field_id in ["quality", "difficulty"]:
            mean_value = selected_df[field_id].mean()
            grp_df.at[exercise,field_id] = mean_value




    print("solved:", solved)
    print("unsolved:", unsolved)
    print("solutions not used:", len(solved_ex))
    if verbose_level > 1:
        for item in solved_ex:
            print(item)
    ## ------------------------
    # check
    print(separator())

    distribution = get_exercise_distribution(df)
    m = diff_indicator_matrix(grp_df, distribution)
    print_matrix(m)
    print(separator())

    show_disparities(grp_df, solve_fields, True,False)



    #print(grp_df)
    return grp_df    


def count_not_solved(grp_df):
    #TODO
    for exercise in grp_df.index:
        
        row = grp_df.loc[exercise,:] #.values.tolist()
        
        for field_id in R3_EXTENDED_FIELDS: 
            try:
                if row[field_id][0] == "D":
                    #TODO
                    pass
            except:
                #TODO
                pass




def solved_statistics():
    filename = "out/solved-round3-v1.csv"
    df = pd.read_csv(filename)

    #check_fields = 
    for exercise in df.index:
        row = df[exercise,:]

def difference_types():
    """Answers the question of whether most differences between raters happen in assigning error types (rather than discirminating error/correctness)
    """
    df = pd.read_csv(DATA_FILE_R3)
    grp_df = group_table(df, cmp_columns=R3_FIELD_IDS, count=True)
    differences = 0
    
    critical = 0
    error_class = 0
    for i, row in grp_df.iterrows():
        print("i:", i)
        exercise_df = df[df["exercise"] == i]
        assert len(exercise_df) <= 2
        for col in R3_EXTENDED_FIELDS:
            if row[col] == "D":
                differences += 1
                if 0 in exercise_df[col].values:
                    critical += 1
                else:
                    error_class +=1


    print("differences:", differences)
    print("critical:", critical)
    print("error classification:", error_class)

if __name__ == "__main__":

    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="subcommand")
    parser_sm = subparsers.add_parser("summary")
    parser_sm.add_argument("-s","--source", default=DATA_FILE_R3)
    parser_sm.add_argument("-g","--groups")
    parser_cf = subparsers.add_parser("conflict")
    parser_cf.add_argument("modifier")
    parser_cf.add_argument("-s", "--stats", action="store_true", help="show detailed statistics")
    parser_cf.add_argument("-w", "--write", action="store_true", help="Write some results")
    parser_us = subparsers.add_parser("user")
    parser_us.add_argument("usernames",nargs="+")
    parser_th = subparsers.add_parser("third")
    parser_th.add_argument("-l", "--listfile")
    parser_th.add_argument("-u","--username")
    parser_th.add_argument("-i","--include", action="store_true")
    parser_th.add_argument("-s","--save", help="save data of exercises that need a third reviewer")
    parser_th.add_argument("-e","--exercises", help="save only list of exercises that need a third reviewer")
    parser_mg = subparsers.add_parser("merge")
    parser_mg.add_argument("original")
    parser_mg.add_argument("solve")
    parser_mg.add_argument("output")
    parser_mg = subparsers.add_parser("solvedst")
    parser_ct = subparsers.add_parser("critical")
    parser_ct.add_argument("username", nargs="?")
    parser_tt = subparsers.add_parser("test")
    parser_lm = subparsers.add_parser("limitations")


    args = parser.parse_args()

    if args.subcommand == "summary":
        round3_disparities_from_file(source=args.source, groups_filename=args.groups)
    elif args.subcommand == "conflict":
        report_conflict(args.modifier,args.stats, args.write)
    elif args.subcommand == "user":
        show_crossings(args.usernames)
    elif args.subcommand == "third":
        if args.listfile is not None:
            exercises = load_list(args.listfile)
            df = pd.read_csv(DATA_FILE_R3)
            compare_diff_indicators(df, exercises,args.save, args.exercises)
        else:
            third_reviewer_needed(args.username, args.save, args.exercises, include_user=args.include)
    elif args.subcommand == "merge":
        merge_from_files(args.original, args.solve, args.output)
    elif args.subcommand == "solvedst":
        solved_statistics()
    elif args.subcommand == "critical":
        if args.username is None:
            show_critical_conflicts()
        else:
            show_user_cconfs(args.username)
    elif args.subcommand == "classify":
        show_critical_conflicts()
    elif args.subcommand == "test":
        #test_merge()
        pass

    elif args.subcommand == "limitations":
        difference_types()


