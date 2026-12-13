"""

General Metrics

"""

import argparse
import os


#from irrCAC.datasets import raw_4raters
from irrCAC.raw import CAC

from sklearn.metrics import cohen_kappa_score, f1_score, matthews_corrcoef, balanced_accuracy_score
import krippendorff

from dataproc.autorev.rameshmetrics import check_qID_list, get_global_correction_from_Rfmt, global_stats_from_Rfmt, qID_from_excrp, select_relevant
from dataproc.quant.methods import McNemar_contingency_table, exact_McNemar
from dataproc.reports.config import AUTOEVAL_D2_SOURCE_DATA, AUTOEVAL_PATH
from dataproc.autorev.eotmetrics import REVLEARN_SCORES, extract_results
import pandas as pd

from dataproc.reports.common import _OLD_calculate_global_correction
from dataproc.round3.basic import FINAL_DATASET_EXERCISES
from dataproc.utils import load_list, separator

import os


D1_PRESET_DATA = {"path":  "data/model_labels/D1/evaluation.csv",
                  "criteria": {"Q1": 6, "Q2":7, "Q3":8, "Q4":9, "Q5":10} 
}








def calculate_GwetAC1_prediction(df: pd.DataFrame, reference_col :str, predicted_col:str):
    """Calculates the Gwet's AC1 value for a reference and predicted datasets.

    Args:
        df (pd.DataFrame): DataFrame that contains the reference and predicted data in different columns
        reference_col (str): Name of the column that contains reference data (gold labels).
        predicted_col (str): Name of the column that contains predicted data.

    Returns:
        float: Gwet's AC1 value
    """

    cac = CAC(df[[reference_col, predicted_col]])


    gwet = cac.gwet()
    #print(gwet)
    cvalue = gwet["est"]["coefficient_value"]
    #print(cvalue)
    return cvalue

def calculate_GwetsAC1(path, crit_num):
    df = pd.read_csv(path)
    df = df.set_index(["questionID"])

    #columns = [f"criteria {crit_num}", f"auto {crit_num}"]
    ref_col = f"criteria {crit_num}"
    pred_col = f"auto {crit_num}"
    return calculate_GwetAC1_prediction(df, ref_col, pred_col)


def contingency_table(df : pd.DataFrame, crit_num : int):
    """_summary_

    Args:
        df (pd.DataFrame): _description_
        crit_num (int): _description_
    """

    
    categories = [str(val) for val in df[f"criteria {crit_num}"].unique()]
    print(categories)



    pass



def calculate_Cohen(path, crit_num):
    df = pd.read_csv(path)
    #contingency_table(df)

    kappa = cohen_kappa_score(df[f"criteria {crit_num}"].values, df[f"auto {crit_num}"].values)
    print(f"   Cohen's Kappa: ", kappa)
    return kappa
    #...






def calculate_score(path, crit_num: int, parameter: str):
    if parameter in REVLEARN_SCORES:
        return extract_results(path, crit_num, parameter)

    if parameter == "GwetsAC1":
        return calculate_GwetsAC1(path, crit_num)
    
    if parameter == "Cohen":
        calculate_Cohen(path, crit_num)
        return
    #    pass
    raise NotImplementedError(f"Mode: {parameter}")




def calc_prediction_parameter(parameter : str, df : pd.DataFrame, reference_col, prediction_col):

    if parameter == "GwetsAC1":
        gwet = calculate_GwetAC1_prediction(df, reference_col, prediction_col)
        return gwet

    elif parameter == "Cohen":
        kappa = cohen_kappa_score(df[reference_col].values, df[prediction_col].values)
        return kappa

    elif parameter == "f1":
        return f1_score(df[reference_col].values, df[prediction_col].values, average="weighted")

    elif parameter == "f1macro":
        return f1_score(df[reference_col].values, df[prediction_col].values, average="macro")

    elif parameter == "mcc":
        return matthews_corrcoef(df[reference_col].values, df[prediction_col].values)

    elif parameter == "ba":
        return balanced_accuracy_score(df[reference_col].values, df[prediction_col].values)
        pass
    elif parameter == "kripp-nominal":
        reliability_data = [df[reference_col].values, df[prediction_col].values]
        return krippendorff.alpha(reliability_data=reliability_data, level_of_measurement="nominal")

    elif parameter == "kripp-interval":
        reliability_data = [df[reference_col].values, df[prediction_col].values]
        return krippendorff.alpha(reliability_data=reliability_data, level_of_measurement="nominal")

    elif parameter == "raw-agreement":
        return list(df[reference_col] == df[prediction_col]).count(True) / len(df)

    raise ValueError("Unknown paramter:" + parameter)



