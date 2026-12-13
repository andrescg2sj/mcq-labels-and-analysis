

import argparse
import csv
import json
import os

import numpy as np
import pandas as pd
from dataproc.groupstats import group_table
from dataproc.round3.basic import DATA_FILE_R3
from dataproc.round3.config import AGGREGATED_INT_PATH, COORD_USER, DEFAULT_RESOLVE, NC_R3_USERS, R3_EXTENDED_FIELDS, R3_FIELD_IDS, NC_R3_USERS

from bs4 import BeautifulSoup

from dataproc.round3.merge import exercise_ref_tail
from dataproc.round3.utils import load_diff_fields
from dataproc.utils import load_list, separator, show_dict
from dataproc.utils import show_list

SOLVE_DOCS_PATH = os.path.expanduser("~/Documentos/Doctorado/Datos2026/round3/solve")

COMMENT_ROW_INDEX = 10
NOT_RELEVANT_ROW_INDEX = 8

def get_html_solve_docs(username):
    filenames = ["exc-ext-anonym.html", "inc-ext.html"]
    return [os.path.join(SOLVE_DOCS_PATH, username, fn) for fn in filenames]

def check_size():

    with open(DATA_FILE_R3, "rt") as file_in:
        csvreader = csv.reader(file_in)
        
        count = 0
        for row in csvreader:
            count += 1
            pass
    print("rows:", count)

def check_group_data():
    df = pd.read_csv(DATA_FILE_R3)
    grp_df = group_table(df, R3_FIELD_IDS)
    grp_df.to_csv("temp/grp-20260126.csv")

    cmp_df = pd.read_csv()

def check_files_present():
    missing_files = 0
    for user in NC_R3_USERS:
        for file_path in get_html_solve_docs(username):
            if not os.path.exists(file_path):
                missing_files += 1
                print("Warning! File not found:", file_path)

    if missing_files == 0:
        print("All HTML files found.")


def extract_highlighted_rows(html_filename, username):
    return extract_styled_rows(html_filename, username)

def update_indices_by_class(tr, row_indices, index):
    for key in row_indices.keys():
        if "class" in tr.attrs and key in tr.attrs["class"]:
            row_indices[key].append(index)

def update_indices_by_data(tr, row_indices, index, user_index):
    cells = get_cells(tr)
    try:
        if cells[USER_OFFSET] == cells[USER_OFFSET+1]:
            return
        user_data = cells[USER_OFFSET+user_index]
        result = cells[RESULT_OFFS]
        if user_data.startswith(result):
            #equal
            row_indices["equal"].append(index)
        else:
            row_indices["different"].append(index)
    except IndexError:
        raise ValueError("Unexpected row format: " + str(tr))

def extract_table_indices(table_elem, username):
    row_indices = {"different": [],
                    "equal": []}
    
    
    if table_elem:
        # Iterate through rows (tr) within the found table
        for index, tr in enumerate(table_elem.find_all('tr')):
            if index == 0:
                users = read_row_users(tr)
                user_index = users.index(username)

            elif index >= NOT_RELEVANT_ROW_INDEX:
                break
            else:
                #style = tr.get('style', '')
                
                # Check if the target style pattern exists in the style string
                # Note: This is a simple string check; for complex CSS, 
                # a regex or a dedicated CSS parser might be safer.
                #print("TR:", tr.text)

                #update_indices_by_class(tr, row_indices, index)
                update_indices_by_data(tr, row_indices, index, user_index)


            #if f"{target_style_attr}:{target_value}" in style.replace(" ", ""):
            #    row_indices.append(index)
    
    return row_indices

def extract_styled_rows(html_filename, username):
    """
    Extracts H2 headings and the indices of table rows matching a specific style.
    
    Args:
        html_content (str): The HTML source code.
        target_style_attr (str): The CSS property to look for (e.g., 'color').
        target_value (str): The value of the CSS property (e.g., 'red').
        
    Returns:
        dict: { exercise: [row_index1, row_index2, ...] }
    }
    """
    
    results = {}

    # Iterate through every H2 heading in the file
    for exercise, table in iterate_tables(html_filename):
        row_indices = extract_table_indices(table, username) 
        
        results[exercise] = row_indices

    return results


