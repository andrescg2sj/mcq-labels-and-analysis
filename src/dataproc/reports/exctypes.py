"""Analyze special cases.
e.g. Exercises where the objective is to find the error.

"""


import os

import sys
from dataproc.round3.config import EXC_PREFIX
from mcqfactory.pipeline.storageutils import CSVStorageReader
import xml.etree.ElementTree as ET

PREFIX = "execreg-chain03-"
SUFFIX = ".csv"

EXERCISE_TYPES_XML = """
<values>
        <value key="1" name="indentify-true">La pregunta se referirá a cuál de las opciones propuestas es verdadera.</value>
            <value key="2" name="indentify-false">La pregunta se referirá a cuál de las opciones propuestas es falsa.</value>
            <value key="3" name="finish-statement">La pregunta se referirá a seleccionar la opción que completa correctamente la frase comenzada en el enunciado.</value>
            <value key="4" name="correct-completion">La pregunta pedirá al estudiante que seleccione de entre las opciones el código que hace que el bloque de código sea correcto. Debe haber una indicación clara del lugar del código en que se insertarían las posibles opciones.</value>
            <value key="5" name="select-output">La pregunta se referirá al resultado de un bloque de código de ejemplo, que debes generar junto con la pregunta.</value>
            <value key="6" name="is-code-correct">La pregunta ofrecerá un código erróneo y solicitará identificar algún aspecto de este error: dónde se encuentra el error en el código, qué tipo de error se produce, indicar en qué consiste el error o por qué se produce.</value>
            <value key="7" name="select-input">La pregunta se referirá a la entrada que el usuario debería introducir para obtener un resultado concreto del código indicado en el enunciado. Debes generar dicho código junto con la pregunta.</value>
            <value key="8" name="select-value">La pregunta se referirá al valor de una variable en un punto concreto del código, en un momento específico de la ejecución.</value>
            <value key="9" name="open-type">Elige aleatoriamente el tipo de pregunta.</value>
</values>
"""

CODE_CORRECT = "La pregunta ofrecerá un código erróneo y solicitará identificar algún aspecto de este error: dónde se encuentra el error en el código, qué tipo de error se produce, indicar en qué consiste el error o por qué se produce."
CORRECT_COMPL = "La pregunta pedirá al estudiante que seleccione de entre las opciones el código que hace que el bloque de código sea correcto. Debe haber una indicación clara del lugar del código en que se insertarían las posibles opciones."

def xml_to_dict(xml_string):
    """
    Parsea el XML y devuelve un diccionario {key: contenido_texto}.
    """
    # Parsear la cadena de texto XML
    root = ET.fromstring(xml_string)
    
    # Crear el diccionario mediante una comprensión
    # child.get('key') obtiene el atributo 'key'
    # child.text.strip() obtiene el texto dentro de la etiqueta sin espacios extra
    return {child.get('name'): child.text.strip() for child in root.findall('value')}


def get_type(types_dict, text):
    for key, value in types_dict.items():
        if text == value:
            return key
    return ""




REL_PATH_PATTERN = os.path.join(EXC_PREFIX, "result-{code}-{num}.json")


CHAIN03_FOLDER = "20251210-173817"
EXAMPLEF20_FOLDER = "20251210-205043"

EXERCISE_BASE_DIR="data/mcqs"

class ExTypeExtractor:

    def __init__(self, folder, code):
        self.code = code
        self.csv_prefix = f"execreg-{code}-"
        self.csv_suffix = ".csv"
        self.src_path =os.path.join(EXERCISE_BASE_DIR, folder)
        self.dst_path = f"out/round3/r3-{code}-ex-types.csv"
        self.csv_files = self.find_exec_regs(self.src_path)
        
        self.codes = self.extract()
        

    def get_csv_number(self, filename):
        return filename[len(self.csv_prefix):-len(self.csv_suffix)]
    
    def get_filename_by_num(self, num):
        for filename in self.csv_files:
            if self.get_csv_number(filename) == num:
                return filename



    def find_exec_regs(self, path):
        return [filename for filename in os.listdir(path) if filename.startswith(self.csv_prefix) and filename.endswith(self.csv_suffix)]

    def extract(self):
        registers = []
        etypes_dict = xml_to_dict(EXERCISE_TYPES_XML)
        

        for filename in self.csv_files:
            #filename = csv_files[0]
            sr = CSVStorageReader(os.path.join(self.src_path, filename))
        #print("filename:", filename)
            
            #sr.show()
            qtype_text = sr.get("question_type")
            qtype = get_type(etypes_dict, qtype_text)
            if qtype == "":
                print(f"Warning file: {filename} has type '{qtype_text}")
                print("gen-ex/request:")
                print(sr.get("gen-ex/request"))

            snum=  self.get_csv_number(filename)
            exc_filename = REL_PATH_PATTERN.format(code = self.code, num=snum)
            registers.append((int(snum), exc_filename, qtype))
        registers.sort(key=lambda x:x[0])
        
        return [(reg[1],reg[2]) for reg in registers]

    def run_and_write(self):



        #write
        with open(self.dst_path, "wt") as file_out:
            self.show(file_out=file_out)
        pass

    def show(self, file_out = sys.stdout):
        print("exercise,type", file=file_out)
        for exc_filename,etype in self.codes:
            print(f"{exc_filename},{etype}", file=file_out)


def sreg_example():
    ete = ExTypeExtractor(EXAMPLEF20_FOLDER, "from-examples02-f20")
    sr = CSVStorageReader(os.path.join(ete.src_path, "execreg-from-examples02-f20-0.csv"))
    sr.get("gen-ex/request")
    for reg in sr.registers:
        print(reg["key"])
    pass


def create_exercise_type_dfs():
    #count = 0
    #DST_FILENAME = "out/round3/r3-ch03-exercise-types.csv"
    #print("Found:", count)

    #sreg_example()
    
    #chain03 = ExTypeExtractor(CHAIN03_FOLDER, "chain03")
    exf20 = ExTypeExtractor(EXAMPLEF20_FOLDER, "from-examples02-f20")
    exf20.run_and_write()
    chain03 = ExTypeExtractor(CHAIN03_FOLDER, "chain03")
    chain03.run_and_write()




if __name__ == "__main__":

    create_exercise_type_dfs()

    pass
