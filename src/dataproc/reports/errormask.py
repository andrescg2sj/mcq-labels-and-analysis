import json
import os
import pandas as pd

from dataproc.utils import END_LINE, load_list, show_list
from labeler.presentation.content import ContentFormatter
from report.basics import export_exercise_html


#Tabla que asigna a cada ejercicio su tipo de ejercicio 
# - de los nueve tipos generados: identify-true, identify-false, finish-statement, correct-completion, select-output, is-code-correct, seelct-input, select-value, open-type
SRC_PATH = "data/mcqs/types/r3-final-ex-types.csv"

#Lista de ejercicios identificados manualmente con temática de "buscar error"
TYPE9_ERROR_EXERCISES = "data/mcqs/types/type9-error-exercises.txt"

def types_as_dict(type_df):
    tdict = dict()
    for index, row in type_df.iterrows():
        exc = row["exercise"]
        exc_type = row["type"]
        tdict[exc] = exc_type
    return tdict



def cc_mask_vector(df : pd.DataFrame, tdict : dict = None) -> list[bool]:
    """This function creates a mask vector that signals errors required in Q5 ('Code Correct')

    Args:
        df (pd.DataFrame): DataFrame that contains the columns 'exercise' and 'code-correctness'
        tdict (dict, optional): _description_. Defaults to None.

    Returns:
        list[bool]: A mask vector that signals where an error is required in the code.
    """
    if tdict is None:
      
        types_df = pd.read_csv(SRC_PATH)
        # a map from each exercise to its exercise type.
        tdict = types_as_dict(types_df)

    #exercises of type 9 that require an error
    type9_err = load_list(TYPE9_ERROR_EXERCISES)

    vector = []
    for i, row in df.iterrows():
        exercise = row["exercise"]
        # La máscara es el criterio de "luz verde" para el indicador 'Code Correct' (Q5)
        mask = (tdict[exercise] in ['correct-completion','is-code-correct'] or exercise in type9_err) and \
             row["code-correctness"] in [0,1]
        vector.append(mask)
            
    return vector
    #return [(tdict[exercise] in ['correct-completion','is-code-correct']) for exercise in df["exercise"].values]


def show_open_type_exercises():
    types_df = pd.read_csv(SRC_PATH)
    tdict = types_as_dict(types_df)

    open_exc = [exercise for exercise in tdict.keys() if tdict[exercise] == "open-type"]
    show_list(open_exc)
    print("count:", len(open_exc))

    EXERCISES_PATH = os.path.expanduser("data/mcqs")
    
    formatter = ContentFormatter(interactive=False, highlight=False)

    with open("out/open-type-exercises.html", "wt") as file_out:


        for exercise in open_exc:
            exercise_path = os.path.join(EXERCISES_PATH, exercise)
            with open(exercise_path, "rt") as file_in:
                exc_data = json.load(file_in)
            file_out.write(f"<h2>{exercise_path}</h2>")
            html = export_exercise_html(exc_data, formatter=formatter)
            file_out.write(html)
            file_out.write("<hr />"+END_LINE)

                
        
            


if __name__ == "__main__":

    show_open_type_exercises()

