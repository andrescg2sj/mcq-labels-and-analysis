from dataclasses import dataclass

import pandas as pd
import plotly.graph_objects as go

from dataproc.round3.config import R3_CORE_FIELDS
from dataproc.round3.extended import DETAIL
from dataproc.round3.layout import DetailLog
from dataproc.reports.config import BOOL_FIELDS, Q_CODES, bool_field
from dataproc.reports.errormask import cc_mask_vector
from dataproc.utils import reverse_map


CODE_REQUIRED = True

REV_Q_CODES = reverse_map(Q_CODES)


def generate_mask_df(df : pd.DataFrame):
    """_summary_

    Args:
        df (pd.DataFrame): dataframe that contains an "exercise" column and a "code-correctness" column

    Returns:
        pd.DataFrame: a DataFrame that contains the mask vector as a column, and and an 'exercise' column.
    """
    mask = cc_mask_vector(df)
    mask_df = pd.DataFrame(index=df.index)
    mask_df["exercise"]  = df["exercise"]
    mask_df["code-correctness"] = mask
    return mask_df



def simple_green_light(data: pd.Series):
    """

    Args:
        - data (pd.Series): one column of data

    Returns:
        - One column of boolean values.
    """
    
    return  (data == 0)


def masked_green_light(field_series: pd.Series , ERROR_REQUIRED : pd.Series):
    return (field_series < 2) & (simple_green_light(field_series) ^ ERROR_REQUIRED) | ((field_series == 3) & (~CODE_REQUIRED))

def pseudocode_verification_gobal_corr(df: pd.DataFrame):


    #bool_fields = [bool_field(field) for field in fields]
    #for item in fields:

    for i in [1, 2, 3, 4]:
        item = f"Q{i}"
        field = REV_Q_CODES[item]
        df[f"GL{i}"] = simple_green_light(df[field])

    #Q5

    item = "Q5"
    
    field = REV_Q_CODES[item] #code-correctness

    mask_df = generate_mask_df(df)
    ERROR_REQUIRED = mask_df[field]

    df["GL5"] = masked_green_light(df[field], ERROR_REQUIRED)
    df["correct"] = df["GL1"] & df["GL2"] & df["GL3"] & df["GL4"]  & df["GL5"]
        
        

        



def calculate_global_correction(df : pd.DataFrame, fields=R3_CORE_FIELDS, code_mask = False, selected_fields : list = None):
    """

    
    El DataFrame es modificado añadiendo las columnas:
        - 'passed'
        - 'correct'
        
   Args:
        df (pd.DataFrame): Typically a merged dataframe.
        correct_mask (list): lista de campos (fields) que se usan para calcular la corrección.
            - Si es None, se se usan todos los "core fields" para calcular la corrección    
    """

    if code_mask:
        mask_df = generate_mask_df(df)

    # bool_field define parámetros correspondientes a cada uno de los campos.
    # Serían los equivalentes a la "luz verde"
    bool_fields = [bool_field(field) for field in fields]
    for item in fields:
        bool_param = bool_field(item)
        bool_value =simple_green_light(df[item])
        #if mask_df is not None and item in mask_df:
        if code_mask and item in mask_df:
            bool_value = bool_value ^ mask_df[item]
        df[bool_param] = bool_value

    if selected_fields is None:
        corr_columns =  bool_fields
    else:
        corr_columns = [bool_field(field) for field in selected_fields]

    df["passed"] = df[corr_columns].sum(axis=1)
    df["correct"] = (df["passed"] == len(corr_columns))




