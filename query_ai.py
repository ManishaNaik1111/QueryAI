import re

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
    all_cols = ["id", "name", "age", "salary", "grade",
                "city", "department", "price", "category",
                "stock", "email", "phone", "marks",
                "quantity", "date", "amount", "customer",
                "product"]
    for col in all_cols:
        if col in query:
            found.append(col)
    if not found or "all" in query or "everything" in query or "show" in query:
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
        (r'(\w+) equal to (\d+)', 'WHERE {0} = {1}'),
        (r'older than (\d+)', 'WHERE age > {0}'),
        (r'younger than (\d+)', 'WHERE age < {0}'),
        (r'above (\d+)', 'WHERE salary > {0}'),
        (r'below (\d+)', 'WHERE salary < {0}'),
        (r'between (\d+) and (\d+)', 'WHERE salary BETWEEN {0} AND {1}'),
        (r'named ["\']?(\w+)["\']?', 'WHERE name = "{0}"'),
        (r'called ["\']?(\w+)["\']?', 'WHERE name = "{0}"'),
        (r'from ["\']?(\w+)["\']?', 'WHERE city = "{0}"'),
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

    if "insert" in query_lower or "add new" in query_lower:
        return f"INSERT INTO {table} VALUES (...);"

    if "delete" in query_lower or "remove" in query_lower:
        sql = f"DELETE FROM {table}"
        if condition:
            sql += f" {condition}"
        return sql + ";"

    if "update" in query_lower or "change" in query_lower or "modify" in query_lower:
        sql = f"UPDATE {table} SET column_name = value"
        if condition:
            sql += f" {condition}"
        return sql + ";"

    if "how many" in query_lower or "count" in query_lower:
        sql = f"SELECT COUNT(*) FROM {table}"
        if condition:
            sql += f" {condition}"
        return sql + ";"

    if "highest" in query_lower or "maximum" in query_lower or "max" in query_lower:
        col = "salary"
        for c in ["price", "marks", "age", "amount", "quantity"]:
            if c in query_lower:
                col = c
        sql = f"SELECT MAX({col}) FROM {table}"
        if condition:
            sql += f" {condition}"
        return sql + ";"

    if "lowest" in query_lower or "minimum" in query_lower or "min" in query_lower:
        col = "salary"
        for c in ["price", "marks", "age", "amount", "quantity"]:
            if c in query_lower:
                col = c
        sql = f"SELECT MIN({col}) FROM {table}"
        if condition:
            sql += f" {condition}"
        return sql + ";"

    if "average" in query_lower or "avg" in query_lower or "mean" in query_lower:
        col = "salary"
        for c in ["price", "marks", "age", "amount"]:
            if c in query_lower:
                col = c
        sql = f"SELECT AVG({col}) FROM {table}"
        if condition:
            sql += f" {condition}"
        return sql + ";"

    if "total" in query_lower or "sum" in query_lower:
        col = "salary"
        for c in ["price", "marks", "amount", "quantity", "stock"]:
            if c in query_lower:
                col = c
        sql = f"SELECT SUM({col}) FROM {table}"
        if condition:
            sql += f" {condition}"
        return sql + ";"

    if "distinct" in query_lower or "unique" in query_lower:
        col = "city"
        for c in ["department", "category", "grade", "name"]:
            if c in query_lower:
                col = c
        return f"SELECT DISTINCT {col} FROM {table};"

    if "group by" in query_lower or "grouped by" in query_lower:
        col = "department"
        for c in ["city", "category", "grade"]:
            if c in query_lower:
                col = c
        return f"SELECT {col}, COUNT(*) FROM {table} GROUP BY {col};"

    if "order by" in query_lower or "sort by" in query_lower or "descending" in query_lower or "ascending" in query_lower:
        col = "name"
        for c in ["salary", "age", "price", "marks", "amount"]:
            if c in query_lower:
                col = c
        order = "DESC" if "descending" in query_lower or "highest" in query_lower else "ASC"
        sql = f"SELECT * FROM {table} ORDER BY {col} {order}"
        if condition:
            sql += f" {condition}"
        return sql + ";"

    match = re.search(r'top (\d+)', query_lower)
    if match:
        sql = f"SELECT * FROM {table} LIMIT {match.group(1)}"
        if condition:
            sql += f" {condition}"
        return sql + ";"

    sql = f"SELECT {columns} FROM {table}"
    if condition:
        sql += f" {condition}"
    return sql + ";"

def show_schema():
    print("\n" + "="*50)
    print("📊 AVAILABLE TABLES:")
    print("="*50)
    for table, cols in schema.items():
        print(f"\n📁 {table.upper()}")
        print(f"   Columns: {', '.join(cols)}")
    print("="*50)

def show_examples():
    print("\n💡 EXAMPLE QUERIES:")
    print("-"*50)
    examples = [
        "Show all students",
        "Get name and age from students",
        "How many employees are there",
        "Show employees from Mumbai city",
        "Get employees with salary greater than 50000",
        "Show highest salary from employees",
        "Get average salary from employees",
        "Show total salary from employees",
        "Get distinct cities from employees",
        "Show employees grouped by department",
        "Show employees order by salary descending",
        "Get top 5 students",
        "Delete student named John",
        "Show students between 18 and 25",
        "Get name and price from products",
        "Show products with price less than 1000",
        "How many customers are there",
        "Show all orders",
    ]
    for i, ex in enumerate(examples, 1):
        print(f"  {i}. {ex}")
    print("-"*50)

def main():
    print("="*55)
    print("  QueryAI - Natural Language to SQL Generator 🤖")
    print("="*55)
    print("Commands:")
    print("  'schema'   - Show all available tables")
    print("  'examples' - Show example queries")
    print("  'help'     - Show commands")
    print("  'exit'     - Quit")
    print("="*55)

    show_examples()

    while True:
        user_input = input("\n🔍 Enter your query: ").strip()

        if not user_input:
            print("Please enter a query!")
            continue

        if user_input.lower() == 'exit':
            print("\nThank you for using QueryAI! 👋")
            break

        if user_input.lower() == 'schema':
            show_schema()
            continue

        if user_input.lower() == 'examples':
            show_examples()
            continue

        if user_input.lower() == 'help':
            print("\nCommands: schema, examples, exit")
            continue

        sql = natural_to_sql(user_input)
        print(f"\n✅ Generated SQL:")
        print(f"   {sql}")
        print("-"*55)

if __name__ == "__main__":
    main()