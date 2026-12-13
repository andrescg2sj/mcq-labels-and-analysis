

import pandas as pd
from scipy import stats

def test_series():

    s = pd.Series(data=[1,4,11,15,8,6],index=[0.0,1.0,1.5, 2.0, 2.5,4.0])
    r = pd.Series(data=[3,4],index=[3.0,5.0])
    t = pd.concat([s,r])
    t.sort_index(inplace=True)
    print(t)


def test_sd():
    x = [1,2,3,4,5]
    print(stats.tstd(x))



def test_series_Z():

    s = pd.Series([6,7,7,8,8],index=["A","B","C","D","E"])
    x = s.groupby(s).value_counts()
    print(x)
    #x = s.groupby(level=1)
    #print(x)



def test_series2():

    exercises = ["ex2", "ex4", "ex3","ex1"]
    values= [1, 2, 3, 4]

    df = pd.DataFrame(data = {"questionID": exercises, 
                                "auto 6": values})

    print(df)

    sr =pd.Series(data=df["auto 6"].values, index=df["questionID"])
    print(sr)


def test_series3():
    exercises1 = ["ex2", "ex4", "ex3","ex1"]
    dist1 = [True,False,False,True]

    exercises2 = ["ex3", "ex1", "ex4", "ex2"]
    dist2 = [True,True, False,False]

    df1  = pd.DataFrame({"questionID": exercises1, "auto": dist1})
    df2  = pd.DataFrame({"questionID": exercises2, "auto": dist2})
    df1.sort_values("questionID", inplace=True)
    df2.sort_values("questionID", inplace=True)
    #df2.sort_index(inplace=True)

    s1 = pd.Series(data = df1["auto"].values, index=df1["questionID"].values)
    s2 = pd.Series(data = df2["auto"].values, index=df2["questionID"].values)


    print(s1)
    print(s2)
    assert list(s1.index) == list(s2.index), "index mismatch"

def test_set_index():
    data = {"exercise": ["B","C","A","E","D"],
            "auto": [1,2,3,2,1],
            "criteria" : [2,1,3,2,2]
            }
    df = pd.DataFrame(data)
    print(df)
    df2 = df.set_index(["exercise"])
    print(df2)



if __name__ == "__main__":
    #test_indexing()
    #test_vector()
    test_set_index()
    pass    