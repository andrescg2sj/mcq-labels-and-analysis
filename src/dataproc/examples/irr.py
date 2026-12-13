"""

Inter-Rater Reliability calculation examples.
"""

import os

from irrCAC.datasets import raw_4raters
from irrCAC.raw import CAC

import krippendorff

from dataproc.matrices import transpose

import pandas as pd
import numpy as np

from dataproc.reports.config import AUTOEVAL_PATH



TEST_DATA = """
1         1.0     1.0     NaN     1.0
2         2.0     2.0     3.0     2.0
3         3.0     3.0     3.0     3.0
4         3.0     3.0     3.0     3.0
5         2.0     2.0     2.0     2.0
6         1.0     2.0     3.0     4.0
7         4.0     4.0     4.0     4.0
8         1.0     1.0     2.0     1.0
9         2.0     2.0     2.0     2.0
10        NaN     5.0     5.0     5.0
11        NaN     NaN     1.0     1.0
12        NaN     NaN     3.0     NaN
"""

def parse_number(text):
    text = text.strip()
    if text == "NaN":
        return np.nan
    try:
        return int(text)
    except:
        return float(text)
    

def parse_data(str_data):
    table = []
    for line in str_data.splitlines():
        tokens = line.split()
        if len(tokens) > 0:
            number = tokens[0]
            data = tokens[1:]
            numeric_data = [parse_number(item) for item in data]
            table.append(numeric_data)
    return table



def test_GwetsAC1():

    ex_data = raw_4raters()
    

    cac_4raters = CAC(ex_data)
        #print(cac_4raters)
        
    ex_gwet = cac_4raters.gwet()
    print("Example")
    print(ex_gwet)

    print("---------------------")
    data = parse_data(TEST_DATA)
    t_data = transpose(data)
    d_data = {evaluator:data for evaluator, data in zip(["A", "B", "C", "D"], t_data)}
    df = pd.DataFrame(d_data)
    # Each rater is has its own column.
    cac = CAC(df)

    c_gwet = cac.gwet()
    print("Custom")
    print(c_gwet)


def test_Gwet_example2():
    """
    """
    # See also: rsq/compare.py
    
    path = os.path.join(AUTOEVAL_PATH,"data/model_labels/gpt-o4m-round3-tst1/evaluation.csv")
    crit_num = 6

    df = pd.read_csv(path)
    df.set_index(["questionID"], inplace=True)
    cac = CAC(df[[f"criteria {crit_num}", f"auto {crit_num}"]])

    c_gwet = cac.gwet()
    print(c_gwet)


    pass


str_vector1 = """
[nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan,nan, nan, nan, nan, nan, nan, nan, 0, nan, nan, 0, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, 0, nan, nan, nan, nan, nan, 0, 0, nan, nan, nan, nan, nan, nan, 0, nan, nan, 0, nan, nan, nan, nan, nan, 0, 0, nan, nan, nan, 0, nan, nan, nan, nan, nan, nan, nan, nan, nan, 0, nan, nan, nan, nan, nan, 0, nan, 0, nan, nan, nan, nan, nan, nan, 0, nan, nan, nan, nan, nan, nan, nan, 0, nan, nan, nan, nan, nan, nan, 0, nan, nan, nan, 0, 0, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan]
"""

str_vector2 = """[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1]"""

def parse_vector(str_vect):
    str_vect = str_vect.strip()
    if str_vect.startswith("["):
        str_vect = str_vect[1:]
    if str_vect.endswith("]"):
        str_vect = str_vect[:-1]
    return [np.nan if x.strip() == "nan" else int(x.strip()) for x in str_vect.split(",")] 


def show_overlapping(v_a, v_b):
    overlapping = 0
    coincidence = 0
    for a, b in zip(v_a,v_b):
        if np.isnan(a) or np.isnan(b):
            pass
        else:
            overlapping += 1
            if a == b:
                coincidence += 1
    print("overlapping:", overlapping)
    print("coincidence:", coincidence)
            


def test_krippendorff():
    #sv = parse_vector("[0,0,1,2,nan]")
    #print(sv)
    rdata = [parse_vector(str_vector1), parse_vector(str_vector2)]
    show_overlapping(rdata[0],rdata[1])
    
    nominal = krippendorff.alpha(reliability_data=rdata, level_of_measurement="nominal")
    print("nom:", nominal)
    pass


if __name__ == "__main__":
    #test_indexing()
    #test_vector()
    #test_Gwet_example2()
    #print("NAN:",np.isnan(np.nan))
    test_krippendorff()
    pass   