def get_col_names(item: dict):
    """Get reference and prediction column names

    Args:
       
        item (dict): Each item in D2_PRESETS
    """
    ref_col = f"criteria {item['criteria']}"
    pred_col = f"auto {item['criteria']}"
    if "auto" in item.keys():
        pred_col = item['auto']
        if type(item['auto']) == int:
            pred_col = f"auto {item['auto']}"

    return ref_col, pred_col


def calc_preset_d2_parameter(parameter : str, decimals: int = None):
    df = None
    results = []
    items = list(AUTOEVAL_D2_SOURCE_DATA.keys())

    for item in items:


        if "path" in AUTOEVAL_D2_SOURCE_DATA[item]:
            df = pd.read_csv(AUTOEVAL_D2_SOURCE_DATA[item]["path"])

        #ref_col, pred_col = get_col_names(item)
        ref_col = AUTOEVAL_D2_SOURCE_DATA[item]["reference"]
        pred_col = AUTOEVAL_D2_SOURCE_DATA[item]["predicted"]
        value = calc_prediction_parameter(parameter, df, ref_col, pred_col)
        results.append(value)



    return pd.DataFrame({"item":items, parameter: results})
        

#TODO: remove decimals
def calc_preset_d1_parameter(parameter, decimals : int = None):
    
    #data = DATA_PRESETS["d1"]

    df = pd.read_csv(D1_PRESET_DATA["path"])

    #print("Parameter: ", parameter)
    results = []

    items = D1_PRESET_DATA["criteria"].keys()
    for item in items:
        crit_num = D1_PRESET_DATA["criteria"][item]
        ref_col = f"criteria {crit_num}"
        pred_col = f"auto {crit_num}"
        value = calc_prediction_parameter(parameter, df, ref_col, pred_col)
        results.append(value)

    return pd.DataFrame(data={"item":items, parameter: results})



def build_D2_Rfmt_dataframe():
    out_df = None
    items = list(AUTOEVAL_D2_SOURCE_DATA.keys())


    for i, item in enumerate(items, 6):


        if "path" in AUTOEVAL_D2_SOURCE_DATA[item]:
            df = pd.read_csv(AUTOEVAL_D2_SOURCE_DATA[item]["path"])

        if out_df is None:
            out_df = pd.DataFrame()
            out_df["questionID"] = df["questionID"]
        else:
            if pd.Series.any(out_df["questionID"] != df["questionID"]):
                print("Exercise order is different")


        ref_col = AUTOEVAL_D2_SOURCE_DATA[item]["reference"]
        pred_col = AUTOEVAL_D2_SOURCE_DATA[item]["predicted"]

        out_df[f"criteria {i}"] = df[ref_col]
        out_df[f"auto {i}"] = df[pred_col]
       
        ##value = calc_prediction_parameter(parameter, df, ref_col, pred_col)
        ##results.append(value)
        #TODO
    #print(out_df)

    #Select dataset.
    out_df = select_relevant(out_df)
    return out_df


def calc_global_d1():
    #out_df = build_D2_Rfmt_dataframe()
    df = pd.read_csv(D1_PRESET_DATA["path"])

    print("Selected items:", len(df))

    #double-check
    if not check_qID_list(list(df["questionID"].values)):
        print("Unexpected exercise list.")

    global_stats_from_Rfmt(df)
    print("================")
    exercises = load_list(FINAL_DATASET_EXERCISES)
    questionIDs = [qID_from_excrp(e) for e in exercises]
    df = df[df["questionID"].isin(questionIDs)].copy()
    print("Selected items:", len(df))
    global_stats_from_Rfmt(df)




def calc_global_d2():

    out_df = build_D2_Rfmt_dataframe()

    print("Selected items:", len(out_df))

    #double-check
    if not check_qID_list(list(out_df["questionID"].values)):
        print("Unexpected exercise list.")
        

    global_stats_from_Rfmt(out_df)
    pass


def load_final_D1_dataframe():
    df = pd.read_csv(D1_PRESET_DATA["path"])
    exercises = load_list(FINAL_DATASET_EXERCISES)
    questionIDs = [qID_from_excrp(e) for e in exercises]
    df = df[df["questionID"].isin(questionIDs)]
    return df

def Cohen_global_D1():

    df = load_final_D1_dataframe()
    print("Selected rows:", len(df))
    human_df, auto_df = get_global_correction_from_Rfmt(df)
    kappa = cohen_kappa_score(human_df[f"correct"].values, auto_df[f"correct"].values)
    print(f"Cohen's Kappa: ", kappa)


def Cohen_global_D2():

    df = build_D2_Rfmt_dataframe()

    #double-check
    if not check_qID_list(list(df["questionID"].values)):
        print("Unexpected exercise list.")
        
    print("Selected rows:", len(df))
    human_df, auto_df = get_global_correction_from_Rfmt(df)
    kappa = cohen_kappa_score(human_df[f"correct"].values, auto_df[f"correct"].values)
    print(f"Cohen's Kappa: ", kappa)

    pass


