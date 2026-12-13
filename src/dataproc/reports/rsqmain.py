import argparse
import os

import numpy as np
import pandas as pd

import plotly.express as px
import plotly.graph_objects as go

from sklearn import linear_model
from scipy.stats import ttest_ind

from dataproc.autorev.metrics import Cohen_global_D1
from dataproc.matrices import print_matrix
from dataproc.round3.analysis.issues import study_linear_regression
from dataproc.round3.basic import DATA_FILE_R3
from dataproc.round3.charts import all_defects_histograms, plot_linear_regression, show_defects_correlation, show_defects_correlation_ic
from dataproc.round3.config import R3_CORE_FIELDS
from dataproc.round3.extended import DETAIL, SOLVED_PATH_R3, load_r3_merged_reviews_red, load_r3_redundant_reviews
from dataproc.round3.layout import PLOT_PARAMS
from dataproc.round3.layout import AXES_TITLE_SIZE
from dataproc.round3.layout import BAR_LABEL_SIZE
from dataproc.round3.merge import exercise_ref_tail
from dataproc.reports.common import ErrorDistribution, _OLD_calculate_global_correction, calculate_global_correction, error_distribution, error_prop_bar_chart, write_table
from dataproc.reports.compare import Holms_correction, McNemar_D1_D2, study_agreements, study_auto_vs_consensus
from dataproc.reports.config import BOOL_FIELDS, R3_BRIEF_OPTIONS, RAMESH_FIELDS
from dataproc.reports.dist import show_option_distribution
from dataproc.reports.pipelines import compare_pipelines
from dataproc.reports.preconsmtr import calc_pre_post_kripp, calc_pre_post_indiv, calc_pre_post_raw, calc_precons_grenlight_kripp, calc_precons_likert, calc_precons_krippendorff, compare_at_least_one, show_precons_metrics_table, study_auto_vs_precons
from dataproc.reports.rsq5 import RSQ5_technical_errors_by_difficulty, RSQ5b_technical_errors_by_difficulty
from dataproc.utils import get_timestamp
from report.tables import Table

from scipy.stats import chi2_contingency, pearsonr

RSQ_HELP = """

RSQs:

1. ¿Cuál es la calidad de las MCQs generadas por la IA para una asignatura de programación en primer curso del grado de ingeniería? 
2. ¿Qué proporción de MCQs correctos se generan?
3. ¿Cuáles son los errores que más comete la IA a la hora de generar MCQs?
4. Cuando hay más de un error, ¿qué combinación de errores se suelen dar?
5. ¿Es la IA más propensa a cometer errores técnicos (Q2, Q5) a medida que aumenta la dificultad (Q8) de la pregunta solicitada?
6. ¿En qué medida la ambigüedad en la redacción (Q7) afecta a la percepción de la calidad general (Q9) de la pregunta, independientemente de si la respuesta es técnicamente correcta?
7. ¿Qué proporción de preguntas generadas se consideran "listas para usar" (Alta/Muy alta calidad en Q9 y Correctas en Q1-Q5) sin necesidad de intervención humana? Añadir también el análisis por nivel de dificultad.
8. ¿Es la presencia de errores de código (Q5) el factor que más penaliza la calificación de "Calidad" (Q9) por parte de los expertos, o influye más la falta de claridad (Q7)?
9. 

"""

RAMESH_ITEM_TITLES = [RAMESH_FIELDS[field] for field in R3_CORE_FIELDS]


QUALITY_MAX = 4



def correlation(q_A, q_B):
    """_summary_

    Args:
        q_A (_type_): Number of rubric question (1 ... 9)
        q_B (_type_): Number of rubric question (1 ... 9)
    """


def correlation_Q9_Q6_7(df, param):
    """First question
    'Correlación entre Q9 y Q6-Q7 debería darse una correlación entre estas preguntas. 
    Esto nos permitirá saber si las personas evaluadoras han relacionado Q6 y Q7 
    con preguntas que miden la calidad de la pregunta.'

    """

    print(f"R: Q9-{param}")
 
    #TODO: reencode questions
    field = {"Q6": "appropriateness", "Q7": "clarity"}[param]
    model = study_linear_regression(df,field, "quality")
    plot_linear_regression(df,model, field, "quality", 
                           scatter_params={"type":"bubbles", "multiplier": 1})


