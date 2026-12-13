
import pandas as pd
from dataproc.reports.common import _OLD_calculate_global_correction
from dataproc.reports.common import error_distribution


import numpy as np
#import matplotlib.pyplot as plt

PLOT_PARAMS = {}

#Ref: https://www.geeksforgeeks.org/pandas/bar-plot-in-matplotlib/
def plot_error_proportion_mlt(x_categories, y_values, percent_values):
    """Matplotlib inplementation
    
    """
    N = 5

    boys = (20, 35, 30, 35, 27)
    girls = (25, 32, 34, 20, 25)
    ind = np.arange(N)   
    width = 0.35  

    """
    fig = plt.subplots(figsize =(10, 7))
    p1 = plt.bar(ind, boys, width)
    p2 = plt.bar(ind, girls, width,
                bottom = boys)

    plt.ylabel('Contribution')
    plt.title('Contribution by the teams')
    plt.xticks(ind, x_categories)
    plt.yticks(np.arange(0, 81, 10))
    plt.legend((p1[0], p2[0]), ('boys', 'girls'))

    plt.show() """






if __name__ == "__main__":

    pass