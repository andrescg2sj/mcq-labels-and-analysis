
import os
import sys
import argparse

import numpy as np
import pandas as pd

from scipy import stats

import plotly.express as px
import plotly
import plotly.graph_objects as go
from plotly.subplots import make_subplots



from dataproc.round3.config import R3_CORE_FIELDS, R3_EXTENDED_FIELDS, OUT_PATH, R3_FIELD_IDS
from dataproc.round3.layout import AXES_TITLE_SIZE, BAR_LABEL_SIZE, PLOT_PARAMS
from dataproc.round3.merge import add_defect_count
from dataproc.reports.config import BOOL_Q_CODES, RAMESH_FIELDS, bool_field


SHOW_LEGEND = True

plotly.io.renderers.default = 'firefox'

def simple_histogram(grp_df: pd.DataFrame, label):
    #data = all_difficulties()
    #difficulties = data["difficulty"]
    #mean_diffs = [my_mean(values) for values in difficulties]
    #fig = px.histogram({"difficulty": mean_diffs}, x="difficulty")
    values = list(grp_df[label].values)

    fig = px.histogram({label: values}, x=label)
    fig.show()
    #plotly.offline.plot(fig) 

def all_difficulties_histogram():
    test_grp_df  = pd.read_csv(os.path.join(OUT_PATH,"solved.csv"))
    simple_histogram(test_grp_df, "difficulty")

def all_qualities_histogram():
    test_grp_df  = pd.read_csv(os.path.join(OUT_PATH,"solved.csv"))
    simple_histogram(test_grp_df, "quality")


def show_quality_by_defno(defects: int):
    grp_df  = pd.read_csv(os.path.join(OUT_PATH,"solved_def.csv"))
    #add_defect_count(grp_df)
    
    rev2_df = grp_df[(grp_df["users"] == 2) & (grp_df["defects"] == 2)]
    print("cases:", len(rev2_df))

    simple_histogram(rev2_df, "min_q")


def show_difficulty_by_defno(defects: int):
    grp_df  = pd.read_csv(os.path.join(OUT_PATH,"solved_def.csv"))
    #add_defect_count(grp_df)
    
    rev2_df = grp_df[(grp_df["users"] == 2) & (grp_df["defects"] == 2)]
    print("cases:", len(rev2_df))

    simple_histogram(rev2_df, "difficulty")


def initials(item):
    parts = item.split("-")
    return "".join(p[0] for p in parts)


def get_issue(row : pd.DataFrame) -> tuple[str, int]:
    for item in R3_EXTENDED_FIELDS:
        if row[item] != 0:
            return item, row[item]


def classify_issue(df: pd.DataFrame):

    items = []
    values = []
    for exercise in df.index.values:
        row = df.loc[exercise,:] #.values.tolist()
        item, val = get_issue(row)
        items.append(item)
        values.append(val)
    df["issue-item"] = items
    df["issue-val"] = values


def show_one_issue_classification(df):
    #column_counts = df.groupby("defects")["defects"].value_counts()
    #grp_df = df.groupby("defects")

    selected_df = df[df["defects"] == 1].copy()
    print("entries:", len(selected_df))

    classify_issue(selected_df)
    print("items:", selected_df["issue-item"].unique())
    print("values:", selected_df["issue-val"].unique())

    #print("cols:", grp_df.rows)
    #group by 'issue-item'?
    g_labels = []
    g_parents = []
    g_values = []
    grp_df = selected_df.groupby(["issue-item", "issue-val"])["issue-val"].value_counts()
    print(grp_df)
    for a in grp_df.index:
        print("Index:", a, " value:", grp_df[a])
        g_parents.append(a[0])
        g_labels.append(initials(a[0])+"-"+str(a[1]))
        g_values.append(int(grp_df[a]))

    parents_df = selected_df.groupby(["issue-item"])["issue-item"].value_counts()
    print(parents_df)
    print("sum:",parents_df.sum())
    for item in selected_df["issue-item"].unique():
        g_parents.append("1_issue")
        g_labels.append(item)
        g_values.append(int(parents_df[item]))
        pass

    g_parents.append("")
    g_labels.append("1_issue")
    g_values.append(int(parents_df.sum()))


    print(g_labels)
    print(g_parents)
    print(g_values)

    # Show hierarchical chart (e.g. pie)
    show = True
    if show:
        #g_labels = ["Eve", "Cain", "Seth", "Enos", "Noam", "Abel", "Awan", "Enoch", "Azura"]
        #g_parents = ["", "Eve", "Eve", "Seth", "Seth", "Eve", "Eve", "Awan", "Eve" ]
        #g_values = [10, 14, 12, 10, 2, 6, 6, 4, 4]

        fig =go.Figure(go.Sunburst(
            labels=g_labels,
            parents=g_parents,
            values=g_values,
        ))
        fig.update_layout(margin = dict(t=0, l=0, r=0, b=0))

        fig.show()

        fig =go.Figure(go.Sunburst(
            labels= g_labels,
            parents=g_parents,
            values=g_values,
        ))
        fig.update_layout(margin = dict(t=0, l=0, r=0, b=0))

        fig.show()