def merge_dicts(a, b):
    z = a.copy()
    for k,v in b.items():
        if k in a:
            raise ValueError(f"key {k} already present")
        z[k] = v
    return z


def load_indices_html(username):
    """
    Load row indices for a given user.

    Returns:
        dict: {exercise: row_indices }

            row_indices : {"different" [row1, row2, ...], "equal": [row1, row2, ...]}
            see extract_highligted_rows()
    """
    all_indices = {}
    for file_path in get_html_solve_docs(username):
        indices = extract_highlighted_rows(file_path, username)
        all_indices = merge_dicts(indices, all_indices)
    return all_indices

def get_row_indices_from_htmls():
    """Load all HTML templates for the interviews

    For 

    Returns:
        dict: {user : indices, ...}
            See load_indices_html to see the format of indices.
    """

    all_indices = {}
    for user in NC_R3_USERS:
        indices = load_indices_html(user)
        
        all_indices[user] = indices
        
    return all_indices


def check_user_interviews(user_exc_df : pd.DataFrame, row_indices):
    """Iterate over 

    Args:
        df (pd.DataFrame): interviews table for a unique user.
        username (dict): _description_
        row_indices (_type_): _description_

    Returns:
        _type_: _description_
    """
    #user_exc_df = df[df["username"] == username]
    usernames = user_exc_df["username"].unique()
    if len(usernames) > 1:
       raise ValueError("Too many users in dataframe:", usernames )
    username = usernames[0]
    

    row_count = 0
    dp_not_found = 0
    exc_not_found = set()

    

    for i, row in user_exc_df.iterrows():
        for j, field in enumerate(R3_FIELD_IDS):
            if not np.isnan(row[field]):
                row_count += 1
                #print(row["exercise"], row["username"], field, "->", row[field])
                #username = row["username"]
                #assert username == 


                exercise = row["exercise"]
                if exercise in row_indices:
                    indices = row_indices[exercise]

                    #tengo que ver si field
                    if j+1 in indices["different"]:
                        #print("DF", exercise, username, field, "->", row[field])
                        pass
                    elif j+1 in indices["equal"]:
                        #print("EQ", exercise, username, field, "->", row[field])
                        pass
                    else:
                        print("UK", exercise, username, field, "->", row[field]) #Unknown
                        #print("j =",j)
                        #print(exc_indices)
                        dp_not_found += 1

                else:
                    #print(f"exercise {exercise} not found for user {username}.")
                    exc_not_found.add(exercise)

    return {"data_points": row_count,
            "exc_not_found": len(exc_not_found),
            "dp_not_found": dp_not_found}
                

def dict_sum(a, b):
    z = {}
    return {k:a[k]+b.get(k,0) for k in a.keys()}
        


def check_indices():
    
    all_indices = get_row_indices_from_htmls()

    pass

def check_interviews(username, aggregated_path=AGGREGATED_INT_PATH):
    """Iterate over interviews dataframe, and check against HTML templates.

    """
    LABELS = {"data_points": "data points",
                "exc_not_found":"exercises not found",
                "dp_not_found": "data points not found"}

    # check HTML files
    #check_files_present()
        
    # for each data point, check if there is a highlighted row

    df = pd.read_csv(aggregated_path)

    if username is None:

        all_indices = get_row_indices_from_htmls()
        all = {}

        for username in NC_R3_USERS:
            print("username:", username)
            user_exc_df = df[df["username"] == username]
            info = check_user_interviews(user_exc_df, all_indices[username])
            show_dict(info, LABELS)

            all = dict_sum(info, all)
            print(separator())
        show_dict(all, LABELS)
    else:
        indices = load_indices_html(username)
        user_exc_df = df[df["username"] == username]
        info = check_user_interviews(user_exc_df, indices)
        show_dict(info, LABELS)


