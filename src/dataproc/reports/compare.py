"""

Tools for comparing ratings.

"""

import os

import krippendorff
import pandas as pd

from sklearn.metrics import cohen_kappa_score

from dataproc.agreements import disparity_table
from dataproc.autorev.metrics import D1_PRESET_DATA
from dataproc.autorev.eotmetrics import retrieve_data
from dataproc.autorev.rameshmetrics import get_global_correction_from_Rfmt, inverse_qID, qID_from_excrp, reencode
from dataproc.interrater import calculate_krippendorff_for_item, get_reliability_data
from dataproc.quant.methods import McNemar, McNemar_contingency_table, exact_McNemar
from dataproc.reports.config import AUTOEVAL_D2_SOURCE_DATA
from dataproc.round3.basic import DATA_FILE_R3, FINAL_DATASET_EXERCISES, FINAL_DATASET_N
from dataproc.round3.config import R3_CORE_FIELDS
from dataproc.round3.extended import DIS_MERGED_DATA_FILE_R3
from dataproc.reports.common import _OLD_calculate_global_correction, calculate_global_correction, generate_mask_df, masked_green_light, simple_green_light
from dataproc.utils import load_list


def check_exercise_set(exercises):

    final_exercises = load_list(FINAL_DATASET_EXERCISES)
    assert set(exercises) == set(final_exercises), "Unexpected set of exercises."
    

def get_redundant_exercises(df: pd.DataFrame):
    """_summary_

    Args:
        df (pd.DataFrame): stacked LabeLearn exported data.
    """
    exercises = []
    for exercise in list(df["exercise"].unique()):
        exc_df = df[df["exercise"] == exercise]
        if len(exc_df["username"].unique()) > 1:
            exercises.append(exercise)
    return exercises



def get_selected_mcqs_stacked(selection = "discard"):
    """Returns a stacked DataFrame with only the MCQs that were selected for the study.
    """
    src_df = pd.read_csv(DATA_FILE_R3)
    
    
    
    if selection == "discard":
        df = pd.read_csv(DIS_MERGED_DATA_FILE_R3)

        
        redundant_df = df[df["users"] == 2]
        exercises = list(redundant_df["exercise"].unique())
        check_exercise_set(exercises)
    elif selection == "redundant":
        exercises = get_redundant_exercises(src_df)

    else:
        raise ValueError(f"Unexpected mode for MCQ selection: {selection}")

    
    return src_df[src_df["exercise"].isin(exercises)]

def check_data(df: pd.DataFrame):
    if len(df) == FINAL_DATASET_N*2:
        print(f"{len(df)} entries: OK")
    else:
        print(f"WARNING! {len(df)} entries. Expected: {FINAL_DATASET_N*2}")
        grouped_df = df.groupby("exercise")["exercise"].value_counts()
        #column_counts = df.groupby(target)[target].value_counts()
        print(grouped_df)
        counted_df = grouped_df.groupby(grouped_df).value_counts()
        print(counted_df)


def study_agreements():
    """_summary_

    Args:
        -
    """
    selected_df = get_selected_mcqs_stacked()
    check_data(selected_df)
    #print(selected_df[["exercise","quality"]])



    # Q1-Q5
    # exercise,enough-info,correct-answer,distinct-options,obviously-wrong,code-correctness

    # Q1
    # ¿Cuántos son distintos en 'enough-info'?
    disp_df = disparity_table(selected_df[["exercise", "enough-info"]], ["enough-info"])
    print("columns:", disp_df.columns, " entries:", len(disp_df))
    g = disp_df.groupby("enough-info")["enough-info"].value_counts()
    print(g)

    for item in R3_CORE_FIELDS:
        print("Item:", item)
        k = calculate_krippendorff_for_item(selected_df, item)
        #r_data = get_reliability_data()

    
def study_auto_vs_consensus():

    for item in AUTOEVAL_D2_SOURCE_DATA.keys():
        ref_col = AUTOEVAL_D2_SOURCE_DATA[item]["reference"]
        pred_col = AUTOEVAL_D2_SOURCE_DATA[item]["predicted"]
        if ref_col is not None:
        
            path = AUTOEVAL_D2_SOURCE_DATA[item]["path"]
            #data = retrieve_data(path, crit)    
            #matrix = [data["human"], data["auto"]]

            df = pd.read_csv(path)
            human_values = df[ref_col].values
            auto_values = df[pred_col].values
            matrix = [human_values, auto_values]

            nominal_alpha = krippendorff.alpha(reliability_data=matrix, level_of_measurement="nominal")
            print(f"{item}: Krippendorff's alpha for nominal metric: ",nominal_alpha)
            interval_alpha = krippendorff.alpha(reliability_data=matrix)
            print(f"   Krippendorff's alpha for interval metric: ", interval_alpha)
            kappa = cohen_kappa_score(human_values, auto_values)
            print(f"   Cohen's Kappa: ", kappa)

    
