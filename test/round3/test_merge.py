import unittest

import pandas as pd

import numpy as np

from dataproc.round3.merge import combine_solve_data


NAN = np.nan

class TestR3Merge(unittest.TestCase):

    
    def test_combine_solve_data(self):
        """
        Docstring for test_combine_solve_data
        
        Args:
            pass
        """
        solve_data = {"exercise": ["e1", "e2", "e3", "e4", "e5"],
                    "enough-info": [NAN, NAN, 3, NAN, NAN],
                    "correct-answer": [NAN, NAN, NAN, 2, NAN],
                    }
        
        default_data = {"exercise": ["e3","e3","e4"],
                        "field_id":["enough-info","correct-answer","enough-info"],
                        "result": [2,3,4] }

        solve_df = pd.DataFrame(solve_data)
        default_df = pd.DataFrame(default_data)

        combined_df = combine_solve_data(solve_df, default_df)

        self.assertEqual(combined_df.at[combined_df.index[2],"enough-info"], 3, "'enough-info' was modified in ex3")
        self.assertEqual(combined_df.at[combined_df.index[2],"correct-answer"], 3, "'correct-answer' was not updated correctly in ex3")
        self.assertEqual(combined_df.at[combined_df.index[3],"enough-info"], 4, "'enough-info' was not updated correcly in ex4")


        pass