def check_html_user(usr_df: pd.DataFrame, usr_indices, check_diff = True, check_equal = False, username = None):
    """Iterate over indices extracted from HTML for a given user,
    and check whether ther are present in the given dataframe.

    Args:
        usr_df (pd.DataFrame): _description_
        usr_indices (_type_): _description_
        check_diff (bool, optional): _description_. Defaults to True.
        check_equal (bool, optional): _description_. Defaults to False.
        username (_type_, optional): _description_. Defaults to None.

    Returns:
        _type_: _description_
    """

    diff_not_found = 0
    equl_not_found = 0
    exc_not_found = 0 
    for exercise, indices in usr_indices.items():
        
        print("exc:", exercise)
        exc_df = usr_df[usr_df["exercise"] == exercise]
        if len(exc_df) == 1:

        
            try:
                if check_diff:
                    print("Diff:", indices["different"])
                    for j in indices["different"]:
                        field = R3_FIELD_IDS[j-1]
                        if np.isnan(exc_df[field].values[0]):
                            print(f"Warning! DF not found: {exercise} {field} {username}")
                            diff_not_found += 1

                if check_equal:                    
                    print("Equal:", indices["equal"])
                    for j in indices["equal"]:
                        field = R3_FIELD_IDS[j-1]
                        if np.isnan(exc_df[field].values[0]):
                            print(f"Warning! EQ not found: {exercise} {field} {username}")
                            equl_not_found += 1
            except IndexError as e:
                print(f"IndexError: j={j}", e)
                print(f"  exercise={exercise}")
        elif len(exc_df) == 0:
            expected = 0
            if check_diff:
                expected += len(indices["different"])
            if check_equal:
                expected += len(indices["equal"])
            if expected > 0:
                print("Warning! Exercise not found:",exercise)
                exc_not_found += 1
        else:
            print("Warning! Unexpected number of entries: ", len(exc_df))
    
    return {"diff_not_found": diff_not_found,
            "equal_not_found": equl_not_found,
            "exc_not_found":exc_not_found}





def check_by_html(username, aggregated_path=AGGREGATED_INT_PATH):
    """Iterate over indices loaded from HTML, and check against interviews dataframe.

    Args:
        username (_type_): _description_
    """
    LABELS = {"diff_not_found": "different not found",
            "equal_not_found": "equals not found",
            "exc_not_found": "exercises not found"}
    df = pd.read_csv(aggregated_path)

    row_indices = get_row_indices_from_htmls()
    
    if username is None:
        all = {}
        for username in row_indices:
            print("user:",username)
            usr_indices = row_indices[username]

            usr_df = df[df["username"] == username]
            results = check_html_user(usr_df, usr_indices, username=username)
            show_dict(results, LABELS)

            all = dict_sum(results, all)
            print(separator())
        show_dict(all, LABELS)

    else:
        print("user:",username)
        usr_indices = row_indices[username]

        usr_df = df[df["username"] == username]
        results = check_html_user(usr_df, usr_indices,username=username)
        show_dict(results, LABELS)





def get_cells(tr, tag="td"):
    cells = tr.find_all(tag)
    return [cell.text for cell in cells]
    

USER_OFFSET = 1
NUM_USERS = 2

def read_row_users(tr):
    return get_cells(tr, tag="th")[USER_OFFSET:USER_OFFSET+NUM_USERS]


TO_ALIGN = 0
TO_REV = 1
TO_MIXED = 2

RESULT_OFFS = 3

def check_table_order(table_elem, username):
    """_summary_

    Args:
        table_elem (_type_): table HTML element (BeautifulSoup)
    """

    align = False
    reverse = False
    
    for index, tr in enumerate(table_elem.find_all('tr')):
        if index == 0:
            #detect users
            users = read_row_users(tr)
            user_index = users.index(username)
            pass
        elif index >= COMMENT_ROW_INDEX:
            break
        else:
            try:

                if "class" in tr.attrs:
                    assert len(tr.attrs["class"]) == 1
                    tr_class = tr.attrs["class"][0]

                    if tr_class in ["different", "equal"]:
                        cells = get_cells(tr)
                        result = cells[RESULT_OFFS]
                        values = cells[USER_OFFSET:USER_OFFSET+NUM_USERS]

                        equal = values[user_index].startswith(result)

                        if tr_class == "different":
                            if equal:
                                reverse = True
                            else:
                                align = True
                        elif tr_class == "equal":
                            if equal:
                                align = True
                            else:
                                reverse = True
            except IndexError as e:
                print("Error:")
                print(cells)
                raise e
    if align:
        if reverse:
            return TO_MIXED
        return TO_ALIGN
    if reverse:
        return TO_REV
    return TO_ALIGN


