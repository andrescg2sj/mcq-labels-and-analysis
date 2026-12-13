from dataproc.autorev.metrics import D1_PRESET_DATA, calc_preset_d1_parameter, calc_preset_d2_parameter
from dataproc.autorev.rameshmetrics import inverse_qID, qID_from_excrp, reencode
from dataproc.interrater import calculate_krippendorff_for_item
from dataproc.reports.common import REV_Q_CODES, calculate_global_correction, write_table
from dataproc.round3.basic import FINAL_DATASET_EXERCISES
from dataproc.round3.config import R3_CORE_FIELDS, R3_LIKERT_FIELDS
from dataproc.reports.compare import get_redundant_exercises, get_selected_mcqs_stacked
from dataproc.reports.config import AUTOEVAL_D2_SOURCE_DATA, BOOL_FIELDS, Q_CODES
from dataproc.round3.extended import DIS_MERGED_DATA_FILE_R3

from irrCAC.raw import CAC


import numpy as np
import pandas as pd
import os


def reformat_auto_eval(eval_df: pd.DataFrame, item : str, auto_col: str, exercises :list):
    """Extracts ratings from automatic evaluator (e.g. Ramesh type autoevaluator, in `evaluation.csv` format) and
    re-writes it as stacked.
        It involves reencoding from Ramesh scores (starting by 1) to LabeLearn scores (starting by 0). 

    Args:
        eval_df (pd.DataFrame): Ramesh-type (auto)evaluation results.
        item (_type_): name of the feature (column) in the output. 
        auto_col (str): name of the column that contains the automatic reviews (predictions).
        exercises (list): list of exercises identifiers

    Returns:
        pd.DataFrame: stacked labels (cf. DATA_FILE_R3)
    """

    qIDs = [qID_from_excrp(ex) for ex in exercises]

    #print("Columns": eval_df.columns)
    all_qIDs = set(eval_df["questionID"].unique())

    if not set(qIDs).issubset(all_qIDs):
        print("Unexpected items found.", len(all_qIDs.difference(qIDs)))
        return
    #print("IDs OK")

    #añadir columna exercise en eval_df
    eval_df["exercise"] = [inverse_qID(qID) for qID in eval_df["questionID"].values]


    #extraer los exercicios seleccionados (exercises)
    sel_eval_df = eval_df[eval_df["exercise"].isin(exercises)].copy()
    assert len(sel_eval_df) == len(exercises), "Wrong subset size."
    #sel_eval_df.rename(columns={f"auto {crit}":item},inplace=True)
    sel_eval_df[item] = [reencode(value, target="labelearn") for value in sel_eval_df[auto_col].values]
    sel_eval_df["username"] = ["auto"]*len(sel_eval_df)

    #Extraer un dataset con el item (e.g. Q1) de selected, y luego añadir filas a partir de eval_df, con el usuario "auto" (o "revlearn")
    # a partir de ahí, se puede usar la función get_reliability_data() (que convierte en tabla-pivot).
    return sel_eval_df[["exercise","username", item]]




def get_D2_auto_stacked_LabeLearn_fmt(item : str, exercises : list[str]):
    """
    
    Args:
        item (str):
        exercises (list[str]):
    """
    path = os.path.expanduser(AUTOEVAL_D2_SOURCE_DATA[item]["path"])
    #crit = AUTOEVAL_D2_SOURCE_DATA[item]["criteria"]
    #auto_col = f"auto {crit}"
    auto_col = AUTOEVAL_D2_SOURCE_DATA[item]["predicted"]
    if auto_col is None:
        return None

    #data = retrieve_data(path, crit)    
    eval_df = pd.read_csv(path)
    return reformat_auto_eval(eval_df, item, auto_col, exercises)


def study_auto_D2_vs_precons_df_users(selected_df: pd.DataFrame, items: list[str], select_users : list = None):
    """
    
    Args:
        selected_df (pd.DataFrame): LabeLearn stacked data.
        items (list[str]): list of elements in REV_Q_CODES ("Q1", "Q2", "Q3", ...)
        select_users (list[str]): list of selected usernames (or None, to use all available).
    """

    exercises = selected_df["exercise"].unique()

    if select_users is not None:
        selected_df = selected_df[selected_df["username"].isin(select_users)]

    # ----------------

    #field = "enough-info"
    #item = Q_CODES[field] # Q1
    nom_values = []
    intv_values = []

    for item in items:
        

        field = REV_Q_CODES[item]

        part2_df = get_D2_auto_stacked_LabeLearn_fmt(item, exercises)
        if part2_df is None:
            continue


        part1_df = selected_df[["exercise","username", field]].copy()
        part1_df.rename(columns={field:item}, inplace=True)
        #print("Concat---")

        item_sel_df = pd.concat([part1_df, part2_df])
        #print("Calculate---")
        #Calcular Krippendorff
        nom_alpha, intv_alpha = calculate_krippendorff_for_item(item_sel_df, item)
        #print(f"{item}: Krippendorff's alpha for nominal metric: ",nom_alpha)
        #print(f"{item}: Krippendorff's alpha for interval metric: ",intv_alpha)
        nom_values.append(nom_alpha)
        intv_values.append(intv_alpha)
        if np.isnan(intv_alpha):
            print("NaN:", item)
    
    result_df = pd.DataFrame({"item": items, "nominal-alpha" : nom_values, "interval-alpha":intv_values})
    return result_df



