
import unittest

from dataproc.quant.methods import combine_distributions
import pandas as pd

class TestMethods(unittest.TestCase):


    def test_combine_distributions(self):

        exercises1 = ["ex2", "ex4", "ex3","ex1"]
        dist1 = [True,False,False,True]

        exercises2 = ["ex3", "ex1", "ex4", "ex2"]
        dist2 = [True,True, False,False]


        s1 = pd.Series(data = dist1, index=exercises1)
        s2 = pd.Series(data = dist2, index=exercises2)
        


        data = combine_distributions(s1, s2)
        a = list(data["a"]).count(True)
        b = list(data["b"]).count(True)
        c = list(data["c"]).count(True)
        d = list(data["d"]).count(True)
        self.assertEqual(a+b+c+d, len(data), "Sizes do not match")

