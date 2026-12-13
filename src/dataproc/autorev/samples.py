"""
See EvalOpTools/evaloptools/ape/samples.py    

"""
import csv

def load_table(filename):

    with open(filename, "rt") as file_in:
        csvreader = csv.reader(file_in)
        headers = next(csvreader)
        data = {key:[] for key in headers}
        for row in csvreader:
            for key, value in zip(headers,row):
                data[key].append(value)
    return data