def RSQ1_calculate_quality(df):

    #calculate correctness
    #- Reencode Q1-Q5 as boolean

    _OLD_calculate_global_correction(df, code_mask=True)
    count_correct = list(df["correct"]).count(True)
    perc_corr = count_correct *100 / len(df) 
    print(f"correct: {count_correct}/{len(df)} ({perc_corr:.1f}%)")

    print()
    print("== Correct ==")
    #seleccionar correctas
    corr_df = df[df["correct"]]
    assert len(corr_df) < len(df)

    #calcular calidad media
    mean_quality = np.mean(corr_df["quality"]) 
    print(f"quality: {mean_quality:.2f}")

    # Agrupar por nivel de dificultad
    diff_grp = corr_df.groupby("difficulty") 
    count = diff_grp["difficulty"].value_counts()
    print(count)
    qual_df = diff_grp["quality"].mean()
    #diff_df.reset_index()
    #diff_df.rename(columns={0, "difficulty"})

    table_df = pd.DataFrame(qual_df)
    table_df["count"] = count
    with open("out/report/qual-table.html", "wt") as file_out:
        html_table = table_df.to_html()
        file_out.write(html_table)

    print(table_df)

    if PLOT_PARAMS["image_output"] == "browser":
        #total = sum(qual_df.values)
        text = ["{:.02f}".format(q) for q in qual_df.values]
        
        fig = px.bar(x=qual_df.index, y=qual_df.values, text=text)
        fig.update_layout(xaxis_title="difficulty", yaxis_title="quality",font=dict(size=BAR_LABEL_SIZE))
        fig.update_xaxes(title_font_size=AXES_TITLE_SIZE)
        fig.update_yaxes(title_font_size=AXES_TITLE_SIZE)
        fig.show()



    return df


def separate_error_percent(df):

    #cf. round3.extended.show_defect()
    
    counts = pd.DataFrame(index=[0,1,2,3,4])
    # percent of 
    for item in R3_CORE_FIELDS:
        column_counts = df.groupby(item)[item].value_counts()
        counts[item] = column_counts

        print("item")
        print(" sum:", column_counts.sum()) 
        # 
        pass
    pass
    print(counts)




def plot_error_proportion(error_dist: ErrorDistribution):

        #fig = px.bar(x=x_categories, y=y_values, text=labels)
        fig = go.Figure(error_prop_bar_chart(error_dist))

        fig.update_layout(xaxis_title="Tipo de error", 
                          yaxis_title="Número de ejercicios")
        #fig.update_layout(font=dict(size=BAR_LABEL_SIZE))
        fig.update_xaxes(title_font_size=AXES_TITLE_SIZE)
        fig.update_yaxes(title_font_size=AXES_TITLE_SIZE)
        fig.show()



def RSQ3_error_proportion(df : pd.DataFrame, write_table = True):
    _OLD_calculate_global_correction(df, code_mask=True)

    # porcentaje de ejercicios que tienen el error 'e'
    # a) error único.
    # para cada indicador

    err_dist = error_distribution(df)
    #x_categories, y_values, percent_values= error_distribution(df)
    # gráfico de barras. Porcentaje de cada error respecto del nº de ejercicios
    if PLOT_PARAMS["image_output"] == "browser":
        
        #bar_df = pd.DataFrame(data={"error_type": x_categories, "percent" : y_values})
        #fig = px.bar(bar_df, x="error type", y="percent")
        #fig = px.bar(bar_df, x="error_type", y="percent")
        plot_error_proportion(err_dist)

    if write_table:
        #tabla
        table = Table(names=["Tipo de error", "Número de ejercicios", "porcentaje"])
        #for i in range(len(items)):
        #table.add_rows([[x_categories[i],y_values[i], percent_values[i]]])
        table.add_rows([[cat, errors, percent] for cat, errors, percent in 
                        zip(err_dist.x_categories, err_dist.y_values, err_dist.percent_values)])
        with open("out/report/errors-table.html", "wt") as file_out:
            html_table = table.to_html()
            file_out.write(html_table)

    




