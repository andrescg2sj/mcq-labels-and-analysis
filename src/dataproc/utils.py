
SEPARATOR_LEN = 20
END_LINE = "\n"

from datetime import datetime

def separator(length=SEPARATOR_LEN):
    return "-"*length

#########################
## Operations with lists
#########################

def load_list(filename):
    with open(filename, "rt") as file_in:
        return [item.strip() for item in file_in.readlines()]


def save_list(items, filename):
    with open(filename, "wt") as file_out:
        for item in items:
            file_out.write(item + END_LINE)

def show_list(items : list | set, indent : int=0):
    for item in items:
        print(" "*indent, item)

#########################
## Operations with dicts
#########################

def show_dict(data, labels = None):
    if labels is None:
        for key, value in data.items():
            print(f"{key}:",value)
        return
    for key, value in data.items():
        print(f"{labels[key]}:",value)


#########################
## Timestamps
#########################


def get_timestamp():
    return datetime.now().strftime("%Y%m%d-%H%M%S")


def reverse_map(given_map: dict):
    return {v: k for k, v in given_map.items()}
