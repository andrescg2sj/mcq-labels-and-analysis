


import csv
import os
import unittest

import pandas as pd

from dataproc.round1.r1original import R1_CHECKBOX_IDS
from dataproc.round3.basic import DATA_FILE_R3, PARTIAL_USERS, count_diff_indicators, get_review_users
from dataproc.round3.config import R3_FIELD_IDS
from dataproc.statmetrics import count_differences_by_indicator
from dataproc.tasks import read_distribution


FINAL_ENTRIES = 345

DIST_PATH = os.path.expanduser("data/tasks/dist3-r3.txt")

COMPLETED_USERS = ['user7','user5','user3','user4','user1','user6']

EXERCISES_PREFIX = "andres/20251210-round3/chain03/"

MLG_COMPLETED = """
result-chain03-68
result-chain03-75
result-chain03-38
result-chain03-144
result-chain03-147
result-chain03-5
result-chain03-96
result-chain03-66
result-chain03-27
result-chain03-2
result-chain03-60
result-chain03-44
result-chain03-45
result-chain03-95
result-chain03-91
result-chain03-82
result-chain03-26
result-chain03-34
"""

class TestRound3Basic(unittest.TestCase):

    def setUp(self):

        self.diff_df =  pd.DataFrame({"exercise":["ex1", "ex2","ex3", "ex4","ex5","ex6"],
                           "item1":[1, "D",3,4,"D",6],
                           "item2":[10,11 ,"D",14,"D",20]
                           })
    
    def test_usernames(self):

        df = pd.DataFrame({"exercise":["ex1", "ex2","ex3", "ex1","ex2","ex3"],
                           "username":["alice","alice","alice","bob","bob","charlie"]})
        
        d = get_review_users(df)

        self.assertEqual(len(d["ex1"]),2, "Wrong number of users")
        self.assertIn("alice",d["ex1"])
        self.assertIn("bob",d["ex1"])

        self.assertIn("charlie",d["ex3"])

        df2 = pd.read_csv(DATA_FILE_R3)
        self.assertEqual(len(df2["exercise"].unique()),180,"Unexpected number of rows")


    def test_count_diff_indicators(self):

        
        #for item in df.columns.to_list():
        #    df[item].apply(lambda x: int(x == "D"))
        
        #df.apply(lambda x: int(x == "D"))
        
        diff = count_diff_indicators(self.diff_df[["item1","item2"]])
        print(diff)
        

    def test_count_differences_by_indicator(self):

        dbi = count_differences_by_indicator(self.diff_df, fields=["item1","item2"])
        self.assertEqual(dbi["item1"], 2)
        self.assertEqual(dbi["item2"], 2)

    def test_data_basic(self):

        with open(DATA_FILE_R3, "rt") as file_in:
            csvreader = csv.reader(file_in)

            header = next(csvreader)
            for field in R3_FIELD_IDS + ["exercise","username"]:
                self.assertIn(field, header, "Missing field: "+field)

        
            count = 0
            for row in csvreader:
                count += 1
                pass
            self.assertEqual(count,FINAL_ENTRIES, "Unexpected number of data rows")

    def check_exercise_list(self, selected_df : pd.DataFrame, exercises : list[str]):
        self.assertEqual(len(selected_df), len(exercises), "Number of items do not match.")
        selected_exc = set(selected_df["exercise"].values)
        self.assertEqual(set(exercises), selected_exc, "Sets do not match.")



    def test_data_detailed(self):
        df = pd.read_csv(DATA_FILE_R3)

        column_names = [str(col) for col in df.columns]
        for field in R3_FIELD_IDS + ["exercise","username"]:
            self.assertIn(field, column_names, "Missing field: "+field)

        self.assertEqual(len(df),FINAL_ENTRIES, "Unexpected number of rows")


        dist = read_distribution(DIST_PATH)

        for username in COMPLETED_USERS:
            exercises = dist[username]
            selected_df = df[df["username"] == username]
            self.check_exercise_list(selected_df, exercises)

            pass

        items = [EXERCISES_PREFIX + item + ".json" for item in MLG_COMPLETED.split()]
        selected_df = df[df["username"] == "user8"]
        self.check_exercise_list(selected_df, items)
        
