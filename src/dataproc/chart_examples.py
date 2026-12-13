import plotly.express as px

import plotly.io as pio


# https://weirdgeek.com/2020/05/plot-stacked-bar-chart-using-plotly-in-python/

def stacked_example():

    data = {
        "nation": ["SK", "Ch","Ca","SK","Ch", "Ca", "SK","Ch", "Ca"],
        "medal" : ["gold","gold","gold","silver","silver","silver","bronze","bronze","bronze"],
        "count" : [24,10,9, 13,15,12, 11,8,12]
    }

    #wide_df = px.data.medals_wide()

    fig = px.bar(data, x="nation", y="count", color="medal", title="Long-Form Input")
    fig.show()

    
    pass