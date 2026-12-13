




import pandas as pd
from dataproc.round3.analysis.issues import study_linear_regression
from dataproc.round3.charts import calc_bubble_sizes
from dataproc.round3.charts import plot_linear_regression

def weight_average(weights, values):
    
    num = sum([w*v for w,v in zip(weights, values)])
    den = sum(weights)
    return num/den


def check_df(df, matrix):
    bubble_df = calc_bubble_sizes(df, "y", "x")
    try:
        assert len(bubble_df) == 25, f"Unexpected size: {len(bubble_df)}"
        for i, row in bubble_df.iterrows():
            x = int(row["x"])
            y = int(row["y"])
            i = 4 - y
            j = x
            N = 5-abs(j-i)
            z = int(row["size"])
            assert z == N, f"Wrong size ({i},{j}). Expected: {N} found: {z}"

    except Exception as e:
        print("Error!:", e)
        print(bubble_df)
    
def test_aggregate(x,y):
    pairs = [(a,b) for a,b in zip(x,y)]
    pairs.sort(key = lambda p: p[0]*10 + p[1])

    first = pairs.pop()
    grouped = [first]
    while len(pairs) > 0:
        other = pairs.pop()
        if other != first:
            grouped.append(other)
            first = other
    for q in grouped:
        print("  ",q)
    print("total: ", len(grouped))





if __name__ == "__main__":

    plot = True
    check = True

    #x = [1,2,3,4]
    #y = [1,2,3,4]
    x = []
    y = []
    matrix = []
    for i in range(5):
        row = []
        for j in range(5):
            N = 5-abs(j-i)
            #print(N,end=" ")
            for k in range(N):
                x.append(j)
                y.append(4-i)
            row.append(N)
        matrix.append(row)
        print(row)
        #print()
    
    m_width = len(matrix[0])
    values = [4,3,2,1,0]
    for k in range(m_width):
        col = [row[k] for row in matrix]
        #print(sum(col)/len(col))
        print(weight_average(col, values))
    assert type(x) == list, "Tipo:" +str(type(x))
    assert type(y) == list
    #test_aggregate(x,y)

    ##test
    df = pd.DataFrame({"x":x, "y": y})
    if check:
        print("Dataframe size:", len(df))
        check_df(df, matrix)


    if plot:

    
        model = study_linear_regression(df, dep_var="y", indep_var="x")
        plot_linear_regression(df,model, dep_var="y", indep_var="x", scatter_type="bubbles", show_model = True)
    

    pass