def show_issue_count(df : pd.DataFrame):
    column_counts = df.groupby("defects")["defects"].value_counts()
    print(column_counts)
    total = column_counts.sum()
    print("sum:", total)
    perc = ["{:.2f}%".format(x/total) for x in column_counts]

    fig = px.bar(column_counts, y="count",title="issues", text=perc,
                 labels={
                     "defects": "accumulated issues",
                     "count": "number of exercises"
                 },)
    fig.update_layout(font=dict(size=18))
    fig.show()


def show_fine_item_correlation(filtered_corr : pd.DataFrame):
    """

    See: fine_item_correlation()

    Args:
        filtered_corr (pd.DataFrame): _description_
    """
    fig = go.Figure()

    fig.add_trace(
        go.Heatmap(
            x = filtered_corr.columns,
            y = filtered_corr.index,
            z = np.array(filtered_corr),
            text=filtered_corr.values,
            texttemplate='%{text:.2f}'
        )
    )
    fig.show()


def show_sorted_correlations(df_corr: pd.DataFrame):

    items = []
    for col in df_corr.columns:
        
        for id in df_corr.index:
            if id ==  col:
                break
            #print(col, id, df_corr.at[col, id])
            items.append((df_corr.at[col, id],col, id))
    items.sort(key=lambda x:x[0])
    print("item count:", len(items))
    for it in items:
        print(it)
        

    

def show_defects_correlation(df : pd.DataFrame, fields=R3_FIELD_IDS, gray_scale=False):
    """Muestra un diagrama de calor de la correlación entre los campos indicados.

    Args:
        df (pd.DataFrame): _description_
    """

    print("selected:", len(df))
    selected_df = df[fields].copy()

    #B_RAMESH = {bool_field(key):bool_field(value.lower().replace(" ","_")) for key,value in RAMESH_FIELDS.items()}
    #selected_df.rename(columns=B_RAMESH, inplace=True)


    selected_df.rename(columns=BOOL_Q_CODES, inplace=True)
    
    df_corr = selected_df.corr()
    show_sorted_correlations(df_corr)

    fig = go.Figure()

    hm = go.Heatmap(
                x = df_corr.columns,
                y = df_corr.index,
                z = np.array(df_corr),
                text=df_corr.values,
                texttemplate='%{text:.2f}'
            )
    if gray_scale:
        hm.colorscale = "gray"
        hm.zmin = -1
        hm.zmax = 1

    fig.add_trace(
        hm
    )
    fig.update_layout(font=dict(size=BAR_LABEL_SIZE))
    fig.show()