def iterate_tables(html_filename):
    """Iterates through an interview HTML document, which is structured as a series of titles and tables
    The function extracts the exercise reference from the title, and the table,
    and yields the pair.

    Args:
        html_filename (_type_): _description_

    Yield:
        exercise, table
    """
    with open(html_filename, "rt") as file_in:
        soup = BeautifulSoup(file_in, features="html.parser")

        #tables = soup.find_all("table")

        for h2 in soup.find_all('h2'):
            heading_text = h2.get_text(strip=True)
            exercise = heading_text[len("Test: "):]
            
            # Find the first table that appears after this specific H2
            table = h2.find_next_sibling('table')
            yield exercise, table
        



def check_page_order(html_filename, username, detail):
    

    detected = [0,0,0]
        # Iterate through every H2 heading in the file
    for exercise, table in iterate_tables(html_filename):
    
        order = check_table_order(table, username)
        if detail:
            print(exercise_ref_tail(exercise), " -> ", order)
        detected[order] += 1
    print("detected:", detected)

def check_user_order(username, detail=False):
    
        print("exc:")
        titles = ["exc", "inc"]
        paths = get_html_solve_docs(username)
        for title, file_path in zip(titles, paths):
            print(f"{title}")
            check_page_order(file_path, username, detail)


def extract_short_answer(long_answer):
    return long_answer.partition(":")[0]


def row_summary(tr):
    cells = get_cells(tr)
    values = [extract_short_answer(answer) for answer in cells[USER_OFFSET:USER_OFFSET+NUM_USERS]]
    result = cells[RESULT_OFFS]
    css_class =tr.attrs["class"][0]

    return {"class": css_class,
            "values": values,
            "result": result}


def extract_table_data(table_elem, field):
    """Extract the values and result from a given table, and return 
    them together with the user names specified at the top of the table.

    Args:
        table_elem (_type_): _description_
        field (_type_): _description_

    Returns:
        dict: {"users": [...], "values": [...], "result": rvalue}
    """
    #for index, tr in enumerate(table_elem.find_all('tr')):    
    index = R3_FIELD_IDS.index(field)

    all_rows = table_elem.find_all('tr')
    heading = all_rows[0]
    users = read_row_users(heading)
    
    data_rows = all_rows[1:]
    selected_row = data_rows[index]
    rsum = row_summary(selected_row)
    rsum["users"] = users
    return rsum

def get_highlighted_summary(table_elem):
    """Extract highlighted fields from a table

    Args:
        table_elem (_type_): _description_

    Returns:
        dict: that assigns a field identifier to the CSS class of that row.
    """

    all_rows = table_elem.find_all('tr')
    heading = all_rows[0]
    users = read_row_users(heading)
    
    data_rows = all_rows[1:len(R3_EXTENDED_FIELDS)+1]
    
    table_summ = {}

    for field, row in zip(R3_EXTENDED_FIELDS, data_rows):
        css_class = row.attrs["class"][0]
        if css_class != "normal":
            #table_summ[field] = css_class
            table_summ[field] = row_summary(row)
    table_summ["users"] = users
    return table_summ


def get_resolve_data(username, exercise, field):
    """Get answers data from HTML.

    Args:
        username (_type_): _description_
        exercise (_type_): _description_
        field (_type_): _description_

    Return:
        A dictionary with the structure {"users": [...], "values": [...], "result": value}

    """
    paths = get_html_solve_docs(username)
    for file_path in paths:
        for tb_exercise, table in iterate_tables(file_path):
            if exercise == tb_exercise:
                return extract_table_data(table, field)
    #Not found
    return None

def extract_item_list(path):
    """Extract a list of exercise, field elements from HTML solve documents, belonging to the given username

    Args:
        path (PathLike): path to the file that contains the list of: exercise field username (space separated)
    """
    with open(path, "rt") as file_in:
        for line in file_in:
            exercise, field, username = line.split()
            rdata = get_resolve_data(username, exercise, field)
            print(username, exercise_ref_tail(exercise), field, rdata)




