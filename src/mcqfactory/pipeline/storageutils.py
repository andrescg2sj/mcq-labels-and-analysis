import csv
from mcqfactory.utils.text.basic import unescape

ALL = -1

class CSVStorage:
    """Stub class. See MCQFactory
    """
    COLUMNS =  ["isotime","scope", "key", "value"]


class CSVStorageReader:

    def __init__(self, filename):
        self.registers = []
        with open(filename, "rt") as file_in:
            csvreader = csv.reader(file_in)

            for row in csvreader:
                unescaped = [unescape(item) for item in row]
                data = dict(zip(CSVStorage.COLUMNS,unescaped))
                self.registers.append(data)

    def show(self, number=ALL):

        registers = self.registers
        if number != ALL:
            registers = self.registers[:number]
        for register in registers:
            
            for key in CSVStorage.COLUMNS:
                try:
                    print(f"{key}:", register[key])
                except KeyError as e:
                    print("Could not resolve key:", str(e))
            print()

    def _get_register(self, key):
        for register in self.registers:
            if register["key"] == key:
                return register
        return None

    def get(self, key, default = None):
        register = self._get_register(key)
        if register is None:
            return default
        return register["value"]