def global_McNemar_D1D2():
    d1_df = load_final_D1_dataframe()
    d2_df = build_D2_Rfmt_dataframe()

    human_d1_df, auto_d1_df = get_global_correction_from_Rfmt(d1_df)
    human_d2_df, auto_d2_df = get_global_correction_from_Rfmt(d2_df)

    # checks: human "correct" should be equal
    assert pd.Series.all(human_d1_df["correct"] == human_d2_df["correct"]), "Human ratings are not equal."

    d1_sucess = human_d1_df["correct"] == auto_d1_df["correct"]
    d2_sucess = human_d2_df["correct"] == auto_d2_df["correct"]

    table = McNemar_contingency_table(d1_sucess, d2_sucess)
    stat, p_value = exact_McNemar(table)
    print("p-value:", p_value)
    

def global_McNemar_Baseline_D2():
    d2_df = build_D2_Rfmt_dataframe()

    human_d2_df, auto_d2_df = get_global_correction_from_Rfmt(d2_df)


    baseline = pd.Series(data=[False]*len(d2_df), name="correct", index=human_d2_df.index)
    d1_sucess = human_d2_df["correct"] == baseline
    d2_sucess = human_d2_df["correct"] == auto_d2_df["correct"]

    table = McNemar_contingency_table(d1_sucess, d2_sucess)
    stat, p_value = exact_McNemar(table)
    print("p-value:", p_value)



def execute_preset(name, parameter, decimals = None):
    if name == "d2":
        calc_preset_d2_parameter(parameter, decimals=decimals)
        return
    elif name == "d1":
        calc_preset_d1_parameter(parameter, decimals=decimals)
        return

def table(output_filename = None):
    #La Kappa de Cohen,  el Coeficiente de Correlación de Matthews, la exactitud equilibrada (balanced accuracy) la F1 macro y la F1 ponderada
    for parameter in ["Cohen","MCC","ba","f1macro","f1"]:
        pass

        

if __name__ == "__main__":

    selected_formatter = argparse.ArgumentDefaultsHelpFormatter
    parser = argparse.ArgumentParser(formatter_class=selected_formatter)
    subparsers = parser.add_subparsers(dest="subcommand")
    parser_sc = subparsers.add_parser("score", help="Prediction scores")
    parser_sc.add_argument("path", help=".csv file or folder containing it.")
    parser_sc.add_argument("criteria", type=int, help="Criteria number")
    parser_sc.add_argument("-p", "--parameter", choices=REVLEARN_SCORES +["GwetsAC1","Cohen"], default="GwetsAC1")
    parser_ps = subparsers.add_parser("preset", help="Show calculations of pre-configured set of values", formatter_class=selected_formatter)
    parser_ps.add_argument("name", help="Name of the preset")
    parser_ps.add_argument("-d", "--decimals", type=int, help="Number of decimal places.") 
    parser_ps.add_argument("-p", "--parameter", choices=REVLEARN_SCORES +["GwetsAC1","Cohen", "f1macro", "mcc", "ba"], 
                           default="GwetsAC1", help="""
                                                    mcc: Mathew's Correlation Coefficient
                                                    ba: balanced accuracy
                                                    """)
    #parser_tb = subparsers.add_parser("tabl", help="Show table")
    parser_gb = subparsers.add_parser("global", help="Compare review data")
    parser_gb.add_argument("preset", choices=["d1","d2","d1d2","bld2"], help="Preset name") 
    parser_gb.add_argument("-p", "--parameter", choices=["correction","Cohen","McNemar"], default="correction", help="Preset name") 



    #parser_ps.formatter_class = argparse.RawDescriptionHelpFormatter
    

    args = parser.parse_args()

    if args.subcommand == "score":
        value = calculate_score(args.path, args.criteria, args.parameter)
        print("Value:", value)
    elif args.subcommand == "preset":
        execute_preset(args.name, args.parameter,decimals=args.decimals)
    #elif args.subcommand == "table":
    elif args.subcommand == "global":
        if args.parameter == "correction":
            if args.preset == "d1":
                calc_global_d1()
            elif args.preset == "d2":
                calc_global_d2()
        elif args.parameter == "Cohen":
            if args.preset == "d1":
                Cohen_global_D1()
            elif args.preset == "d2":
                Cohen_global_D2()
        elif args.parameter == "McNemar":
            if args.preset == "d1d2":
                global_McNemar_D1D2()
            elif args.preset == "bld2":
                global_McNemar_Baseline_D2()
        
        pass


    