def group_data(df, fields):
    part_dfs = []
    #Absolute amount graph
    for item in fields:
        counts = df.groupby(item)[item].value_counts()
        #print(item)
        #print(sub_df)
        print(counts)


        sub_df = pd.DataFrame({"count": counts})
        total = sub_df["count"].sum()
        assert total == len(df)
        sub_df["percent"] = ["{:.2f}%".format(x* 100 / total) for x in sub_df["count"].values]
        #sub_df["percent"] = sub_df["count"] * 100 / total
        #sub_df["item"] = [item]* len(sub_df)
        part_dfs.append(sub_df)
    
    #Show Ramesh
                    
    #Concatenate grouped data (and add titles)
    #full = pd.concat(part_dfs, keys=RAMESH_ITEM_TITLES)
    full = pd.concat(part_dfs, keys=["Q%d" % n for n in range(1,len(part_dfs)+1)])


    #full.columns.rename("b1", level=1)
    full.index.names =["item", "option"]
    return full 


def group_options(df):
    """Create a new table where answers are grouped by option

    Args:
        df (pd.DataFrame): _description_

    Returns:
        _type_: _description_
    """
    return group_data(df, R3_CORE_FIELDS)

def group_green_lights(df : pd.DataFrame):
    
    _OLD_calculate_global_correction(df, code_mask=True)
    return group_data(df, BOOL_FIELDS)



def show_group_bars(plot_df: pd.DataFrame, color_item : str, color_code : dict, show_correct : bool = False):




    #long_df = pd.concat(part_dfs)
    fig = px.bar(plot_df, x="item",y="count", color=color_item,text="percent", color_discrete_map=color_code)
    #xaxis_title="difficulty", yaxis_title="quality"
    fig.update_layout(font=dict(size=BAR_LABEL_SIZE))
    fig.update_xaxes(title_font_size=AXES_TITLE_SIZE)
    fig.update_yaxes(title_font_size=AXES_TITLE_SIZE)
    fig.update_layout()

    if PLOT_PARAMS["image_output"] == "browser":
        fig.show()
    elif PLOT_PARAMS["image_output"] == "file":
        output_folder = "out/images"
        ts = get_timestamp()
        fig.write_image(os.path.join(output_folder,f"group-bars-{ts}.svg"))

def RSQ3b_error_proportion_detailed(df : pd.DataFrame, show_correct = False):

    full = group_options(df)

    #print(full)
    #grouped = stacked.groupby()
    plot_df = full.reset_index()

    plot_df["option"] = plot_df["option"].apply(str)
    if not show_correct:
        plot_df = plot_df[plot_df["option"] != "0"]
    print(plot_df)


    show_group_bars(plot_df, 
                    color_item = "option",
                    color_code = {"0": "#00c000","1":"#a00000", "2":"#C00080","3":"#C04000"},
                    show_correct=show_correct)

    pass