def study_auto_vs_precons(items: list[str]):
    """Calculate Krippendorff for pre-consensus
    
    Args:
        items (list[str]): list of elements in REV_Q_CODES ("Q1", "Q2", "Q3", ...)
    """
    # Original ratings: 
    selected_df = get_selected_mcqs_stacked()

    study_auto_D2_vs_precons_df_users(selected_df, items)






    pass

# see get_reliability_data8)
def get_pivot_table(df: pd.DataFrame, item):
    """This function receives a dataframe that contains the columns 'exercise', item, and 'username'.
    Each row contains a rating of an 'item' by an user (username) for a given exercise.    
    """
    #users = df["username"].unique()
    selected_df = df[["exercise",item,"username"]]
    pivoted_df = selected_df.pivot(index="exercise",columns="username", values=item)
    return pivoted_df

def calc_precons_GwetsAC1(items: list[str], selected_df= None):
    
    if selected_df is None:
        selected_df = get_selected_mcqs_stacked()
    print("Entries:", len(selected_df))


    ac1_values = []


    for item in items:
        field = REV_Q_CODES[item]
        
        data_df = get_pivot_table(selected_df, field)

        cac = CAC(data_df)

        c_gwet = cac.gwet()
        #nom_alpha, intv_alpha = calculate_krippendorff_for_item(selected_df, field)
        ac1_values.append(c_gwet["est"]["coefficient_value"])

    result_df = pd.DataFrame({"item": items, "GwetsAC1" : ac1_values})
    return result_df


def raw_agreement_for_fields(selected_df : pd.DataFrame, field : str):
    """Calculate the raw agreement for a given field.

    Args:
        selected_df (pd.DataFrame): stacked LabeLearn DataFrame
        field (str): field (column) name
    
    Return:
        float: Raw agreement quoeficient (between 0 and 1).
    """

    total = len(selected_df["exercise"].unique())
    agreed = 0

    for exercise in selected_df["exercise"].unique():
        exc_df = selected_df[selected_df["exercise"] == exercise]
        if len(exc_df[field].unique()) == 1:
            agreed += 1
    return agreed / total



def calc_precons_raw_agreement(items: list[str], selected_df :pd.DataFrame = None, selection = "discard"):
    """_summary_

    Args:
        items (list[str]): _description_
        selected_df (pd.DataFrame, optional): _description_. Defaults to None.
        selection (str, optional): _description_. Defaults to "discard".

    Returns:
        pd.DataFrame: DataFrame that includes 'raw-agreement' column
    """

    if selected_df is None:
        selected_df = get_selected_mcqs_stacked(selection=selection)
    #print("CPK: Entries:", len(selected_df))

    agreements = []
    
    for item in items:
        field = REV_Q_CODES[item]

        #selected_df field
        agreement_q = raw_agreement_for_fields(selected_df, field)

        agreements.append(agreement_q)


    result_df = pd.DataFrame({"item": items, "raw-agreement" :agreements})
    return result_df



def calc_precons_parameter(parameter: str, items: list[str],selected_df :pd.DataFrame = None, selection = "discard"):
    """Calculate pre-consensus Krippendorff's alpha

    Args:
        item (str): "Q1", ... "Q5"
    """


    if selected_df is None:
        selected_df = get_selected_mcqs_stacked(selection=selection)
    #print("CPK: Entries:", len(selected_df))


#Deprecated
def calc_precons_krippendorff(items: list[str],selected_df :pd.DataFrame = None, selection = "discard"):
    """Calculate pre-consensus Krippendorff's alpha

    Args:
        item (str): "Q1", ... "Q5"
    """


    if selected_df is None:
        selected_df = get_selected_mcqs_stacked(selection=selection)
    print("CPK: Entries:", len(selected_df))


    nom_values = []
    interval_values = []

    for item in items:
        field = REV_Q_CODES[item]
        
        nom_alpha, intv_alpha = calculate_krippendorff_for_item(selected_df, field)
        print(f"{item}: {field}. Krippendorff's alpha: nominal={nom_alpha:.4f} interval={intv_alpha:.4f}")
        nom_values.append(nom_alpha)
        interval_values.append(intv_alpha)

    result_df = pd.DataFrame({"item": items, "nominal-alpha" : nom_values, "interval-alpha":interval_values})
    return result_df