def show_defects_correlation_ic(df : pd.DataFrame, fields=R3_FIELD_IDS, gray_scale=False):
    """Muestra un diagrama de calor de la correlación entre los campos indicados.

    Args:
        df (pd.DataFrame): _description_
    """

    print("selected:", len(df))
    selected_df = df[fields].copy()

    #B_RAMESH = {bool_field(key):bool_field(value.lower().replace(" ","_")) for key,value in RAMESH_FIELDS.items()}
    #selected_df.rename(columns=B_RAMESH, inplace=True)


    selected_df.rename(columns=BOOL_Q_CODES, inplace=True)
    
    #df_corr = selected_df.corr()

    q_keys = [value for k,value in BOOL_Q_CODES.items()]

    df_corr = pd.DataFrame(index=q_keys)
    df_ci = pd.DataFrame(index=q_keys)
    #df_ci_high = pd.DataFrame(index=q_keys)

    for i_a in q_keys:
        for i_b in q_keys:
            res = stats.pearsonr(selected_df[i_a], selected_df[i_b])
            #a = df_corr.at[i_a,i_b]
            df_corr.at[i_a,i_b] = res.statistic

            #print("corr:", a)
            ci = res.confidence_interval(0.95)
            ci_text = f"{res.statistic:.2f}\n[{ci.low:.3f},{ci.high:3f}]"
            df_ci.at[i_a,i_b] = ci_text
            #print(f"{i_a},{i_b} scipy: {b:0.4f} CI: {ci_text}")
            #print()
    #print(df_corr)



    fig = go.Figure()

    hm = go.Heatmap(
                x = df_corr.columns,
                y = df_corr.index,
                z = np.array(df_corr),
                text=df_ci.values,
                texttemplate='%{text}'
            )
    if gray_scale:
        hm.colorscale = "gray"
        hm.zmin = -1
        hm.zmax = 1

    fig.add_trace(
        hm
    )
    fig.update_layout(font=dict(size=BAR_LABEL_SIZE))
    fig.show()








if __name__ == "__main__":


    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="subcommand")
    parser_q = subparsers.add_parser("quality")
    parser_q.add_argument("-d","--defects", type=int)

    parser_d = subparsers.add_parser("difficulty")
    parser_d.add_argument("-d","--defects", type=int)

    subparsers.add_parser("defects")

    args = parser.parse_args()

    if args.subcommand == "quality":
        if args.defects is None:
            all_qualities_histogram()
        else:
            show_quality_by_defno(args.defects)
    elif args.subcommand == "difficulty":
        if args.defects is None:
            all_difficulties_histogram()
        else:
            show_difficulty_by_defno(args.defects)

    elif args.subcommand == "defects":
        grp_df  = pd.read_csv(os.path.join(OUT_PATH,"solved.csv"))
        add_defect_count(grp_df)


def show_defect_pie(df, target):

    if not target in R3_EXTENDED_FIELDS:
        print("Not available:", target)
        return

    column_counts = df.groupby(target)[target].value_counts()
    #column_counts.rename_axis("clarity")
    #
    pie_df = pd.DataFrame(column_counts)
    pie_df["option"] = [str(x) for x in column_counts.index.values]

    print(pie_df)
    fig = px.pie(pie_df, values="count",names="option",title=target)
    #fig.write_image(f"out/images/{target}.png")
    fig.show()
    pass


def show_defects_distribution(defects_data : dict,fields = R3_EXTENDED_FIELDS):
    """

    Args:
        defects_data (dict): See defects_distribution()
    """
    #fig = px.bar(x=fields, y=defects_data, title="defects")
    fig = px.bar(x=defects_data, y=fields, title="defects",orientation="h")
    fig.show()


def all_defects_histograms(grp_df, label, group_field="defects"):

    N = int(grp_df[group_field].max())
    print(f"Max {group_field}:", N)
    fig = make_subplots(rows=N, cols=1,shared_xaxes=True, y_title="exercise count", x_title=label)
    count = []
    for i in range(N):

    #fig = px.histogram(data2r, x="difficulty")
        selected_df = grp_df[(grp_df[group_field] >= i) & (grp_df[group_field] < i+1)]
        count.append(len(selected_df))
        values = selected_df[label].values

        title = f"[{i},{i+1}) {group_field}"
        fig.add_trace(go.Histogram(x=values,autobinx=False,xbins=dict(start=0,end=5,size=0.5),name=title),row=i+1,col=1)
        #fig.add_trace(go.Histogram(x=values,name=title),row=i+1,col=1)
    print("counts:", count)
    print("total:", sum(count))
    fig.update_traces(texttemplate="%{value}")
    fig.update_layout(font=dict(size=BAR_LABEL_SIZE))
    fig.update_layout(title=f"{label} distribution vs defect count")
    fig.update_xaxes(title_font_size=AXES_TITLE_SIZE)
    fig.update_yaxes(title_font_size=AXES_TITLE_SIZE)

    #fig.update_layout(xaxis=dict(domain=[0,3]),xaxis2=dict(domain=[0,3]))
    print("Starting plot")
    fig.show()


