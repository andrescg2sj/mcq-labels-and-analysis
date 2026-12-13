"""
EvalOpTools metrics

See EvalOpTools/src/evaloptools/ape/metrics.py    
"""

import argparse
import os

from math import sqrt

from sklearn.metrics import f1_score

from dataproc.autorev.samples import load_table

import pandas as pd


REVLEARN_SCORES = ["basic","quantity", "f1"]


def retrieve_data(path, crit_num):
    if os.path.isdir(path):
        path = os.path.join(path, "evaluation.csv")

    
    data = load_table(path)
    return {"human" : [int(x) for x in data[f"criteria {crit_num}"]],
            "auto": [int(x) for x in data[f"auto {crit_num}"]]}



def extract_results(iter_path, crit_num, mode="basic"):
    """Calculate the error function (given by `mode`) for an iteration.

    Args:
        iter_path (_type_): Path of the folder that contains the iteration info (fundamentally, the `evaluation.csv`).
        crit_num (_type_): number that identifies the criteria in the automatic reviewer.
        mode (str, optional): _description_. Defaults to "basic".

    Returns:
        _type_: _description_
    """

    #data = retrieve_data(iter_path)
    data = retrieve_data(iter_path, crit_num)

    
    score = error_func(data["human"], data["auto"], mode)
    return score


def GwetsAC1_for_prediction(reference, predicted):
    df = pd.DataFrame({"criteria": reference, "auto": predicted})
    

    


def extended_error_func(reference :list, predicted: list, mode = "basic"):
    if mode == "GwetsAC1":
        pass
    elif mode == "Cohen":
        pass
    
    return error_func(reference, predicted, mode)

def error_func(reference :list, predicted: list, mode = "basic"):
    """This function is expected to mirror exactly the one implemented in revlearn.

    Args:
        reference (list): _description_
        predicted (list): _description_
        mode (str, optional): _description_. Defaults to "basic".

    Raises:
        NotImplementedError: _description_

    Returns:
        _type_: _description_
    """
    if mode == "basic":
       return basic_errror_func(reference, predicted)
    elif mode == "quantity":
        # favour quantity
        return sum([sqrt(abs(x-y)) for x, y in zip(reference, predicted)])
    elif mode == "f1":
        return f1_score(reference, predicted, average="weighted")

    raise NotImplementedError(f"Mode: {mode}")


def basic_errror_func(reference :list, actual: list):
    return sum([abs(x-y) for x, y in zip(reference, actual)])


def calculate_parameter(parameter: str, crit_num: int, path):
    data = retrieve_data(path, crit_num)
    #TODO

    pass

if __name__ == "__main__":

    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="subcommand")
    parser_sc = subparsers.add_parser("score", help="Replicate revlearn score calculation")
    parser_sc.add_argument("path", help=".csv file or folder containing it.")
    parser_sc.add_argument("criteria", type=int, help="Criteria number")
    parser_sc.add_argument("-m", "--mode", choices=REVLEARN_SCORES, default="f1")
    parser_cc = subparsers.add_parser("calc", help="Calculate specific parameters")
    parser_sc.add_argument("parameter",  help="parameter to calculate")
    parser_sc.add_argument("path", help=".csv file or folder containing it.")
    parser_sc.add_argument("criteria", type=int, help="Criteria number")


    args = parser.parse_args()

    if args.subcommand == "score":
        value = extract_results(args.path, args.criteria, args.mode)
        print("Value:", value)
    

