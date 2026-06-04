from flask import Flask, render_template, request, jsonify
import re

app = Flask(__name__)

schema = {
    "students": ["id", "name", "age", "grade", "city", "marks"],
    "employees": ["id", "name", "salary", "department", "city", "age"],
    "products": ["id", "name", "price", "category", "stock"],
    "orders": ["id", "customer", "product", "quantity", "date", "amount"],
    "customers": ["id", "name", "email", "city", "phone"]
}

def get_table(query):
    query = query.lower()
    for table in schema:
        if table in query or table[:-1] in query:
            return table
    return "students"

def get_columns(query):
    query = query.lower()
    found = []
    common_cols = ["id", "name", "age", "salary", "grade",
                   "city", "department", "price", "category",
                   "stock", "email", "phone", "marks", "quantity"]
    for col in common_cols:
        if col in query:
            found.append(col)
    if not found or "all" in query or "everything" in query:
        return "*"
    return ", ".join(found)

def get_condition(query):
    query = query.lower()
    patterns = [
        (r'where (\w+) is ["\']?(\w+)["\']?', 'WHERE {0} = "{1}"'),
        (r'whose (\w+) is ["\']?(\w+)["\']?', 'WHERE {0} = "{1}"'),
        (r'with (\w+) ["\']?(\w+)["\']?', 'WHERE {0} = "{1}"'),
        (r'from ["\']?(\w+)["\']? city', 'WHERE city = "{0}"'),
        (r'in ["\']?(\w+)["\']? department', 'WHERE department = "{0}"'),
        (r'(\w+) greater than (\d+)', 'WHERE {0} > {1}'),
        (r'(\w+) less than (\d+)', 'WHERE {0} < {1}'),
        (r'older than (\d+)', 'WHERE age > {0}'),
        (r'younger than (\d+)', 'WHERE age < {0}'),
        (r'above (\d+)', 'WHERE salary > {0}'),
        (r'below (\d+)', 'WHERE salary < {0}'),
        (r'between (\d+) and (\d+)', 'WHERE salary BETWEEN {0} AND {1}'),
        (r'named ["\']?(\w+)["\']?', 'WHERE name = "{0}"'),
    ]
    for pattern, template in patterns:
        match = re.search(pattern, query)
        if match:
            return template.format(*match.groups())
    return ""

def natural_to_sql(query):
    query_lower = query.lower()
    table = get_table(query_lower)
    columns = get_columns(query_lower)
    condition = get_condition(query_lower)

    if "insert" in query_lower or "add" in query_lower:
        return f"INSERT INTO {table} VALUES (...);"
    if "delete" in query_lower or "remove" in query_lower:
        sql = f"DELETE FROM {table}"
        if condition:
            sql += f" {condition}"
        return sql + ";"
    if "update" in query_lower or "change" in query_lower:
        sql = f"UPDATE {table} SET column = value"
        if condition:
            sql += f" {condition}"
        return sql + ";"
    if "count" in query_lower or "how many" in query_lower:
        sql = f"SELECT COUNT(*) FROM {table}"
        if condition:
            sql += f" {condition}"
        return sql + ";"
    if "highest" in query_lower or "maximum" in query_lower:
        return f"SELECT MAX(salary) FROM {table};"
    if "lowest" in query_lower or "minimum" in query_lower:
        return f"SELECT MIN(salary) FROM {table};"
    if "average" in query_lower or "avg" in query_lower:
        return f"SELECT AVG(salary) FROM {table};"
    if "sum" in query_lower or "total" in query_lower:
        return f"SELECT SUM(salary) FROM {table};"
    if "distinct" in query_lower or "unique" in query_lower:
        return f"SELECT DISTINCT city FROM {table};"
    if "group by" in query_lower or "grouped by" in query_lower:
        return f"SELECT department, COUNT(*) FROM {table} GROUP BY department;"

    sql = f"SELECT {columns} FROM {table}"
    if condition:
        sql += f" {condition}"
    return sql + ";"

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate():
    data = request.get_json()
    query = data.get('query', '')
    if not query:
        return jsonify({'sql': 'Please enter a query!'})
    sql = natural_to_sql(query)
    return jsonify({'sql': sql})

if __name__ == '__main__':
    app.run(debug=True)