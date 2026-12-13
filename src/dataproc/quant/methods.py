"""
Statistical Methods
"""


from statsmodels.stats.contingency_tables import mcnemar

from scipy.stats import chi2
import numpy as np
import pandas as pd


def combine_distributions(dist1 : pd.Series, dist2: pd.Series):
    """
    """

    sd1 = dist1.sort_index()
    sd2 = dist2.sort_index()
    assert list(sd1.index) == list(sd2.index), "Index mismatch"
    data = pd.DataFrame(index=sd1.index, data={"D1": sd1.values, "D2": sd2.values})

    #          D2
    #       1   0
    # D1 1  a   b
    #    0  c   d  


    data["a"] = data["D1"] & data["D2"]
    data["b"] = (~data["D2"])& data["D1"]
    data["c"] = (~data["D1"])& data["D2"]
    data["d"] = (~data["D1"])& (~data["D2"])
    return data


def exact_McNemar(table : list[list]):
    """_summary_

    Args:
        dist1 (list[bool]): _description_
        dist2 (list[bool]): _description_
    """

   
    np_table = np.array(table)
    result = mcnemar(np_table, exact=True)  # exact=False for asymptotic
    print(result)
    #print(f"p-value = {p_value:.4f}")
    return result.statistic, result.pvalue
    pass

def McNemar_contingency_table(dist1 : pd.Series, dist2: pd.Series):
    data = combine_distributions(dist1, dist2)

    a = list(data["a"]).count(True)
    b = list(data["b"]).count(True)
    c = list(data["c"]).count(True)
    d = list(data["d"]).count(True)

    total =a+b+c+d 
    assert total == len(data), f"Sum does not match: {total}."

    return [[a,b],[c,d]]


def McNemar(table: list[list]):
    """_summary_

    Args:
        table (list[list]): matrix [[a,b],[c,d]]

    Returns:
        _type_: _description_
    """
    #     
    #   +  -
    #+  a  b
    #-  c  d

    #a = d1 & d2
    #d = (¬d1) & (¬d2)
    #b = (not d2) & d1
    #c = (not d1) & d2
    a = table[0][0]
    b = table[0][1]
    c = table[1][0]
    d = table[1][1]
   
    print("a,b,c,d = ",a,b,c,d)
    
    


    # See: https://statisticsfundamentals.com/hypothesis-testing/mcnemars-test/

    # Standard McNemar statistic (no continuity correction)
    if (b+c)== 0:
        return np.nan, np.nan
    chi2_stat = (b - c)**2 / (b + c)
    p_value = 1 - chi2.cdf(chi2_stat, df=1)

    print(f"χ² = {chi2_stat:.4f}")
    print(f"p-value = {p_value:.4f}")
   
    # With continuity correction (Edwards's formula)
    chi2_cc = (abs(b - c) - 1)**2 / (b + c)
    p_cc = 1 - chi2.cdf(chi2_cc, df=1)
    print(f"χ² (corrected) = {chi2_cc:.4f}, p = {p_cc:.4f}")
    return chi2_stat, p_value



