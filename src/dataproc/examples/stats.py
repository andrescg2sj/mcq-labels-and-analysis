from dataproc.agreements import compare
from dataproc.quant.sources import CHECKBOX_IDS, DEFAULT_DATA
from dataproc.statistics import _old_get_perfect_exercises


import pandas as pd
import numpy as np

def test_perfect_exercises():
    path = "res/test/test_perfect.csv"
    df = pd.read_csv(path)
    perfect_ex = _old_get_perfect_exercises(df, CHECKBOX_IDS)
    print(f"Perfect exercises: {len(perfect_ex)}")


def test_compare():
    path = DEFAULT_DATA
    df = pd.read_csv(path)
    compare(df, users=["user3", "user10", "user1",], filename="out/compare3.csv")


def test_dataframe():
    names = ["Ana", "Berto", "Carlos"]
    present = [True, False, True]

    df = pd.DataFrame({"name": names, "present": present, "age": [1, 2, 3]})
    #print(df)
    print(df[["name", "age"]])


def test_indexing():
    names = ["Ana", "Berto", "Carlos", "Diego"]
    edad = [20, 25, 30, 15]
    sueldo = [1000,2000, 3000, 4000]

    df = pd.DataFrame({"name": names, "age": edad, "salary":sueldo})
    ids = list(df["age"] == 15).count(True)
    print("items:", ids)
    numeric = df[["age", "salary"]]
    assert type(numeric) == pd.DataFrame
    assert len(numeric) == len(names)

    deltas = pd.DataFrame(index = df.index, data={"age": df["age"] % 2 == 0, "salary": df["salary"] > 2500})
    print(deltas)

    print("columns:",df.columns.to_list())


def test_vector():

    x = np.int8([True, False,True])
    print(x)
    

def test_load():

    path = DEFAULT_DATA
    df = pd.read_csv(path)
    print("--types--")
    print(df.dtypes)
    print("--data--")
    print(df)



if __name__ == "__main__":
    #test_indexing()
    #test_vector()
    #print("NAN:",np.isnan(np.nan))
    pass    