def get_verify_data(username, exercise):
    """Get answers data from HTML.

    Args:
        username (_type_): _description_
        exercise (_type_): _description_
        field (_type_): _description_

    Return:
        A dictionary with the structure {"users": [...], "values": [...], "result": value}

    """
    paths = get_html_solve_docs(username)
    for file_path in paths:
        for tb_exercise, table in iterate_tables(file_path):
            if exercise == tb_exercise:
                return get_highlighted_summary(table)
    #Not found
    return None


def check_row(username, users, values, result):
    index = users.index(username)
    if values[index] == result:
        return "equal"
    return "different"



def verify_interview_missing(path):
    
    """For the given list of exercises, a summary of the table from the HTML is shown.
    """
    with open(path, "rt") as file_in:
        for line in file_in:
            exercise, field, username = line.split()
            rdata = get_verify_data(username, exercise)
            print(username, exercise_ref_tail(exercise), field)
            users = rdata["users"]
            for key, content in rdata.items():
                if key in R3_EXTENDED_FIELDS:
                    print(f'   "{key}":',check_row(username, users, content["values"], content["result"]).upper(), f"(class={content['class']})")
            #print(json.dumps(rdata, indent=4))


def check_diffs_in_interviews(diff_fields : dict , all_indices: dict = None):
    """Given the fields that show differences in direct merge,
    look for them in interviews data

    Returns:
        dict: with the exercises classified by number of reviewers.
    """
    #archivo completo de entrevistas.
    int_df = pd.read_csv(AGGREGATED_INT_PATH)
    exc_int = set(int_df["exercise"].unique())

    diff_exercises = set(diff_fields.keys())
    comm_int = exc_int.intersection(diff_exercises)
    print("In interviews:", len(comm_int))
    all_nan = 0
    one_user = []
    for exercise in comm_int:
        exc_df = int_df[int_df["exercise"] == exercise]
        #print(exc_df[R3_FIELD_IDS + ["username"]])

        # check fields
        fields  = []
        for field in diff_fields[exercise]:
            values = exc_df[~exc_df[field].isna()][field].unique()
            if len(values) == 0:
                fields.append(field)
        if len(fields) > 0:
            print("ALL NAN: ", exercise_ref_tail(exercise), fields)
        all_nan += len(fields)
        if all_indices is not None and len(fields) > 0:
            exc_indices = reshape_indices(exercise, all_indices)
            if len(exc_indices.keys()) == 1:
                one_user.append(exercise)
            for username in exc_indices:
                user_df_fields = get_fields_for_row_indices(exc_indices[username]["different"])
                user_eq_fields = get_fields_for_row_indices(exc_indices[username]["equal"])
                print(f"  {username}")
                print("    DF:", user_df_fields)
                print("    EQ:", user_eq_fields)


    print("All NAN:", all_nan)
    print("one user:", len(one_user))
    show_list(one_user, 2)
    print("Not in interviews:", len(diff_exercises.difference(exc_int)))
    two_users = comm_int.difference(one_user)
    print("Two users:", len(two_users))
    conflict_exercises = load_list("out/check/conflicts.txt")
    comm_ctf = two_users.intersection(conflict_exercises)
    print("  common (to conflicts):", len(comm_ctf))
    show_list(comm_ctf, 2)
    tu_not_cft = set(two_users).difference(conflict_exercises)
    print("  rest (not in conflicts):", len(tu_not_cft))
    show_list(tu_not_cft, 2)

    return {"one_user": one_user, "two_users": two_users}


    
def load_fields(csv_filename):
    diff_fields = {}
    with open(csv_filename, "rt") as file_in:
        csvreader = csv.reader(file_in)
        for row in csvreader:
            exercise = row[0]
            field = row[1]
            exc_fields = diff_fields.get(exercise, [])
            exc_fields.append(field)
            diff_fields[exercise] = exc_fields
    return diff_fields

def compare_fields(field_set1, field_set2):
    field_set1 = set(field_set1)
    field_set2 = set(field_set2)
    only1 = field_set1.difference(field_set2)
    common = field_set2.intersection(field_set1)
    only2 = field_set2.difference(field_set1)
    return only1, common, only2