def RSQ3c_error_proportion_detailed(df : pd.DataFrame):
    """Mostrar distribución de opciones, indicando en verde las que que generan "luz verde", y rojo las que no.
    Q5 es más compleja, porque distintas opciones pueden activar o no la "luz verde", así que hay que mostrar distintas tonalidades.


    Args:
        df (pd.DataFrame): _description_
    """

    _OLD_calculate_global_correction(df, code_mask=True)
    code = list(df["code-correctness"].values)
    b_code = list(df["b_code-correctness"].values)
    ccode2 = []
    values = ["0T", "1T","0F","1F","2F","3F"]
    for a,b in zip(code,b_code):
        value = str(a)+str(b)[:1]
        assert value in values, f"Unexpected value: {value}"
        ccode2.append(value)  
    df["ccode-2"] = ccode2
    
    fields = R3_CORE_FIELDS.copy()
    i = fields.index("code-correctness")
    fields[i] = "ccode-2"
    full = group_data(df, fields)

    #print(full)
    #grouped = stacked.groupby()
    plot_df = full.reset_index()

    plot_df["option"] = plot_df["option"].apply(str)
    #plot_df = plot_df[plot_df["option"] != "0"]
    print(plot_df)

    #re-order Q5
    q5_df = plot_df[plot_df["item"] == "Q5"]
    rest_df = plot_df[plot_df["item"] != "Q5"]
    print("Q5 items:", len(q5_df))
    values_order  = {key: i for i,key in enumerate(values)}
    #q5_df.sort_values(by=['option'], key=lambda opt: values.index(opt)) # see group_data()
    q5_df.sort_values(by=['option'], key=lambda x: x.map(values_order),inplace=True) # see group_data()
    plot_df2 = pd.concat([rest_df, q5_df])


    show_group_bars(plot_df2, 
                    color_item = "option",
                    color_code = {"0": "#00c000","1":"#a00000", "2":"#C00080","3":"#C04000",
                                 "0T": "#00c000","1T": "#008000",
                                 "0F": "#ff0000", "1F":"#800000", "2F":"#C00080","3F":"#C04000"},
                    show_correct=True)

    pass



def RSQ3d_green_light_proportion(df : pd.DataFrame):

    full = group_green_lights(df)
    #print(full)
    #grouped = stacked.groupby()
    plot_df = full.reset_index()
    plot_df["option"] = plot_df["option"].apply(str)
    print(plot_df)



    show_group_bars(plot_df, 
                    color_item = "option",
                    color_code = {"True": "#00c000","False":"#C00000"})



    pass






def RSQ4_error_combinations(df, ci=False):
    #defects_correlation(df, fields=R3_CORE_FIELDS)
    if not BOOL_FIELDS[0] in df:
        _OLD_calculate_global_correction(df, code_mask=True)

    wrong_df = df[df["correct"] == False]
    print("Preguntas incorrectas:", len(wrong_df))

    if ci:
        show_defects_correlation_ic(wrong_df, BOOL_FIELDS, gray_scale=True)
    else:
        show_defects_correlation(wrong_df, BOOL_FIELDS, gray_scale=True)

    pass


def technical_errors_by_difficulty(df):
    # Q2

    # clasificar por dificultad (media?)
    count = df.groupby("difficulty")["correct-answer"].value_counts()
    full = pd.DataFrame({"count": count})
    plot_df = full.reset_index()
    plot_df = plot_df[plot_df["correct-answer"] != 0]
    print(plot_df)
    fig = px.bar(plot_df, x="difficulty",y="count", color="correct-answer")
    fig.show()



def RSQ6_clarity_quality(df, plot_type=""):
    """_summary_

    independent: clarity (Q7)
    dependent: quality (Q9)

    Args:
        df (_type_): _description_
    """

    #model = study_linear_regression(df,"quality", "clarity")
    #plot_linear_regression(df,model, "clarity", "quality", scatter_type=plot_type)

    _OLD_calculate_global_correction(df, code_mask=True)

    df["n_clarity"] = [1 - int(x)/2 for x in df["clarity"].values]

    corr_df = df[["n_clarity", "quality"]].corr(method="spearman")
    print(corr_df)


def complete_index(series : pd.Series, max_value : int):
    new_index = []
    new_values = []

    for i in range(QUALITY_MAX*2+1):
        index = i/2
        if not index in list(series.index.values):
            new_index.append(index)
            new_values.append(0)
    if len(new_index) > 0:
        series = pd.concat([series, pd.Series(data=new_values, index=new_index)])
        series.sort_index(inplace=True)

    return series



def show_quality_details(correct_df):
    """
    Utility function to explore some details
    """
    print("==============")
    print("Quality: 3")
    q3 = correct_df[correct_df["quality"]==3]

    exercises = list(q3["exercise"].values)
    print("Exercises:", [exercise_ref_tail(e) for e in exercises])
    #print("Columns:", list(df.columns))
    
    #q3_data = df[df["exercise"].isin(exercises)]
    #print("Q3: Quality")
    #print(q3_data["quality"])

    src_df = pd.read_csv(DATA_FILE_R3)
    selected_df = src_df[src_df["exercise"].isin(exercises)]
    print(selected_df[["exercise","quality"]])


