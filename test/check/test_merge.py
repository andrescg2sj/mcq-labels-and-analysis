

from unittest import TestCase
import pandas as pd
import numpy as np

from dataproc.check.merge import count_datapoints, get_value

class TestMerger(TestCase):

    def test_get_value(self):

        df = pd.DataFrame({"exercise":["a","b","b","c"], "field_id":["x","x","y","z"], "result":[1,2,3,4]})

        x = get_value(df, "b", "y")
        self.assertEqual(x, 3,f"Expected: 3. Found: {x}")
        y = get_value(df, "a", "x")
        self.assertEqual(y, 1,f"Expected: 3. Found: {y}")

    def test_count_datapoints(self):

        df = pd.DataFrame({"a": [np.nan, 1, 2], "b":[np.nan, np.nan, 1], "c":[np.nan, np.nan, np.nan]})
        df2 = pd.DataFrame({"a": [3, 1, 2], "b":[4,6,7]})

        n = count_datapoints(df, ["a","b","c"])
        self.assertEqual(n, 3, f"Wrong count: {n}")
        self.assertEqual(count_datapoints(df), 0, "Should have count none.")
        self.assertEqual(count_datapoints(df2, ["a","b"]), 6, f"Wrong count: {n}")