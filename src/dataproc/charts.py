import sys

from numpy import mean
import plotly.express as px
from plotly.subplots import make_subplots
import plotly.graph_objects as go

import plotly.io as pio

from dataproc.statistics import all_difficulties, my_mean

def general():
    #See: https://plotly.com/python/icicle-charts/


    # Avoid conflicts with VSCode and browser.
    pio.renderers.default = "browser"

    data = dict(
        character=["bloque", "1 Revisión", "2 Revisiones", "3 Revisiones", "Perfectos 1R", "Acuerdo 2R", "Acuerdo 3R", "Perfectos 2R", "Perfectos 3R"],
        parent=["", "bloque","bloque","bloque", "1 Revisión", "2 Revisiones", "3 Revisiones", "Acuerdo 2R", "Acuerdo 3R"],
        value=[0, 33, 63, 51, 12, 29, 17, 22, 10])

    fig =px.icicle(
        data,
        names='character',
        parents='parent',
        values='value',
    )
    fig.update_traces(texttemplate="%{label} - %{value}")
    fig.update_traces(root_color="lightgrey")
    fig.update_layout(margin = dict(t=50, l=25, r=25, b=25),
                    font=dict(size=24))
    fig.show()

def stacked():


    data = {
        "reviews": ["2R", "2R","2R","2R","3R", "3R","3R"],
        "difficulty" : ["0","0.5","1","1.5","0","0.33","0,67"],
        "count" : [10,6,2,3,3,3,3]
    }

    #wide_df = px.data.medals_wide()

    fig = px.bar(data, x="reviews", y="count", color="difficulty", title="Long-Form Input")
    fig.show()



def double_histogram(rev2, rev3, title1="2 revisiones", title2="3 revisiones", percent=False):
    fig = make_subplots(rows=2, cols=1,shared_xaxes=True)

    #fig = px.histogram(data2r, x="difficulty")
    if percent:
        #perc1 = ["{:.2f}%".format(x/len(rev2)) for x in rev2]
        #perc2 = ["{:.2f}%".format(x/len(rev3)) for x in rev3]
        #TODO
        perc1 = []
        perc2 = []
        fig.add_trace(go.Histogram(x=rev2,autobinx=False,xbins=dict(start=0,end=3,size=0.2),name=title1,text=perc1),row=1,col=1)
        fig.add_trace(go.Histogram(x=rev3,autobinx=False,xbins=dict(start=0,end=3,size=0.2),name=title2,text=perc2),row=2,col=1)     
        fig.update_traces(texttemplate="%{value} (%{text})")
        # create the bins
    else:
        fig.add_trace(go.Histogram(x=rev2,autobinx=False,xbins=dict(start=0,end=3,size=0.2),name=title1),row=1,col=1)
        fig.add_trace(go.Histogram(x=rev3,autobinx=False,xbins=dict(start=0,end=3,size=0.2),name=title2),row=2,col=1)     
        fig.update_traces(texttemplate="%{value}")
    fig.update_layout(font=dict(size=24))

    #fig.update_layout(xaxis=dict(domain=[0,3]),xaxis2=dict(domain=[0,3]))
    print("Starting plot")
    fig.show()



def histogram_no_defects():
    # Multiple plots: 
    #See also: https://es.linux-console.net/?p=26777

    # See difficulty_stats() in statistics.py.
    diff_2 = [0.000,0.000,0.000,0.000,0.000,0.000,0.000,0.000,0.000,0.000,0.500,0.500,0.500,0.500,0.500,0.500,1.000,1.000,1.500,1.500,1.500,2.000]
    diff_3 = [0.000,0.000,0.000,0.000,0.333,0.333,0.333,0.667,0.667,0.667]


    data2r = {
        "difficulty": diff_2
    }

    data3r = {
        "difficulty": diff_3
    }

    double_histogram(diff_2, diff_3)


def difficulties_by_rev_historgram():
    data = all_difficulties()

    revisions = dict([(i,[]) for i in range(1,4)])

    for values in data["difficulty"]:
        if len(values) > 0:
            revisions[len(values)].append(my_mean(values))
    
    #TODO: 1 revision
    double_histogram(revisions[2], revisions[3])


def all_difficulties_histogram():
    data = all_difficulties()
    difficulties = data["difficulty"]
    mean_diffs = [my_mean(values) for values in difficulties]
    #fig = px.histogram({"difficulty": mean_diffs}, x="difficulty")
    fig = px.histogram({"difficulty": [0,0.1,0.2,0.3,0.4]}, x="difficulty")
    fig.show()


    
if __name__ == "__main__":

    command = sys.argv[1] if len(sys.argv) > 1 else "general"
    if command == "general":
        general()
    elif command == "stacked":
        stacked()
    elif command == "histogram":
        histogram_no_defects()
    elif command == "alldiff":
        all_difficulties_histogram()
    elif command == "difbyrev":
        difficulties_by_rev_historgram()