def count_coincidences_by_exercise(df: pd.DataFrame, column):
    """

    Args:
        df (pd.DataFrame): must contain an exercise column, and another named after 'column'
    """
    coincidences = 0
    exercises = list(df["exercise"].unique())
    for exercise in exercises:
        exc_df = df[df["exercise"] == exercise]
        if len(exc_df[column].unique()) == 1:
            coincidences += 1
    return coincidences / len(exercises)






def calc_precons_grenlight_kripp(items: list[str],selected_df :pd.DataFrame = None, selection = "discard"): 


    if selected_df is None:
        selected_df = get_selected_mcqs_stacked(selection=selection)
    print("CPGLK: Entries:", len(selected_df))

    calculate_global_correction(selected_df, code_mask=True)

    nom_values = []
    interval_values = []
    cdc = []

    #BOOL_FIELDS
    
    for bfield in BOOL_FIELDS:
        #field = REV_Q_CODES[item]
        #bool_param = bool_field(field)

        #field = REV_Q_CODES[item]

        coincidences = count_coincidences_by_exercise(selected_df, bfield)
        nom_alpha, intv_alpha = calculate_krippendorff_for_item(selected_df, bfield)
        nom_values.append(nom_alpha)
        interval_values.append(intv_alpha)
        cdc.append(coincidences)


    result_df = pd.DataFrame({"bool-field" : BOOL_FIELDS, 
                              "nominal-alpha":nom_values,
                              "interval-alpha":interval_values,
                              "coincidences":cdc})

    return result_df


def extract_column(src_df : pd.DataFrame, dst_df: pd.DataFrame, original_column : str,  suffix : str):

    dst_col = original_column + suffix
    dst_df[dst_col] = src_df[original_column]


#TODO: Refactor and unify (generalize) with calc_pre_post_kripp()
#FIXME: Do we need to apply Adjustment 1? (see: calc_..._adjust1())
def calc_pre_post_raw(selection="discard"):
    """Calculate raw agreement.
    """

    items = [Q_CODES[field] for field in R3_CORE_FIELDS] #Q1, ..., Q5
    pre_df = calc_precons_raw_agreement(items, selection=selection)


    d1_df = calc_preset_d1_parameter("raw-agreement")
    #post:  metrics.preset_d2()
    d2_df = calc_preset_d2_parameter("raw-agreement")

    out_df = pre_df.rename_axis(columns={"raw-agreement": "raw-agreement_PC"}).copy()
    extract_column(d1_df, out_df, "raw-agreement","_D1")
    extract_column(d2_df, out_df, "raw-agreement","_D2")

    return out_df


def calc_pre_post_kripp(output_filename = None, level="interval", selection="discard"):
    """_summary_

    Args:
        output_filename (_type_, optional): _description_. Defaults to None.
        level (str, optional): Level of measurement for Krippendorff's alpha. "interval" or "nominal". Defaults to "interval".
    """
    #pre: calc_precons_metric()
    items = [Q_CODES[field] for field in R3_CORE_FIELDS] #Q1, ..., Q5
    pre_df = calc_precons_krippendorff(items, selection=selection)

    parameter = "kripp-interval" if level == "interval" else "kripp-nominal"

    d1_df = calc_preset_d1_parameter(parameter)
    #post:  metrics.preset_d2()
    post_df = calc_preset_d2_parameter(parameter)

    #Check order
    assert list(pre_df["item"].values) == list(post_df["item"].values), "Items don't match."
    assert list(d1_df["item"].values) == list(post_df["item"].values), "Items don't match."

    result_df = pre_df.copy()

    #Select and (rename) desired columns
    if level == "interval":
        result_df["kripp-interval_d1"] = d1_df["kripp-interval"]
        result_df["kripp-interval_d2"] = post_df["kripp-interval"]
        result_df["percent_d1"] = result_df["kripp-interval_d1"] / result_df["interval-alpha"]
        result_df["percent_d2"] = result_df["kripp-interval_d2"] / result_df["interval-alpha"]
        out_columns = ["item", "interval-alpha", "kripp-interval_d1","kripp-interval_d2"]
    else:
        result_df["kripp-nominal_d1"] = d1_df["kripp-nominal"]
        result_df["kripp-nominal_d2"] = post_df["kripp-nominal"]
        out_columns = ["item", "nominal-alpha", "kripp-nominal_d1","kripp-nominal_d2",]
    print(result_df)

    if output_filename is not None:
        if level == "interval":
            output_df = result_df[out_columns] 
        else:
            output_df = result_df[out_columns] 
        write_table(output_df, output_filename)
        pass

    return result_df


