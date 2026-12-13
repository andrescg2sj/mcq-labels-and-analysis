import unittest

import pandas as pd

from dataproc.round3.charts import calc_bubble_sizes


class TestRound3Extended(unittest.TestCase):

    

    
    def test_calc_sizes(self):
        x = [1,2,2,2,2,3,3,3,4]
        y = [5,6,6,6,6,7,7,7,3]
        df = pd.DataFrame({"x": x, "y": y})


        bubbles_df = calc_bubble_sizes(df, dep_var = "y", indep_var = "x")
        self.assertEqual(len(bubbles_df), 4, "Wrong number of bubbles")
        self.assertIn("size", bubbles_df, "Size column missing in dataframe. Columns:"+str(df.columns))
        sdf = bubbles_df.sort_values("x")
        self.assertEqual(list(map(int, sdf["x"].values)), [1,2,3,4], "Wrong order:" + str(sdf["x"].values) )
        self.assertEqual(list(map(int, sdf["size"].values)), [1,4,3,1], "Wrong bubble sizes:" + str(sdf["size"].values) )