def RSQ7_ready_to_use(df, quality_threshold = 2):
    
    # Q1-Q5 OK
    _OLD_calculate_global_correction(df, code_mask=True)
    count_correct = list(df["correct"]).count(True)
    perc_corr = count_correct *100 / len(df) 
    print(f"correct: {count_correct}/{len(df)} ({perc_corr:.1f}%)")

    correct_df = df[df["correct"]]
    assert len(correct_df) == count_correct

    print("==Distribution by quality==")
    qual_df = correct_df.groupby("quality")["quality"].value_counts()
    # fill range
    qual_df = complete_index(qual_df, QUALITY_MAX)
    print(qual_df)
    show_quality_details(correct_df)

    
    useable_df = correct_df[correct_df["quality"] >= quality_threshold]
    perc_usb = len(useable_df) *100 / len(df) 
    print(f"Ready to use: {len(useable_df)}/{len(df)} ({perc_usb:.1f}%)")

    # Análisis por nivel de dificultad
    grouped = useable_df.groupby("difficulty")["difficulty"].value_counts()
    print(grouped)


def RSQ8_quality_factors(df):

    _OLD_calculate_global_correction(df, code_mask=True)

    #Q5: 1: correcta, 0: error
    df["n_code-correctness"] = [int(x) for x in df["b_code-correctness"].values]
    #Q7: 1: buena calidad
    df["n_clarity"] = [1 - int(x)/2 for x in df["clarity"].values]
    assert max(df["n_clarity"].values) <= 1, "Máximos fuera de rango"
    assert min(df["n_clarity"].values) >= 0, "Mínimos fuera de rango"

    X = df[["n_code-correctness", "n_clarity"]]
    y = df["quality"]

    regr = linear_model.LinearRegression()
    regr.fit(X, y) 

    print("Coeficientes: ", regr.coef_) 
    print("Ordenada en el origen: ", regr.intercept_) 
    
    result_cc = pearsonr(X["n_code-correctness"], y)
    print(f"correlation: n_code-correctness - quality: {result_cc.statistic}, p-value: {result_cc.pvalue}")
    result_cl = pearsonr(X["n_clarity"], y)
    print(f"correlation: n_clarity - quality: {result_cl.statistic}, p-value: {result_cl.pvalue}")


    cc_df = df[["n_code-correctness", "quality"]].corr(method="spearman")
    print("Spearman - code-correctness")
    print(cc_df)
    clt_df = df[["n_clarity", "quality"]].corr(method="spearman")
    print("Spearman - clarity")
    print(clt_df)

    #model = study_linear_regression(df,"quality", "n_code-correctness")
    #plot_linear_regression(df,model, "quality", "n_code-correctness")





def RSQ9_robustness_by_difficulty(df, NUM_QUESTIONS=5):

    _OLD_calculate_global_correction(df, code_mask=True) # Q1-Q5
    #calculate_errors(df, fields=R3_CORE_FIELDS[:-1]) # Q1-Q4
    #TODO ¿Considerar Q1-Q4 o Q1-Q5?

    #Q1-Q4
    if NUM_QUESTIONS == 5:     #Q1-Q5
        df["robust"] = df["correct"]
    else:
        df["robust"] = (df[BOOL_FIELDS[:NUM_QUESTIONS+1]].sum(axis=1)) == NUM_QUESTIONS

    EASY_THRESHOLD = 1.5
    df["easy"] = df["difficulty"] <= EASY_THRESHOLD


   ## Contingency table (for Chi-Square)
    matrix = [[0,0], [0,0]]
    print("N=",len(df))
    for i in df.index:
        matrix[int(df.at[i,"easy"])][int(df.at[i,"robust"])] += 1
    
    print_matrix(matrix)

    stat, p, dof, expected = chi2_contingency(matrix)
    alpha = 0.05
    print("p value is " + str(p))
    if p <= alpha:
        print('Dependent (reject H0)')
    else:
        print('Independent (H0 holds true)')


    #grouped = df.groupby("difficulty")["passed"].mean()
    #print(grouped)



    #model = study_linear_regression(df,"quality", "n_code-correctness")
    #plot_linear_regression(df,model, "quality", "n_code-correctness")


