
import random
import unittest

import pandas as pd

from dataproc.groupstats import group_table
from dataproc.round3.config import R3_FIELD_IDS

def gen_mask(size, items):
    if items >= size:
        return [1]*size
    if items == 0:
        return [0]*size
    
    mask = [1]* items + [0]*(size-items)
    random.shuffle(mask)
    return mask

def sum_vectors(a, b):
    return [x + y for x,y in zip(a,b)]


class TestGroupStats(unittest.TestCase):

    def test_group_table(self):
        
        df = pd.DataFrame({"exercise": ["e1", "e1","e2"],
                           "enough-info": [1, 0,1],
                           "correct-answer": [0,0,2],
                           "obviously-wrong": [1,1,3],
                           "username": ["userA", "userB", "userA"]
                           }
                        )
        
        grp_df = group_table(df,cmp_columns=["enough-info", "correct-answer", "obviously-wrong"])
        self.assertEqual(len(grp_df), 2, "Wrong number of grouped elements.")
        self.assertEqual(grp_df.at["e1", "enough-info"], "D", "group table did not detect difference.")
        for field in ["correct-answer", "obviously-wrong"]:
            self.assertNotEqual(grp_df.at["e1", field], "D", "group table detected false difference: "+field)

        
        users = ["userA","userB", "userC"]
        header = ["exercise"] + R3_FIELD_IDS + ["username"]
        data = {f: [] for f in header}

        masks = {}
        for i in range(20):
            exercise = f"e{i}"
            selected_users = users.copy()
            selected_users.remove(users[i%len(users)])
            options = [1,2,3,4]
            labels = random.choices(options, k=len(R3_FIELD_IDS))
            mask = gen_mask(len(R3_FIELD_IDS), random.randint(0,3))
            masks[exercise] = mask
            
            for u in selected_users:
                row = [exercise] + labels + [u]
                for h,r in zip(header,row):
                    data[h].append(r)
                labels = sum_vectors(labels, mask)
                
                
        df = pd.DataFrame(data)
        grp_df = group_table(df,cmp_columns=R3_FIELD_IDS)
        for e in masks.keys():
            row = grp_df.loc[e]
            for f, m in zip(R3_FIELD_IDS,masks[e]):
                if m == 1:
                    self.assertEqual(row[f], "D")
                else:
                    self.assertNotEqual(row[f], "D")
        










