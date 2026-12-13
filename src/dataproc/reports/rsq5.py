from dataproc.round3.layout import AXES_TITLE_SIZE, BAR_LABEL_SIZE
from plotly.subplots import make_subplots
from scipy.stats import tstd


from dataproc.reports.config import BOOL_FIELDS
from dataproc.reports.common import _OLD_calculate_global_correction, error_distribution, error_prop_bar_chart


import pandas as pd
import plotly.graph_objects as go

from report.tables import Table


def RSQ5b_technical_errors_by_difficulty(df):
    #comparar los distintos tipos de errores

    _OLD_calculate_global_correction(df, code_mask=True)

    selected_fields = BOOL_FIELDS[1:]
    part_dfs = []
    for item in selected_fields:
        count = df.groupby("difficulty")[item].value_counts()
        full = pd.DataFrame({"count": count})
        #print(full)
        #full = full[full["b_correct-answer"] == True]
        sub_df = full.reset_index()
        sub_df = sub_df[sub_df[item] == True]
        part_dfs.append(sub_df[["difficulty", "count"]])

    full = pd.concat(part_dfs, keys=selected_fields)
    full.index.names =["item", "pre-index"]

    full = full.reset_index()

    #print(full)
    # Reshape: 
    pivoted = full.pivot(index="difficulty",columns="item",values="count")

    #grouped = full.groupby("difficulty")["count"].value_counts()
    #pivoted = df.pivot(index="date", columns="variable", values="value")
    print(pivoted)

    #print(plot_df)
    #fig = px.bar(plot_df, x="difficulty",y="count")
    #fig.show()

    data = []
    for item in selected_fields:
        data.append(go.Bar(name=item, x=pivoted.index, y=pivoted[item].values))

    go.Figure
    fig = go.Figure(data=data)
    # Change the bar mode
    fig.update_layout(barmode='group')
    fig.show()


    pass


def calc_all_error_distributions(N: int, wrong_df : pd.DataFrame, group_field:str):
    err_dists_lst = []
    for i in range(N):

        selected_df = wrong_df[(wrong_df[group_field] >= i) & (wrong_df[group_field] < i+1)]

        #error_rtpes, error_count, percent_values = error_distribution(selected_df)
        err_dist = error_distribution(selected_df)
        error_rtpes = err_dist.x_categories
        error_count = err_dist.y_values
        err_dists_lst.append(err_dist)
    return err_dists_lst


def plot_errors_by_difficulty(df : pd.DataFrame):
    """RQ5

    Args:
        df (pd.DataFrame): _description_
    """
    #See: all_defects_histogram()
    group_field = "difficulty"
    N = int(df[group_field].max())+1
    print(f"Max {group_field}:", N)
    fig = make_subplots(rows=N, cols=1,shared_xaxes=True, y_title="exercise count", x_title="Item")


    if not BOOL_FIELDS[0] in df:
        _OLD_calculate_global_correction(df, code_mask=True)

    # Sólo las preguntas erroneas
    wrong_df = df[df["correct"] == False]

    err_dists_list = calc_all_error_distributions(N, wrong_df, group_field)

    exercises_count = []
    accumulated_errors = []
    errors_by_exercise_sd = []
    for i, err_dist in enumerate(err_dists_list):
        exercises_count.append(err_dist.num_exercises)
        # x_categories = BOOL_FIELDS (o una permutación)        
        # y_values: lista. nº de errores para cada campo bField en x_categories
        # necesito calcular:  
        # - errores por ejercicio: sum(y_values) / err_dist.num_exercises
        # - errores en cada ejercicio:
        #   N_err = len(BOOL_FIELDS) - passed 
        # - calcular DT de [N_err]

        sd = tstd(err_dist.values_by_other)
        errors_by_exercise_sd.append(sd)
        error_count = err_dist.y_values
        accumulated_errors.append(sum(error_count))
        title = f"[{i},{i+1}) {group_field}"
        fig.add_trace(error_prop_bar_chart(err_dist, title=title),
                      row=i+1,col=1)


    print("counts:", exercises_count)
    print("total:", sum(exercises_count))
    #fig.update_traces(texttemplate="%{value}")
    fig.update_layout(font=dict(size=BAR_LABEL_SIZE))
    #fig.update_layout(title=f"{label} distribution vs defect count")
    fig.update_xaxes(title_font_size=AXES_TITLE_SIZE)
    fig.update_yaxes(title_font_size=AXES_TITLE_SIZE)

    fig.show()

    #TODO: table
    write_table_errors_by_diff(exercises_count, group_field, accumulated_errors, errors_by_exercise_sd)


def RSQ5_technical_errors_by_difficulty(df):
    #technical_errors_by_difficulty(df)

    #TODO: answers or errors?
    #all_defects_histograms(df, group_field="difficulty")
    plot_errors_by_difficulty(df)


def write_table_errors_by_diff(exercises_count : list, group_field : str, accumulated_errors : list, errors_by_exercise_sd : list):
    table = Table(names=[group_field, "Nº ejercicios", "Nº medio errores/ejercicio","DT"])
    for i,(num,errs,sd) in enumerate(zip(exercises_count, accumulated_errors, errors_by_exercise_sd)):
        title = f"[{i},{i+1})"
        med_ee = errs/num
        #sd = 
        table.add_row([title, num, f"{med_ee:.2f}", f"{sd:.2f}"])

    with open("out/report/5-technical-errors.html", "wt") as file_out:
        html_table = table.to_html()
        file_out.write(html_table)