def analyze_quality(df):
    """Find out in which cases the instructions about quality were not followed.

    Args:
        df (pd.DataFrame): _description_

    """

    # We don't apply the mask, because that is what alings with what was asked to reviewers.
    _OLD_calculate_global_correction(df, code_mask=False)

    print("Dataset:", len(df))

    midh_qual_df = df[df["quality"].gt(1)]
    print("Mid or high quality:", len(midh_qual_df))
    corr_df = midh_qual_df[midh_qual_df["correct"]]
    print("Correct:", len(corr_df))


def detail_quality(df : pd.DataFrame):
    """_summary_

    Args:
        df (pd.DataFrame): 
    """
    exercises = list(df["exercise"].unique())
    print("num exercises:", len(exercises))

    #merged dataset.
    #TODO: CHECK that this is the dataset we need.
    #TODO: Document datasets
    stacked_df = pd.read_csv(DATA_FILE_R3)
    print("Raw dataset: ", len(stacked_df))

    _OLD_calculate_global_correction(stacked_df, code_mask=False)

    #Question: Did reviewers mark any of Q1-Q5 and still give a high quality?
    #Get high qualities.
    hq_df = stacked_df[stacked_df["quality"].gt(1) & (~stacked_df["correct"])]
    print("Quality greater than 1: ", len(hq_df))

    #Only in used exercises
    ex_df = hq_df[hq_df["exercise"].isin(exercises)]
    print("Within selected exercises: ", len(ex_df))

    #Show quality and passed
    print(ex_df[["passed", "quality"]])



    







def compare_quality(df):
    """Compare quality for correct exercises vs. all exercises.
    
    :param df: Description
    """
    _OLD_calculate_global_correction(df, code_mask=True)

    correct_df = df[df["correct"]]
    incorrect_df = df[~df["correct"]]

    print("correct exercises number:", len(correct_df))
    assert check_column(correct_df["quality"])    
    print("correct average quality:", np.average(correct_df["quality"]))
    assert check_column(df["quality"])    
    print("all exercises number:", len(df))
    print("correct average quality:", np.average(df["quality"]))
    print("inccorrect average quality:", np.average(incorrect_df["quality"]))


    t_stat, p_value = ttest_ind(correct_df["quality"].values, incorrect_df["quality"].values)
    print(f"T-test: t-stat: {t_stat} p-value: {p_value}")



def check_column(col: pd.Series):
    str_count = 0
    nan_count = 0
    for item in col.values:
        if type(item) == str:
            str_count += 1
        elif np.isnan(item):
            nan_count += 1
    print("str:", str_count)
    print("nan:", nan_count)
    if str_count + nan_count > 0:
        return False
    return True


def check_nan():
    print("Is str NAN?", np.isnan("abc"))
    print("Is None NAN?", np.isnan(None))


def columns_as_percent(df: pd.DataFrame, columns: list[str], decimals : int = 2):
    result_df = df.copy()
    for column in df.columns:
        if column in columns:
            result_df[column] = df[column].apply(lambda x: f"{x*100:.{decimals}f}")
    return result_df