def reshape_indices(exercise, all_indices: dict):
    """Extract all indices for a given exercise

    Args:
        exercise (_type_): _description_
        all_indices (dict): _description_

    Returns:
        dict: {user1 : indices, user2: indices , ...}
    """

    reshaped_indices = {}
    for username in all_indices:
        indices = all_indices[username] # {"different" [row1, ...], "equal", [row1, ...]}
        if exercise in indices.keys():
            reshaped_indices[username] = indices[exercise]
    return reshaped_indices

def get_fields_for_row_indices(indices : list[int]):
    """_summary_

    Args:
        indices (dict): {indices, ...}
    """
    return [R3_FIELD_IDS[j-1] for j in indices] 


def check_int_templates(diff_fields: dict, aggregate = True):
    all_indices =get_row_indices_from_htmls()

    found = 0
    diff_exercises = list(diff_fields.keys())
    # users
    for exercise in diff_exercises:
        indices_users = []
        for username in all_indices:
            indices = all_indices[username]
            user_exercises = list(indices.keys())
            if exercise in user_exercises:
                indices_users.append(username)


        if len(indices_users) > 0:
            print(exercise_ref_tail(exercise), " -> ", indices_users)

            found += 1
    print("found:", found)

    #detail

    only1_count = 0
    common_count = 0 
    only2_count = 0
    for exercise in diff_exercises:
        indices = reshape_indices(exercise, all_indices)

        if aggregate:

            all_fields = set()
            for username in indices:
                usr_indices = indices[username]
                ind_df_fields = get_fields_for_row_indices(usr_indices["different"])
                ind_eq_fields = get_fields_for_row_indices(usr_indices["equal"])
                all_fields.update(ind_df_fields)
                all_fields.update(ind_eq_fields)
            only1, common, only2 = compare_fields(all_fields, diff_fields[exercise])
            print(f"  {exercise_ref_tail(exercise)}: ", len(only1), len(common), len(only2))
            only1_count += len(only1)
            common_count += len(common)
            only2_count += len(only2)

            pass
        else:

            #detail
            for username in indices:
                usr_indices = indices[username]
                ind_df_fields = get_fields_for_row_indices(usr_indices["different"])
                ind_eq_fields = get_fields_for_row_indices(usr_indices["equal"])

                assert len(set(ind_df_fields).intersection(ind_eq_fields)) == 0
                #assert ind_df_fields
                all_ind_fields = ind_df_fields + ind_eq_fields
                only1, common, only2 = compare_fields(all_ind_fields, diff_fields[exercise])
                print(f"  {exercise_ref_tail(exercise)}: ", len(only1), len(common), len(only2))

            pass

    print("only1 count:", only1_count)
    print("common count:", common_count)
    print("only2 count:", only2_count)

            







def check_presences(diff_fields : dict, items: list[str]):
    """_summary_

    Args:
        diff_fields (dict): { exercise: [field1, field2, ...], ...} 
    """
    # HTMLs
    #load htmls
    if "all" in items or "templates" in items:
        check_int_templates(diff_fields)
        print(separator())

    if "all" in items or "resolve" in items:

        # ¿Están en las propuestas?
        resolve_df = pd.read_csv(DEFAULT_RESOLVE)
        resolve_exercises = set(resolve_df["exercise"].unique())
        common_res = resolve_exercises.intersection(diff_fields.keys())
        print("Default resolve. Common:", len(common_res))
        
    if "all" in items or "conflicts" in items:
        # conflicts.txt (aquellos que no se pudieron resolver)
        conflict_exercises = load_list("out/check/conflicts.txt")
        comm_clf = set(conflict_exercises).intersection(diff_fields.keys())
        print("In conflicts:", len(comm_clf))
        print("Others:", set(conflict_exercises).difference(diff_fields.keys()))

        print(separator())

    if "all" in items or "interviews" in items:
        all_indices =get_row_indices_from_htmls()
        excs = check_diffs_in_interviews(diff_fields, all_indices)
        
        #check if they are in DEFAULT_RESOLVE
        #excs["one_user"]
        #resolve_df = pd.read_csv(DEFAULT_RESOLVE)
        full_df = pd.read_csv(DATA_FILE_R3)
        crd_user_df = full_df[full_df["username"] == COORD_USER]
        a_exercises = crd_user_df["exercise"].unique()
        common = set(a_exercises).intersection(excs["one_user"])
        print(f"coord. user({COORD_USER}) -> {len(common)}/{len(excs["one_user"])}")