def histogram_by_defects(grp_df, defects_count):
    label = "quality"
    #select
    selected_df = grp_df[(grp_df["defects"] >= defects_count) & (grp_df["defects"] < defects_count+1)]
    #selected_df = grp_df.loc[:, (grp_df[label] >= defects_count) & (grp_df[label] < defects_count+1)]
    #selected_df = grp_df
    #selected_df = grp_df[type(grp_df["defects"])== str]
    print("selected:", len(selected_df))

    values = list(selected_df[label].values)

    fig = px.histogram({label: values}, x=label)
    fig.show()


def calc_bubble_sizes(df, dep_var, indep_var, multiplier=1,verbose = 0):
    #TODO
    #bubble_df = df.groupby([dep_var, indep_var]).value_counts()
    bubble_df = df.groupby([dep_var, indep_var]).agg(count=(indep_var, "count"))
    bubble_df = bubble_df.reset_index()
    bubble_df["size"] = bubble_df["count"]*multiplier
    if verbose > 0:
        print(bubble_df.columns)
    #bubble_df.rename(columns={"count":"size"},inplace=True)
    if verbose > 0:
        print(bubble_df)
    return bubble_df

MAX_BUBBLE_SIZE = 60

def build_scatter(df : pd.DataFrame,  dep_var : str, indep_var : str,
                  scatter_params = {"type":"simple","multiplier":1},
                  verbose=0):

    if scatter_params["type"] == "bubbles":
        bubble_df = calc_bubble_sizes(df, dep_var, indep_var,
                                      multiplier = scatter_params["multiplier"],
                                      verbose=verbose)

        max_value = max(bubble_df["count"])

        fig = go.Figure(data=[go.Scatter(
            x=bubble_df[indep_var].values, y=bubble_df[dep_var].values,
            mode='markers',
            marker=dict(sizemode="area",
                        size=bubble_df["count"].values,
                        sizeref=2*max_value/(MAX_BUBBLE_SIZE**2)
                        )
            )
        ])

        if SHOW_LEGEND:
            create_legend(fig, max_value)

        return fig

    return px.scatter(df, x=indep_var, y=dep_var, opacity=0.65)


def create_legend(fig, max_value):
    values_to_show = [1, 2, 5]
    for s in values_to_show:
        fig.add_trace(go.Scatter(
            x=[None], # Keep it off the actual plot area
            y=[None],
            mode='markers',
            marker=dict(
                size=s,
                sizemode='area',
                sizeref=2*max_value/(MAX_BUBBLE_SIZE**2),
                color='lightgrey'
            ),
            legendgroup='size',
            showlegend=True,
            name=f'{s} points'
        ))    

        fig.update_layout(legend=dict(
            title="Legend / Sizes",
            itemsizing='constant' # Keeps legend icons proportional to size
        ))


def plot_linear_regression(df, model, dep_var : str, indep_var : str,
                           scatter_params = {"type":"simple","multiplier":1},
                           show_model=True):
    #https://plotly.com/python/ml-regression/

    X = df[[indep_var]].values.reshape(-1,1)

    #df = px.data.tips()
    #X = df.total_bill.values.reshape(-1, 1)

    #model = Linear
    #model = LinearRegression()
    #model.fit(X, df.tip)

    N = 10
    x_range = np.linspace(X.min(), X.max(), N)
    y_range = model.predict(x_range.reshape(-1, 1))
    #print(x_range)
    #print(y_range)
    #y_range = model.predict(x_range)

    fig = build_scatter(df, dep_var, indep_var, scatter_params)
    #fig = px.scatter(df, x="total_bill", y="tip", opacity=0.65)
    if show_model:
        fig.add_traces(go.Scatter(x=x_range, y=y_range, name='Regresión'))
    
    
    fig.update_xaxes(title=indep_var)
    fig.update_xaxes(title_font_size=AXES_TITLE_SIZE)
    fig.update_yaxes(title=dep_var)
    fig.update_yaxes(title_font_size=AXES_TITLE_SIZE)

    #fig.update_layout(legend=)
    if PLOT_PARAMS["image_output"] == "browser":
        print("Plotting in browser")
        fig.show()
    elif PLOT_PARAMS["image_output"] == "file":
        print("Saving to file")
        fig.write_image(f"out/report/corr-{dep_var}.png")