if __name__ == "__main__":
    #register_format_test()
    #clean_data()
    #test_resolve(False)
    #test_df()
    
    parser = argparse.ArgumentParser()
    parser.add_argument("-i", "--images", choices=["file","browser", "none"],nargs="?", default="none")
    parser.add_argument("-d", "--datasource", choices=["redundant","discard", "resolve"],nargs="?", default="discard")
    subparsers = parser.add_subparsers(dest="subcommand")
    parser_cr = subparsers.add_parser("check", help="Data and procedure checks")
    parser_cr = subparsers.add_parser("correlations", help="calculate correlations")
    parser_cr.add_argument("indep", choices=["Q6", "Q7"])
    parser_cr.add_argument("-p", "--plot", action="store_true")
    parser_cr.add_argument("-d", "--detail", nargs="?", type=int, default=0)
    parser_cr.add_argument("-s", "--set", nargs="?", help="Specify a subset of exercises")
    parser_rq = subparsers.add_parser("RSQ", help="answer RSQs")
    parser_rq.add_argument("item", default="5b")
    parser_rq.add_argument("plottype", nargs="?", default="")
    parser_rq.add_argument("-v", "--verbose", type=int, default=0)
    parser_rq.add_argument("-q","--quality", type=float, nargs="?", default=3.0)
    parser_rq.add_argument("-n","--numquestions", type=int, nargs="?", default=5)
    parser_rq.add_argument("-s", "--set", nargs="?", help="Specify a subset of exercises")
    parser_rq.add_argument("-l", "--legacy", action="store_true", help="Use legacy function")
    parser_pl = subparsers.add_parser("pipelines", help="analize results by pipeline")
    parser_ag = subparsers.add_parser("agreements", help="analize interrater or human-machine agreements.")
    parser_ag.add_argument("mode", help="Mode of agreement")
    parser_ag.add_argument("-i","--items", nargs="+", help="item to analyze")
    parser_ag.add_argument("-o","--output",  help="Output filename")
    parser_ag.add_argument("-l","--level", choices=["interval","nominal"], default="interval", help = "Levels of measurement (mainly for Krippendorff's Alpha)")
    parser_ag.add_argument("-s","--selection", choices=["discard","redundant"], default="discard", help="Selected set of exercises")
    parser_ag.add_argument("-f", "--format", help="Formatting options")
    parser_ag.add_argument("-a", "--additional", help="Additional info")

    parser_dt = subparsers.add_parser("dist", help="Show distribution")
    parser_gn = subparsers.add_parser("general", help="General info and statistics")
    parser_gn.add_argument("item", help="Item to query")
    parser_gn.add_argument("-p", "--parameter", help="Other info")
    parser_gn.add_argument("-c", "--correction", help="type of correction (e.g. 'Holm' for Holm's correction)")
    parser_gn.add_argument("-o","--output",  help="Output filename")

    args = parser.parse_args()

    PLOT_PARAMS["image_output"] = args.images

    if args.subcommand in ["correlations", "RSQ"]:
        if args.datasource == "redundant":
            df = load_r3_redundant_reviews()
        elif args.datasource == "discard":
            print("Loading merged reviews with DISCARDED conflicts.")
            df = load_r3_merged_reviews_red(mode = "discard")
        elif args.datasource == "resolve":
            df = load_r3_merged_reviews_red(mode = "resolve")


    if args.subcommand == "correlations":

        if args.set == "correct":
            _OLD_calculate_global_correction(df, code_mask=True)
            df = df[df["correct"]]
            print(f"selecting subset of CORRECT exercises (N={len(df)})")

        if args.plot:
            PLOT_PARAMS["image_output"] = "browser"
        DETAIL.level = args.detail
        correlation_Q9_Q6_7(df, args.indep)

    elif args.subcommand == "check":
        check_nan()
        pass
    elif args.subcommand == "dist":
        
        show_option_distribution(df)

    
        pass


    elif args.subcommand == "RSQ":
        
        if args.item == "1":
            RSQ1_calculate_quality(df)
        elif args.item == "3":
            RSQ3_error_proportion(df)
        elif args.item == "3b":
            RSQ3b_error_proportion_detailed(df)
        elif args.item == "3bb":
            RSQ3b_error_proportion_detailed(df, show_correct=True)
        elif args.item == "3c":
            RSQ3c_error_proportion_detailed(df)
        elif args.item == "3d":
            RSQ3d_green_light_proportion(df)
        elif args.item == "4":
            RSQ4_error_combinations(df)
        elif args.item == "4ci":
            RSQ4_error_combinations(df,ci=True)
            pass
        elif args.item == "5":
            RSQ5_technical_errors_by_difficulty(df)
        elif args.item == "5b":
            RSQ5b_technical_errors_by_difficulty(df)
        elif args.item == "6":
            if args.set == "correct":
                if args.legacy:
                    _OLD_calculate_global_correction(df, code_mask=True)
                else:
                    calculate_global_correction(df, code_mask=True)
                df = df[df["correct"]]
                print(f"selecting CORRECT exercises (N={len(df)})")
            RSQ6_clarity_quality(df, args.plottype)
        elif args.item == "7":
            RSQ7_ready_to_use(df, args.quality)
        elif args.item == "8":
            RSQ8_quality_factors(df)
        elif args.item == "9":
            RSQ9_robustness_by_difficulty(df, args.numquestions)
        elif args.item == "quality":
            compare_quality(df)
            pass
        elif args.item == "quality2":
            analyze_quality(df)
            pass
        elif args.item == "quality3":
            detail_quality(df)
            pass
        elif args.item == "?":
            print(RSQ_HELP)
    elif args.subcommand == "agreements":
        if args.mode == "general":
            study_agreements()
        elif args.mode == "human-machine":
            study_auto_vs_consensus()
        elif args.mode == "machine-precon":
            study_auto_vs_precons(args.items)
        elif args.mode == "precon":
             calc_precons_krippendorff(args.items)
        elif args.mode == "pre-post" or args.mode == "pre-post-kripp":
            calc_pre_post_kripp(args.output, args.level, args.selection)
        elif args.mode == "pre-post-raw":
            df = calc_pre_post_raw(args.selection)
            if args.format == "percent":
                df = columns_as_percent(df, ["raw-agreement", "raw-agreement_D1", "raw-agreement_D2"])
                print("All columns as percentages (%)")
            print(df)
            if args.output is not None:
                write_table(df, args.output)
            
            #raw
        elif args.mode == "pre-post-ind":
            df = calc_pre_post_indiv(args.level)

            if args.additional == "vs-kripp":
                kripp_df = calc_pre_post_kripp(level=args.level, selection=args.selection)
                print()
                print("Difference:")
                #col = df.columns[0]
                #print(f"{col}:",type(df[col].values[0]))
                #print(f"k-a:",type(kripp_df["nominal-alpha"].values[0]))
                for col in df.columns[1:]:
                    df[col] = df[col] - kripp_df["nominal-alpha"]
                #print()
                #df[col] = df[col] - kripp_df["nominal-alpha"]
                print(df)


        elif args.mode == "pre-post-gl":
            df = calc_precons_grenlight_kripp(["Q1", "Q2","Q3","Q4","Q5"],selection=args.selection)
            print(df)
        elif args.mode == "pre-likert":
            calc_precons_likert()
        elif args.mode == "pre-compare":
            show_precons_metrics_table()
        elif args.mode == "atleastone":
            compare_at_least_one()

        elif args.mode == "Cohen-global-D1":
            Cohen_global_D1()

            pass
        else:
            print("Unknown mode:", args.mode)
            pass


    elif args.subcommand == "pipelines":
        compare_pipelines(df)
        pass

    elif args.subcommand == "general":
        if args.item == "exercises":
            df = load_r3_merged_reviews_red(mode = "discard")
            exercises = list(df["exercise"].unique())
            for exercise in exercises:
                print(exercise)

        if args.item == "onereview":
            df = load_r3_merged_reviews_red(mode = "discard")
            or_df = df[df["users"] == 1]
            exercises = list(or_df["exercise"].unique())
            for exercise in exercises:
                print(exercise)


        if args.item == "mcnemar-d1d2":
            exact = (args.parameter == "exact")
            df = McNemar_D1_D2(exact)

            print(df)
            if args.output is not None:
                write_table(df, args.output)

            if args.correction == "Holm":
                #df =
                df = df.copy()                
                df["item"] = df.index
                #print(df)
                rejected = Holms_correction(df)
                print("Rejected:", rejected)

            pass

        pass

        


 