def show_detailed_exercise(exercise, all_indices, int_df):
    # show users
    #full_df = pd.read_csv(DATA_FILE_R3)
    # show tempaltes (indices)
    print("== templates data: ==")
    exc_indices = reshape_indices(exercise,all_indices)
    for username in exc_indices:
        user_df_fields = get_fields_for_row_indices(exc_indices[username]["different"])
        user_eq_fields = get_fields_for_row_indices(exc_indices[username]["equal"])
        print(f"  {username}")
        print("    DF:", user_df_fields)
        print("    EQ:", user_eq_fields)

    # show interviews: exercise enough-info ... username
    print("== interviews data: ==")
    exc_df = int_df[int_df["exercise"] == exercise]
    print(exc_df[R3_EXTENDED_FIELDS + ["username"]])

    #show lines

    pass

def examine_list(items : list, path=None):

    if items is None:
        items = [] 
    if path is not None:    
        items += load_list(path)
        
    diff_fields = load_diff_fields()

    int_df = pd.read_csv(AGGREGATED_INT_PATH)
    all_indices = get_row_indices_from_htmls()
    for exercise in items:
        print(exercise)
        print("  not found:",diff_fields[exercise])
        show_detailed_exercise(exercise, all_indices, int_df)


def check_update():
    solve_df = pd.read_csv(DEFAULT_RESOLVE)
    int_df = pd.read_csv(AGGREGATED_INT_PATH)

    



if __name__ == "__main__":


    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="subcommand")
    parser_sz = subparsers.add_parser("size")
    #parser_su.add_argument("-o","--output", default=SOLVED_PATH_R3)
    parser_fl = subparsers.add_parser("files")
    parser_id = subparsers.add_parser("indices")
    parser_iv = subparsers.add_parser("interviews", help="Iterate over interviews dataframe, and check against HTML templates.")
    parser_iv.add_argument("username", nargs="?")
    parser_iv.add_argument("-a", "--aggregated", default=AGGREGATED_INT_PATH, help="Path to aggregated interview data")
    parser_ht = subparsers.add_parser("html", help="""Iterate over indices extracted from HTML for a given user,
                                                    and check whether ther are present in the given dataframe.""")
    parser_ht.add_argument("username", nargs="?")
    parser_ht.add_argument("-a", "--aggregated", default=AGGREGATED_INT_PATH, help="Path to aggregated interview data")
    parser_od = subparsers.add_parser("order")
    parser_od.add_argument("username", nargs="?")
    parser_od.add_argument("-d","--detail",action="store_true")

    parser_ex = subparsers.add_parser("extract")
    parser_ex.add_argument("path")
    parser_vf = subparsers.add_parser("verify")
    parser_vf.add_argument("path")

    parser_df = subparsers.add_parser("differences")
    parser_df.add_argument("items", nargs="+")
    parser_df = subparsers.add_parser("examine", help="Show detailed information for a list of files")
    parser_df.add_argument("references",nargs="*")
    parser_df.add_argument("-f", "--file")

    args = parser.parse_args()

    if args.subcommand == "size":

        check_size()
    elif args.subcommand == "files":
        check_files_present()
    elif args.subcommand == "indices":
        check_indices()
    elif args.subcommand == "interviews":
        check_interviews(args.username, args.aggregated)
    
    elif args.subcommand == "html":
        check_by_html(args.username, args.aggregated)
    
    elif args.subcommand == "order":
        if args.username is None:
            print("Checking ALL USERS")
            for username in NC_R3_USERS:
                print("User:", username)
                check_user_order(username)
        else:
            check_user_order(args.username, args.detail)

    elif args.subcommand == "update":
        check_update()

    elif args.subcommand == "extract":
        extract_item_list(args.path)
    elif args.subcommand == "verify":
        verify_interview_missing(args.path)
    elif args.subcommand == "differences":
        #exercises = load_list("out/direct-merge-differents.txt")
        diff_fields = load_fields("out/direct-merge-diff-fields.csv")
        check_presences(diff_fields, args.items)
    elif args.subcommand == "examine":
        examine_list(args.references, args.file)
    else:
        print("Nothing")