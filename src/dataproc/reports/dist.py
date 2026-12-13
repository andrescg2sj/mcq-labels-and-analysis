import plotly.graph_objects as go
from plotly.subplots import make_subplots

import pandas as pd
from dataproc.round3.config import R3_CORE_FIELDS
from dataproc.reports.config import R3_BRIEF_OPTIONS


def show_bars_precise(bars : list[go.Bar], domains : list, total_options: int):
    axes = dict()

    #calculate domains (for subplot sizes)
    for i, dom in enumerate(domains,1):
        axis_label = "xaxis" if i == 1 else f"xaxis{i}"
        dom_st = (dom[0] - 1)/(total_options - 1) 
        dom_en = (dom[1] - 1)/(total_options - 1) 
        axes[axis_label] = dict(domain=[dom_st,dom_en])
        print(f"dom {dom_st}, {dom_en}")

    layout = go.Layout(
        xaxis=axes["xaxis"],
        xaxis2=axes["xaxis2"],
        xaxis3=axes["xaxis3"],
        xaxis4=axes["xaxis4"],
        xaxis5=axes["xaxis5"]
    )
    fig = go.Figure(data=bars,layout=layout)
    fig.update_layout(coloraxis=dict(colorscale='Bluered_r'), showlegend=False)
    fig.show()

def show_bars(bars : list[go.Bar], sizes :list = None):
    #TODO: if sizes is not None:
    # ... column_widths=[...]
    fig = make_subplots(rows=1, cols=len(R3_CORE_FIELDS), shared_yaxes=True)
    for i, bar in enumerate(bars,1):
        fig.add_trace(bar, 1, i)

    fig.show()


def show_option_distribution(df : pd.DataFrame):
    """Show option distribution with a simple bar chart.

    Args:
        df (pd.DataFrame): merged dataframe.
            Columns: exercise,enough-info,correct-answer,distinct-options,obviously-wrong,code-correctness,
                appropriateness,clarity,difficulty,quality,users 
    """
    bars = []

    total_options = 0

    domains = []

    for i, field in enumerate(R3_CORE_FIELDS,1):
        #Counts: Series
        # index (option) -> count
        counts = df.groupby(field)[field].value_counts()
        options = R3_BRIEF_OPTIONS[field]
        values = [counts.get(i,0) for i in range(len(options))]

        num_options = len(options)
        start = total_options+1
        total_options += num_options
        end = total_options
        domains.append((start,end))

        #data[field] = {"options": options, "values": values}
        #bars.append(go.Bar(name=field, x=options, y=values))
        


        if i > 1:
            bar = go.Bar(x=options, y=values,marker=dict(color=["red","green","blue","orange"]),xaxis=f"x{i}")
        else:
            bar = go.Bar(x=options, y=values,marker=dict(color=["red","green","blue","orange"]))



        bars.append(bar)
        print(counts)


    precise_width = False

    #FIXME: Cambiar o quitar leyenda
    if precise_width:
        show_bars_precise(bars, domains, total_options)
        pass
    else:
                
        show_bars(bars)

#cf. R3_BRIEF_OPTIONS 
RAMESH_DATA = {"Enough Information": {"options": ["Yes","No"],
                                      "values": [32,18]},
                "Single Correct" : {"options" : ["Yes, Marked", "Yes, Unmarked", "No, Multiple", "No None"],
                                    "values" : [25,6,11,8]
                                    },
                "Unique Options": {"options" : ["All","Some", "None"],
                                   "values" : [43,4,3]
                                   },
                "Good Distractors": {"options": ["Yes","No"],
                                     "values" : [24,26]},
                "Correct Code" : {"options":["Yes", "Minor Issues", "Incomprehensible", "No Code"],
                                  "values": [22,8,0,20]}

        }

