

from unittest import TestCase
import pandas as pd

from dataproc.reports.compare import Holms_correction,  get_redundant_exercises, green_light_from_evaluation

class TestCompare(TestCase):

    def test_get_redundant_exercises(self):

        df = pd.DataFrame({"exercise": ["A","A", "B","B", "C","C", "D"], 
                           "username":["x","y","x","z","y","y", "z"]})

        exercises = get_redundant_exercises(df)
        self.assertSetEqual(set(exercises),{"A","B"}, "Wrong user set.")
        

    def test_green_light_from_evaluation(self):

        exercises = ["ex2", "ex4", "ex3","ex1"]
        data = [1, 2, 3, 4]

        df = pd.DataFrame(data = {"questionID": exercises, 
                                  "auto 6": data})

        crit_name = "auto 6"
        gl = green_light_from_evaluation(df, crit_name)
        self.assertTrue(set(gl.index) == set(exercises), "Indices do not match")
        self.assertTrue(gl["ex2"], "Wrong value for ex2")
        others  = exercises.copy()
        others.remove("ex2")
        for ex in others:
            self.assertFalse(gl[ex], f"Wrong value for {ex}")




    def test_Holms_correction(self):
        # https://www.statisticshowto.com/holm-bonferroni-method/

        #H1 = 0.01
        #H2 = 0.04
        #H3 = 0.03
        #H4 = 0.005
        items = ["H1","H2","H3","H4"]
        values = [0.01,0.04,0.03, 0.005]
                
        
        test_df = pd.DataFrame({"item": items, "p_value": values})
        rejected = Holms_correction(test_df)
        self.assertSetEqual(set(rejected), {"H4", "H1"}, "Correction failed.")

