from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from dataproc.round3.config import R3_EXTENDED_FIELDS, R3_NUM_OPTIONS


import numpy as np
import pandas as pd

from dataproc.round3.layout import DetailLog

DETAIL = DetailLog()


def fine_item_correlation(df, expand = []):

    for f in R3_EXTENDED_FIELDS:
        if R3_NUM_OPTIONS[f] > 2:
            expand.append(f)


    fields = R3_EXTENDED_FIELDS.copy()
    for ex in expand:
        fields.remove(ex)
    #selected_df = df[R3_EXTENDED_FIELDS]
    if len(fields) > 0:
        new_df = df[fields].copy()
    else:
        new_df = pd.DataFrame(index=df.index)

    for option in expand:
        for i in range(R3_NUM_OPTIONS[option]):
            title = f"{option}_{i}"
            new_df[title] = np.where(df[option] == i, 1, 0)

    print(new_df)
    #extender
    #2,5
    #posibles: 6 (apropiada), 7 (clara)
    df_corr = new_df.corr()

    filtered_corr = df_corr.copy()
    for option in expand:
        items = list(range(R3_NUM_OPTIONS[option]))

        for i in range(R3_NUM_OPTIONS[option]):
            others = items.copy()
            others.remove(i)
            for j in others:
                title_i = f"{option}_{i}"
                title_j = f"{option}_{j}"
                filtered_corr.at[title_i,title_j] = np.nan
                filtered_corr.at[title_j,title_i] = np.nan


    #reshape to linear
    data = {"item_i" : [], "item_j":[], "value": [], "abs":[]}
    for i in filtered_corr.index.values:
        for j in filtered_corr.index.values:
            if i == j:
                continue
            data["item_i"].append(i)
            data["item_j"].append(j)
            data["value"].append(filtered_corr.at[i,j])
            data["abs"].append(abs(filtered_corr.at[i,j]))
    linear_df = pd.DataFrame(data=data)
    linear_df = linear_df[(~linear_df["value"].isna()) & (linear_df["abs"] > 0.1)]
    linear_df = linear_df.sort_values(by=["abs"])
    print(linear_df)


    return filtered_corr


def study_linear_regression(grp_df, dep_var : str, indep_var : str):

    X = grp_df[[indep_var]]
    y = grp_df[dep_var]

    print("Var. indep:", indep_var)
    print("Var. dep:", dep_var)

    model = LinearRegression()
    #model.fit(X, y)  # Train the model
    model.fit(X.values, y.values)  # Train the model (avoid feature names warning)

    slope = model.coef_[0]
    inter = model.intercept_

    print(f"Coefficient (Slope): {slope:.3f}")
    print(f"Intercept: {inter:.3f}", )

    y_pred = model.predict(X.values)

    #mae = mean_absolute_error(y, y_pred)
    mse = mean_squared_error(y, y_pred)
    r2 = r2_score(y, y_pred)

    #print(f"Mean Absolute Error (MAE): {mae:.3f}")
    print(f"Desviación estándar al cuadrado (Mean Squared Error, MSE): {mse:.3f}")
    print(f"Puntuación R-cuadrado: {r2:.3f}")



    if DETAIL.level > 0:
        err = y - y_pred
        var = sum([x**2 for x in err])/len(err)
        ste = np.sqrt(var)
        print("---")
        print(f"var: {var:.3f}")
        print(f"ste: {ste:.3f}")
    return model


def defects_distribution(df, show=False, write=False):
    """
    See:
    - write_defects_dist_table()
    - show_defects_distribution()


    """

    print("exercises:", len(df))

    defects_data = dict()

    fields = R3_EXTENDED_FIELDS
    for item in fields:
        values = list(df[item].values)
        defects_data[item] = len(values) - values.count(0)
    return defects_data


