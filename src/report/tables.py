
#from report.html import tag

def tag(tagname, content):
    return f"<{tagname}>{content}</{tagname}>"


def html_rows(data_rows : list, row_formats : list = None):
    if row_formats is None:
        html = ""
        for row in data_rows:
            html += tag("tr", "".join([tag("td", value) for value in row])) +"\n"
        return html
    html = ""
    for row, format in zip(data_rows, row_formats):
        html += f'<tr class="{format}">'
        html += "".join([tag("td", value) for value in row])
        html += '</tr>\n'
    return html

def html_table(data_rows : list,headers: list = None, row_formats :list = None):

    html = "<table>\n"
    if headers:
        html += tag("tr", "".join([tag("th", value) for value in headers]))+"\n"

    html += html_rows(data_rows,row_formats=row_formats)
    return html + "</table>"

class DataMatrix:

    def __init__(self, rows):
        self.rows = rows

    def column_as_row(self, col):
        return [row[col] for row in self.rows]


    def transpose(self):
        new_rows = []
        for col in range(len(self.rows[0])):
            new_rows.append(self.column_as_row(col))
        return DataMatrix(new_rows)
    
    def add_column(self, column : list, index=-1):
        if index < 0:
            for elem, row in zip(column, self.rows):
                row.append(elem)
        else:
            for elem, row in zip(column, self.rows):
                row.insert(index,elem)
    

        




    def to_html(self):
        return html_table(self.rows)

class Column:

    def __init__(self, field=None,name= None):
        if name is None:
            self.field = field
        else: 
            self.field = {"field-id": name, "label": name}
        self.data = []

    def append(self, value):
        self.data.append(value)

    def add_all(self, values: list):
        self.data += values

    def get(self, i):
        return self.data[i]
    
    def as_list(self,header=True):
        if header:
            return [self.field["label"]]+ self.data.copy()
        return self.data.copy()





class Table:

    def __init__(self, names=None,fields=None, columns=None):
        if columns:
            self.columns = columns
        else:
            self.columns = []
            if fields:
                for field in fields:
                    col = Column(field=field)
                    self.columns.append(col)
            elif names:
                for name in names:
                    col = Column(name=name)
                    self.columns.append(col)


    def headers(self):
        return [column.field["label"] for column in self.columns]
    

    def get_data_matrix(self):
        rows = list(self.rows())
        return DataMatrix(rows)
    
    def select_column(self, column_name):
        for column in self.columns:
            if column.field["field-id"] == column_name or column.field["label"] == column_name:
                return column
        return None
    
    def get_column_data(self, column_name):
        col = self.select_column(column_name)
        if col is None:
            return None
        return col.as_list(header=False)
    
    def num_columns(self):
        return len(self.columns)
    
    def sub_table(self, column_names: list = None, indices : list = []):
        if column_names is not None:
            columns = [self.select_column(name) for name in column_names]
            return Table(columns=columns)
        if len(indices) > 0:
            columns = [self.columns[i] for i in indices]
            return Table(columns=columns)
        return None
        
         

    def get(self, col: int, row: int):
        return self.columns[col].get(row)
    
    def add_row(self, row):
        for col, value in zip(self.columns, row):
            col.append(value)

    def count_rows(self):
        return min([len(col.data) for col in self.columns])

    def rows(self):
        for i in range(self.count_rows()):
            row = [col.get(i) for col in self.columns]
            yield row


    def add_rows(self, rows: list):
        for row in rows:
            self.add_row(row)

    def add_column(self, column : Column, index=-1):
        if index < 0:
            self.columns.append(column)
        else:
            self.columns.insert(index, column)

    def html_rows(self):
        return html_rows(self.rows())

    def to_html(self):
        return html_table(self.rows(),self.headers())

    def columns_as_rows(self, headers = True) -> list[list]:
        return [col.as_list(headers) for col in self.columns] 
    
    def join(self, new_table):
        for column in new_table.columns:
            self.add_column(column)
    
    @staticmethod
    def from_csv(filename):
        import csv
        with open(filename) as csvfile:
            reader = csv.DictReader(csvfile)
            table = Table(names=reader.fieldnames)
            for row in reader:
                table.add_row([row[field] for field in reader.fieldnames])
        return table
    
    def transpose(self):
        column_names = self.columns[0].as_list(header=True)
        new_columns = []
        first_col_values = [col.field["label"] for col in self.columns[1:]]
        col = Column(name=self.columns[0].field["label"])
        col.add_all(first_col_values)
        new_columns.append(col)

        for row in self.rows():
            label = row[0]
            data = row[1:]
            col = Column(name=label)
            col.add_all(data)
            new_columns.append(col)
        return Table(columns=new_columns)

    def filter(self, filters: dict):
        """
        Filter the table based on column values.
        
        Args:
            filters: Dictionary with column names as keys and values to match
            
        Returns:
            A new Table with rows that match all filter conditions
        """
        filtered_table = Table(columns=[Column(field=col.field) for col in self.columns])
        
        for row in self.rows():
            match = True
            for col_name, filter_value in filters.items():
                col = self.select_column(col_name)
                if col is None:
                    match = False
                    break
                col_index = self.columns.index(col)
                if row[col_index] != filter_value:
                    match = False
                    break
            
            if match:
                filtered_table.add_row(row)
        
        return filtered_table
        

def as_row(fields, data):
    row = []
    for field in fields:
        name = field["field_id"]
        if not name in data:
            return None
        row.append(data[name])
    return row


#TODO: Should this be a method of Table?
def table_as_rows(files: list, data_table: Table):

    files_field = {} # TODO
    files_col = Column(files_field)