# No incluye referencia a `green_light`
def _OLD_calculate_global_correction(df, fields=R3_CORE_FIELDS, code_mask = False, selected_fields : list = None):
    """

    
    El DataFrame es modificado añadiendo las columnas:
        - 'passed'
        - 'correct'
        
   Args:
        correct_mask (list): lista de campos (fields) que se usan para calcular la corrección.
            - Si es None, se se usan todos los "core fields" para calcular la corrección    
    """

    if code_mask:
        mask_df = generate_mask_df(df)

    # bool_field define parámetros correspondientes a cada uno de los campos.
    # Serían los equivalentes a la "luz verde"
    bool_fields = [bool_field(field) for field in fields]
    for item in fields:
        bool_param = bool_field(item)
        bool_value = (df[item] == 0)
        #if mask_df is not None and item in mask_df:
        if code_mask and item in mask_df:
            bool_value = bool_value ^ mask_df[item]
        df[bool_param] = bool_value

    if selected_fields is None:
        corr_columns =  bool_fields
    else:
        corr_columns = [bool_field(field) for field in selected_fields]

    df["passed"] = df[corr_columns].sum(axis=1)
    df["correct"] = (df["passed"] == len(corr_columns))


@dataclass(frozen=True)
class ErrorDistribution:
    num_exercises: int
    x_categories: list
    y_values: list
    percent_values : list
    values_by_other: float


def log_errors(log : DetailLog, errors: dict, num_exercises : int):
    all_errors = sum(errors.values())
    sum_p_err = 0
    for bField in errors:
        perc_exc = errors[bField] *100 / num_exercises
        perc_err = errors[bField] *100 / all_errors
        sum_p_err += perc_err
        log.print(1, f"{bField}: {errors[bField]} errors")
        log.print(1,f"  ({perc_exc:.2f}% of all exercises)")
        log.print(1,f"  ({perc_err:.2f}% of all errors)")

    log.print(1, "all error percents: ", sum_p_err)


def count_field_errors(df : pd.DataFrame):
    """This method counts the number of errors (green lights off) for each field across a set of exercises.

    Args:
        df (pd.DataFrame): DataFrame with boolean indicators added.

    Returns:
        dictionary: assigns error items (in BOOL_FIELDS) to number of errors by (boolean) field.
    """
    errors = {}
    for bField in BOOL_FIELDS:
        #orig = original_field(item)
        errors[bField] = list(df[bField]).count(False)

    log_errors(DETAIL, errors, len(df))
    return errors



def error_distribution(df: pd.DataFrame):

    errors = count_field_errors(df)
    num_exercises = len(df)
    #error_perc = {key : (value*100 / total) for key, value in errors.items()}
    bFields = list(errors.keys())
    #x_categories = [original_field(item) for item in items]

    errors_by_exercise = list(len(bFields) - df["passed"])
    assert len(errors_by_exercise) == len(df), "Unexpected array size of errors_by_exercise"


    x_categories = bFields
    y_values = [errors[bFld] for bFld in bFields]
    percent_values = ["{:.2f}%".format(e*100/num_exercises) for e in y_values]
    return ErrorDistribution(num_exercises, x_categories, y_values, percent_values, errors_by_exercise)


def error_prop_bar_chart(error_dist: ErrorDistribution, title=None):
    labels = ["{} ({})".format(e,p) for e, p in zip(error_dist.y_values, error_dist.percent_values)]
    if title is None:
        go.Bar(x=error_dist.x_categories, y=error_dist.y_values, text=labels)
    return go.Bar(x=error_dist.x_categories, y=error_dist.y_values, text=labels,name=title)


def write_styled_table(html_table, file_obj):
    print("<html>", file=file_obj)
    print("""<head><style>
    table, th, td {
        border: 1px solid black;
    border-collapse: collapse;
    }
    </style></head>""", file=file_obj)
    print("<body>",file=file_obj)
    file_obj.write(html_table)
    print("</body></html>",file=file_obj)


def write_table(df: pd.DataFrame, output_filename, precision=3):
    table_html = df.to_html(index=False, float_format=lambda x:'{x:.{prec}f}'.format(x=x,prec=precision))
    with open(output_filename, "wt") as file_out:
        write_styled_table(table_html, file_obj=file_out)