def green_light_from_evaluation(df : pd.DataFrame, crit_name : str, apply_mask : bool = False):
    """_summary_

    Args:
        df (pd.DataFrame): DataFrame that contains the columns: 'questionID' and crit_name
    
    Returns:
        pd.Series:
    """
    
    sr =pd.Series(df[crit_name].values, index=df["questionID"])
    #reencode as in LabeLearn
    llcode = reencode(sr, target="labelearn")

    if apply_mask:
        src_df = pd.DataFrame({"exercise": df["questionID"].apply(inverse_qID)})
        src_df["code-correctness"] = llcode
        mask_df = generate_mask_df(src_df)
        return masked_green_light(src_df["code-correctness"], mask_df["code-correctness"])
    return simple_green_light(llcode)



def get_green_light_dist(df: pd.DataFrame, crit_name:str, select_id : list = None, apply_mask : bool = False):
    """
    Returns:
        pd.Series: 
    """

    #data = retrieve_data(path, crit_num)
    #score = error_func(data["human"], data["auto"], "f1")
    sel_df = df
    if select_id is not None:
        sel_df = df[df["questionID"].isin(select_id)]
    assert len(sel_df) == FINAL_DATASET_N, "Wrong number of exercises"

    return green_light_from_evaluation(sel_df.sort_values("questionID"), crit_name, apply_mask = apply_mask)






def McNemar_D1_D2(exact = False):
    """Compare D1 and D2 results using McNemar's Test

    """
    
    exercises = load_list(FINAL_DATASET_EXERCISES)
    r_exercises = [qID_from_excrp(ex) for ex in exercises]


    #F1 en D1, Q1
    crit_num_d1 =6 
    #item = "Q1"
    stats =[]
    pvalues = []
    items = ["Q1","Q2","Q3","Q4","Q5"]

    path_d1 = D1_PRESET_DATA["path"]
    d1_df = pd.read_csv(path_d1)

    b = []
    c = []



    for item in items:

        #crit_name_d1 = AUTOEVAL_D2_SOURCE_DATA[item]["predicted"]
        crit_num_d1 = D1_PRESET_DATA["criteria"][item]
        print("criteria:", crit_num_d1)
        crit_name_d1 = f"auto {crit_num_d1}"


        d1_dist = get_green_light_dist(d1_df, crit_name_d1, r_exercises, apply_mask=(item == "Q5"))

        d1_true = list(d1_dist).count(True)
        d1_false = list(d1_dist).count(False)


        print("D1 True:", d1_true)
        print("D1 False:", d1_false)


        # -------------------------


        #D2, Q1
        path_d2 = AUTOEVAL_D2_SOURCE_DATA[item]["path"]
        d2_df = pd.read_csv(path_d2)
        #crit_num_d2 = SOURCE_DATA["Q1"]["criteria"]
        crit_name_d2 = AUTOEVAL_D2_SOURCE_DATA[item]["predicted"]
        d2_dist = get_green_light_dist(d2_df, crit_name_d2, r_exercises, apply_mask=(item == "Q5"))

        d2_true = list(d2_dist).count(True)
        d2_false = list(d2_dist).count(False)


        print("D2 True:", d2_true)
        print("D2 False:", d2_false)

        table = McNemar_contingency_table(d1_dist, d2_dist)
        b.append(table[0][1])
        c.append(table[1][0])

        if exact:
            stat, p_value = exact_McNemar(table)
            #pvalues.append(p_value)
        else:
            stat, p_value = McNemar(table)
        stats.append(stat)
        pvalues.append(p_value)
            
    if exact:
        stats_col = "min_b_c"
        
    else:
        stats_col = "chi2"
    df = pd.DataFrame(index=items, data={stats_col:stats,"p_value":pvalues, "b":b,"c":c })

    return df
        





def Holms_correction(df: pd.DataFrame,  target_alpha = 0.05):
    """_summary_

    Args:
        df (pd.DataFrame): Should have the columns 'item' and 'p_value'
        target_alpha (float, optional): _description_. Defaults to 0.05.
        pvcol (str, optional): _description_. Defaults to "p_value".

    Returns:
        _type_: _description_
    """

    
    df = df.sort_values("p_value")
    #print(df)
    rejected = []
    for rank, row in enumerate(df.itertuples(), 1):
        HB = target_alpha / (len(df) - rank + 1)
        #print("HB:", HB)
        #p_value = row[i].values[0]
        #print("pv:", row.p_value)
        if row.p_value > HB:
            #not rejected
            return rejected
        rejected.append(row.item)
    return rejected


# ------------------------------------------------------


def consensus_distribution():
    #load dataframe
    # buscamos la columna "correct" del dataframe "por defecto"
    df = pd.read_csv(DIS_MERGED_DATA_FILE_R3)
    df = df[df["users"] == 2]

    # calculate errors
    calculate_global_correction(df, code_mask = True)

    
    # create series
    #Note: in McNemar_D1_D2, the index are Ramesh - encoded exercise names.
    df["questionID"] = df["exercise"].apply(qID_from_excrp)
    crit_name = "correct"
    df = df.sort_values("questionID")
    sr =pd.Series(df[crit_name].values, index=df["questionID"])

    return sr


def compare_consensus_D2(selected_fields : list = None):
    
    # consensus -> consensus_distribution()

    # D2 -> python -m dataproc.autorev.metrics global d2

    #TODO: ver calc_global_d2():
    # ver si hay que reorganizar el orden de llamadas

    #human_df, auto_df = get_d2_global_correction(df, selected_fields=selected_fields)

    #human_df = human_df.sort_values("exercise")
    #auto_df = auto_df.sort_values("exercise")

    pass


