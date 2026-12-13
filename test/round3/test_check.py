

import json
import os
import unittest


import bs4

from dataproc.round3.check import extract_table_indices, get_row_indices_from_htmls, read_row_users, reshape_indices
from dataproc.round3.utils import load_diff_fields
from dataproc.utils import load_list

table_html = """
<html>
<table>
<tbody><tr><th>Users</th><th>user6</th><th>user1</th><th>result</th><th>Reason</th></tr>
<tr class="normal"><td>¿Proporciona la pregunta suficiente información para llegar a una respuesta?</td><td>0:Sí, proporciona suficiente información.</td><td>0:Sí, proporciona suficiente información.</td><td>-</td><td>-</td></tr>
<tr class="normal"><td>¿Hay una respuesta correcta entre las opciones?¿Es la respuesta marcada como 'correcta' realmente correcta?</td><td>0:Existe una respuesta correcta y está marcada como correcta.</td><td>0:Existe una respuesta correcta y está marcada como correcta.</td><td>-</td><td>-</td></tr>
<tr class="normal"><td>¿Son las opciones distintas unas de otras, asegurando que son elecciones únicas?</td><td>0:Sí, son completamente únicas entre sí.</td><td>0:Sí, son completamente únicas entre sí.</td><td>-</td><td>-</td></tr>
<tr class="normal"><td>¿Está libre la pregunta de opciones obviamente erróneas?</td><td>0:No hay opciones obviamente incorrectas que revelen fácilmente la respuesta.</td><td>0:No hay opciones obviamente incorrectas que revelen fácilmente la respuesta.</td><td>-</td><td>-</td></tr>
<tr class="normal"><td>Si hay código presente en la pregunta o en la respuesta correcta, ¿es correcto sintáctica y lógicamente?</td><td>0:El código es sintáctica y lógicamente correcto.</td><td>0:El código es sintáctica y lógicamente correcto.</td><td>-</td><td>-</td></tr>
<tr class="different"><td>¿Es esta pregunta apropiada para la asignatura de 'Programación I'?</td><td>0:Sí, es apropiada.</td><td>1:Hay algunos elementos que quedan fuera del nivel o del temario.</td><td>1</td><td>El ejercicio se refiere al tema de ámbitos, pero dado que da suficiente contexto para entender que es una situación excepcional, resulta extraño y puede confundir.</td></tr>
<tr class="normal"><td>¿Se entiende claramente la pregunta?</td><td>0:Sí, es clara y se entiende sin ambigüedades.</td><td>0:Sí, es clara y se entiende sin ambigüedades.</td><td>-</td><td>-</td></tr>
<tr class="neutral"><td>¿Cuál es la dificultad de este ejercicio?</td><td>3:Difícil.</td><td>1:Fácil.</td><td></td><td></td></tr>
<tr class="neutral"><td>¿Cómo calificarías la calidad de esta pregunta?</td><td>1:Baja.</td><td>3:Alta.</td><td></td><td></td></tr>
<tr class="neutral"><td>Otros comentarios</td><td>Poco pythonico (funcion modifica variable fuera del scope)</td><td>Evitamos utilizar variables globales en esta fase</td><td>-</td><td>-</td></tr>
</tbody></table>
</html>
"""


class TestCheck(unittest.TestCase):

    

    def test_extract_table(self):

        soup = bs4.BeautifulSoup(table_html)
        table = soup.find("table")
        
        indices = extract_table_indices(table,"user6")
        self.assertEqual([6], indices["different"], "Wrong detection of different indices.")
        pass


    
    
    def test_read_row_users(self):
        TEST_1 = "<tr><th>Users</th><th>name1</th><th>user5</th><th>result</th><th>Reason</th></tr>"
        TEST_2 = "<tr><th>Users</th><th>user1</th><th>name2</th><th>result</th><th>Reason</th></tr>"

        soup = bs4.BeautifulSoup(TEST_1)
        tr = soup.find("tr")
        users = read_row_users(tr)
        self.assertEqual(["name1", "user5"], users, "Users not detected properly for test 1")

        soup = bs4.BeautifulSoup(TEST_2)
        tr = soup.find("tr")
        users = read_row_users(tr)
        self.assertEqual(["user1", "name2"], users, "Users not detected properly for test 2")

        pass

    def test_extract_table_indices(self):

        TEST_PATH = "res/test/"
        with open(os.path.join(TEST_PATH,"check.json"), "rt") as file_in:
            data = json.load(file_in)
        
        for key in data:
            filename = key + ".html"
            username = data[key]["username"]
            path = os.path.join(TEST_PATH, filename)
            with open(path, "rt") as file_in:
                content = file_in.read()
            soup = bs4.BeautifulSoup(content)
            table = soup.find("table")
            indices = extract_table_indices(table,username)
            test_indices = data[key]["indices"]
            self.assertEqual(test_indices, indices, "Indices were not read correctly.")

            