def calc_pre_post_adjust1(level="interval", selection="discard"):
    items = [Q_CODES[field] for field in R3_CORE_FIELDS] #Q1, ..., Q5
    pre_df = calc_precons_krippendorff(items, selection=selection)

    parameter = "kripp-interval" if level == "interval" else "kripp-nominal"

    #TODO
    #user_df = study_auto_D2_vs_precons_df_users(selected_df, items=items, select_users=[username])

    d1_df = calc_preset_d1_parameter(parameter)
    #post:  metrics.preset_d2()
    post_df = calc_preset_d2_parameter(parameter)

    assert list(pre_df["item"].values) == list(post_df["item"].values), "Items don't match."
    assert list(d1_df["item"].values) == list(post_df["item"].values), "Items don't match."

    result_df = pre_df.copy()
    if level == "interval":
        result_df["kripp-interval_d1"] = d1_df["kripp-interval"]
        result_df["kripp-interval_d2"] = post_df["kripp-interval"]
        result_df["percent_d1"] = result_df["kripp-interval_d1"] / result_df["interval-alpha"]
        result_df["percent_d2"] = result_df["kripp-interval_d2"] / result_df["interval-alpha"]
        out_columns = ["item", "interval-alpha", "kripp-interval_d1","kripp-interval_d2"]
    else:
        result_df["kripp-nominal_d1"] = d1_df["kripp-nominal"]
        result_df["kripp-nominal_d2"] = post_df["kripp-nominal"]
        out_columns = ["item", "nominal-alpha", "kripp-nominal_d1","kripp-nominal_d2",]

    if level == "interval":
        output_df = result_df[out_columns] 
    else:
        output_df = result_df[out_columns] 
    return output_df




def calc_precons_likert():
    pre_df = calc_precons_krippendorff(["Q8","Q9"])
    print(pre_df)
    pass


def show_precons_metrics_table(output_filename = None):

    
    selected_df = get_selected_mcqs_stacked()
    items = [Q_CODES[field] for field in R3_CORE_FIELDS] #Q1, ..., Q5

    gwet_df = calc_precons_GwetsAC1(items, selected_df)
    kripp_df = calc_precons_krippendorff(items, selected_df)
    print(gwet_df)
    print()
    print(kripp_df)
    pass




def calc_pre_post_indiv(level="interval"):
    """Calculate Krippendorff's alpha for every expert versus the automatic reviewer
    """
    # See: study_auto_vs_precons()
    # But it should be modified to evaluate one user at a time

    selected_df = get_selected_mcqs_stacked()
    users = list(selected_df["username"].unique())
    items = ["Q1","Q2","Q3","Q4","Q5"]

    df = pd.DataFrame({"item": items})

    for i, username in enumerate(users, 1):
        #print("User:",username)
        user_df = study_auto_D2_vs_precons_df_users(selected_df, items=items, select_users=[username])
        pseudon = f"u{i}"
        df[pseudon] = user_df["interval-alpha"]
    print(df)
    return df



def compare_at_least_one(selection = "discard"):

    selected_df = get_selected_mcqs_stacked(selection=selection)
    print("entries:", len(selected_df))
    calculate_global_correction(selected_df, code_mask=True)


    df = pd.read_csv(DIS_MERGED_DATA_FILE_R3)
    df = df[df["users"] == 2]
    print("rdt exc:", len(df))
    
    
    calculate_global_correction(df, code_mask=True)

    incorr_df = df[~df["correct"]]

    #exercises = (incorr_df["exercise"].unique())
    exercises  = list(df["exercise"].unique())
    print("selected:", len(exercises))
    # for each exercise:


    agreed_mcqs = 0
    agreed_params = 0
    for exercise in exercises:
        # - check if there is agreement in any red-light
        ex_df = selected_df[selected_df["exercise"] == exercise]
        if len(ex_df) < 2:
            print("Skipping ", exercise)
            continue
            

        exc_aggred = 0
        for bfield in BOOL_FIELDS:
            assert len(ex_df[bfield].values) == 2, "Missing values"
            if len(ex_df[bfield].unique()) == 1:
                exc_aggred += 1

        if exc_aggred > 0:
            agreed_mcqs += 1
        agreed_params += exc_aggred


        # - check if there is agreement in any option

    print("aggred mcqs:", agreed_mcqs)
    print("aggred params:", agreed_params)
    average_agg = agreed_params / len(exercises)
    print("avg agreed per mcq:", average_agg)





