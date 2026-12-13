
import unittest

import pandas as pd

from dataproc.round3.extended import DIS_MERGED_DATA_FILE_R3, load_r3_merged_reviews_red
from dataproc.reports.common import _OLD_calculate_global_correction, calculate_global_correction, generate_mask_df, pseudocode_verification_gobal_corr
from dataproc.reports.rsqmain import RSQ1_calculate_quality



class TestRQsMain(unittest.TestCase):


    pass

    def test_calculate_errors(self):

        df = pd.DataFrame(data={"enough-info" : [0,1,2,1,3,0,1,0] ,
                                "correct-answer": [0,1,2,0,1,2,1,0],
                                "distinct-options": [1, 0, 0, 0, 1, 1, 1, 0],
                                "obviously-wrong": [0, 0, 0, 2, 2, 1, 1, 0], 
                                "code-correctness": [2, 2, 1, 1, 1, 2, 3, 0]
                                }
                                )
        #RQ1_calculate_quality(df)
        _OLD_calculate_global_correction(df, code_mask=False)
        #df2 = print(df2)
        self.assertEqual(df["b_enough-info"].sum(), 3)
        #print(df["b_enough-info"])
        self.assertEqual(list(df["correct"]).count(True),1)
        pass

    def test_calculate_errors_with_mask(self):
        df = load_r3_merged_reviews_red()
        #mask_df = genrate_mask_df(df)
        _OLD_calculate_global_correction(df, code_mask=True)

        self.assertLess(list(df["correct"].values).count(True), len(df), "All exercises cannot be correct")
        self.assertLess(len(df[df["correct"]]), len(df), "All exercises cannot be correct")

    def test_generate_mask_df(self):
        df = load_r3_merged_reviews_red()
        mask_df = generate_mask_df(df)

        self.assertEqual(len(mask_df), len(df), "Sizes do not match.")
        item_count = list(mask_df["code-correctness"].values).count(True)
        self.assertGreater(item_count, 0, "No active points in mask.")
        self.assertLessEqual(item_count, 40, "Too much active points in mask.")




    def test_pseudocode(self):


        df = pd.read_csv(DIS_MERGED_DATA_FILE_R3)
        redundant_df = df[df["users"] == 2]

        gc1_df = redundant_df.copy()
        gc2_df = redundant_df.copy()
        gc3_df = redundant_df.copy()

        _OLD_calculate_global_correction(gc1_df, code_mask = True)
        pseudocode_verification_gobal_corr(gc2_df)
        calculate_global_correction(gc3_df, code_mask = True)

        self.assertTrue(pd.Series.all(gc1_df["correct"] == gc2_df["correct"]), "Algorithms don't give the same result.")
        self.assertTrue(pd.Series.all(gc1_df["correct"] == gc3_df["correct"]), "Algorithms don't give the same result.")