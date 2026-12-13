
import pandas as pd

import unittest
from dataproc.agreements import count_agreed_items, get_agreed_data, get_agreed_exercises
from dataproc.groupstats import encode_agreement
from dataproc.quant.sources import ALL_USERS_R2, CHECKBOX_IDS, ANONYMIZED_DATA_R2
from dataproc.statistics import _old_get_perfect_exercises, type_unescape
import random
from collections.abc import Callable

from dataproc.statmetrics import average_bools, count_exercises_per_user_count, count_users_per_exercise


def random_bool():
    """Generate a random boolean value."""
    return random.choice([True, False])

def generate_checkbox_values():
    return [random_bool() for _ in range(len(CHECKBOX_IDS))]

def disagreed_items(items : list[bool], agreed: int) -> list[bool]:
    """Generate a list of boolean values where the first 'agreed' items are True and the rest are False."""
    mask =  [True] * agreed + [False] * (len(items) - agreed)    
    return [items[i] if mask[i] else not items[i] for i in range(len(items))]



class TestStatistics(unittest.TestCase):

    
    def test_count_agreed_items(self):
        
        #build a dataframe with columns 'exercise' and 'username'

        userA_data = generate_checkbox_values()
        agreed =  len(CHECKBOX_IDS) // 2
        userB_data = disagreed_items(userA_data,agreed)

        
        data = {
            'exercise': ['exercise1', 'exercise1'],
            'username': ['userA', 'userB']
        }
        for i, checkbox_id in enumerate(CHECKBOX_IDS):
            data[checkbox_id] = [userA_data[i], userB_data[i]]

        diff = sum([1 for i in range(len(CHECKBOX_IDS)) if userA_data[i] != userB_data[i]])
        self.assertEqual(diff, len(CHECKBOX_IDS) - agreed, "The number of disagreed items is incorrect.") 


        df = pd.DataFrame(data)
        columns = ['exercise'] + CHECKBOX_IDS + ['username']
        df.reindex(columns=columns)

        count = count_agreed_items(df, CHECKBOX_IDS)
        self.assertEqual(count, agreed, "The count of agreed items is incorrect.")


    def test_type_unescape(self):

        res_T = type_unescape("_True")
        self.assertIsInstance(res_T, bool, "Escaped boolean was not decoded properly.")
        self.assertTrue(res_T, "Escaped value was not decoded correctly (should be True)")

        res_F = type_unescape("_False")
        self.assertIsInstance(res_F, bool, "Escaped boolean was not decoded properly.")
        self.assertFalse(res_F, "Escaped value was not decoded correctly (should be False)")

        res_F = type_unescape("False")
        self.assertIsInstance(res_F, str, "String was unnecesarily unescaped.")
        self.assertEqual(res_F, "False", "The string whas changed")


    def avg_bool_sequence(self, sequence, expected_result, func : Callable , digits=None):

        data = {
            "checkbox": sequence,
            "username": [f"user{i}" for i in range(len(sequence))]
        }

        df = pd.DataFrame(data)
        if digits is None:
            self.assertEqual(expected_result, func(df, "checkbox"), "The calculation did not result as expected")
        else:
            self.assertAlmostEqual(expected_result, func(df, "checkbox"), digits, "The calculation did not result as expected")
    

    def test_average_bools(self):
        self.avg_bool_sequence([True,False,True], 0.667, average_bools, digits=2)
        self.avg_bool_sequence([True,False,False, True], 0.5,average_bools, digits=2)
        self.avg_bool_sequence([False,False,False], 0,average_bools, digits=2)
        self.avg_bool_sequence([True, True, True], 1,average_bools, digits=2)



    def test_encode_agreement(self):
        self.avg_bool_sequence([True,False,True], "D", encode_agreement)
        self.avg_bool_sequence([True,True,True], "True", encode_agreement)
        self.avg_bool_sequence([False,False,False], "False", encode_agreement)


    def test_count_users_per_exercise(self):
        df = pd.DataFrame({"exercise":["e1","e2","e3","e4","e5","e6"], 
                           "username":["user1","user1", "user1","user2","user2","user3"]})
        users_df = count_users_per_exercise(df)
        check = {"user1":3, "user2":2, "user3":1, "user4":0}
        for username, count in check.items():
            self.assertEqual(count, sum(users_df[username].values),f"Wrong count for {username}.")




    def test_count_exercises_per_user_count(self):
        df = pd.DataFrame(index=["ex1","ex2","ex3"], data={"user1":[0,1,1], "user2":[0,0,2]})
        exercise_counts = count_exercises_per_user_count(df)
        for n, exercises_list in enumerate(exercise_counts):
            for exercise in exercises_list:
                count = df.at[exercise, "user1"] + df.at[exercise,"user2"]
                self.assertEqual(n, count)
                pass






    def test_stats(self):

        df = pd.read_csv(ANONYMIZED_DATA_R2)
        #count_exercises(df)

        users_df = count_users_per_exercise(df)
        print(f"User counts DataFrame: {len(users_df)} rows")
        exercise_counts = count_exercises_per_user_count(users_df)
        

        redundant_exercises = sum(exercise_counts[2:], [])
        redex_df = df[df['exercise'].isin(redundant_exercises)]

        agreed_exercises = get_agreed_exercises(redex_df, CHECKBOX_IDS)
        #print(f"Agreed exercises: {len(agreed_exercises)}")
        agreed_df = get_agreed_data(df, CHECKBOX_IDS, exercises=agreed_exercises)

        perfect_ex = _old_get_perfect_exercises(agreed_df, CHECKBOX_IDS)

        for exercise in perfect_ex:
            exercise_df = df[df["exercise"] == exercise]
            self.assertGreater(len(exercise_df), 1,  "Exercise is not redundant:"+exercise)
            pass

