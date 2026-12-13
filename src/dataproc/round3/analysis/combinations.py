

from dataproc.round3.config import R3_EXTENDED_FIELDS

from math import comb


def combinations(fields, length):
    if length == 0:
        yield []
        return
    if len(fields) == 0:
        return 

    for i, f in enumerate(fields):
        rest = fields[i+1:]
        for c in combinations(rest, length-1):
            yield [f] + c



def count_issue_combinations(df, issue_count : int):
    if issue_count == 0:
        return
    selected_df = df[df["defects"] == issue_count].copy()
    print("entries:", len(selected_df))

    # Possibilities:
    # Combinations(n items, issue_count)
    # where n = number of fields (i.e. len(R3_EXTENDED_FIELDS))

    N = len(R3_EXTENDED_FIELDS)
    print("fields:", N)
    print("choices:", issue_count)

    C = comb(N,issue_count)
    print("Combinations:",C)
    # -----------

    
    combs = [set(c) for c in combinations(R3_EXTENDED_FIELDS, issue_count)]
    assert len(combs) == C, "Combinations mismatch"

    counts = [0]*len(combs)

    for idx in selected_df.index.values:
        items = [item for item in R3_EXTENDED_FIELDS if selected_df.at[idx, item] != 0]
        key = set(items)
        i = combs.index(key)
        counts[i] += 1

    for cmb, num in zip(combs, counts):
        if num > 0:
            print(cmb, num)


        #get items
