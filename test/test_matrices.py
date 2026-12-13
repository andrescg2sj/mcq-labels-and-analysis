


from unittest import TestCase

from dataproc.matrices import transpose


class TestMatrices(TestCase):


    def test_transpose(self):
        a = [[1,2],[3,4]]
        b = [[1,3],[2,4]]
        self.assertEqual(transpose(a), b, "Not transposed correctly.")

        c = [[1,2,3],
             [4,5,6],
             [7,8,9]]
        d = [[1,4,7],
             [2,5,8],
             [3,6,9]]
        self.assertEqual(transpose(c), d, "Not transposed correctly.")
