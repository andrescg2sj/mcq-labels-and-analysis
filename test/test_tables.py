



import unittest
from report.tables import Table


class TestStatistics(unittest.TestCase):


    def test_fitler_table(self):
        table = Table(names=["A", "B", "C"])
        table.columns[0].add_all([1, 2, 3])
        table.columns[1].add_all([4, 5, 6])
        table.columns[2].add_all([7, 8, 9])

        #filtered_table = #filter_table(table, lambda row: row[0] > 1)
        filtered_table = table.filter({"A": 2})

        self.assertEqual(filtered_table.headers(), ["A", "B", "C"])
        self.assertEqual(filtered_table.count_rows(), 1)
        dm = filtered_table.get_data_matrix()
        self.assertEqual(dm.rows, [[2, 5, 8]])

        ft2 = table.filter({"A": 2, "B":5})
        self.assertEqual(ft2.count_rows(), 1)

        ft3 = table.filter({"A": 2, "B":7})
        self.assertEqual(ft3.count_rows(), 0)
        
