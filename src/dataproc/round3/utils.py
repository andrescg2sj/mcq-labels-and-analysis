from dataproc.round3.config import DIRECT_MERGE_FIELDS


import csv


def diff_fields_as_dict(rows):
    """_summary_

    Args:
        rows (list): list por pairs (exercise,field)
    """
    diff_fields = dict()
    for row in rows:
        exercise = row[0]
        field = row[1]
        e_fields = diff_fields.get(exercise,[])
        e_fields.append(field)
        diff_fields[exercise] = e_fields
    return diff_fields


def load_diff_fields(path=DIRECT_MERGE_FIELDS):
    with open(path, "rt") as file_in:
        csvreader = csv.reader(file_in)
        rows = [row for row in csvreader]
    return diff_fields_as_dict(rows)