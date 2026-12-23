from config import DB_USER, DB_HOST, DB_PASSWORD
import mysql.connector as mysql

def create_database():
    mydb = None
    sqlcommand = None
    try:
        mydb = mysql.connect(host = DB_HOST, user = DB_USER, password =  DB_PASSWORD)
        sqlcommand = mydb.cursor()
        sqlcommand.execute("CREATE DATABASE IF NOT EXISTS library;")
        mydb.commit()
    except mysql.Error as err:
        print(f"Error: {err}")
    finally:
        if mydb is not None and sqlcommand is not None:
            close_db_connection(mydb, sqlcommand)
        elif mydb is not None:
            mydb.close()

def get_db_connection():
    mydb = mysql.connect(host = DB_HOST, user = DB_USER, password = DB_PASSWORD, database = "library")
    try:
        sqlcommand = mydb.cursor()
    except Exception as e:
        print(f"Error: {e}")
        mydb.close()
        raise
    return mydb, sqlcommand

def close_db_connection(mydb, sqlcommand):
    if sqlcommand is not None:
        try:
            sqlcommand.close()
        except mysql.Error as err:
            print(f"Error: Failed to close cursor.\n{err}")
    if mydb is not None:
        try:
            mydb.close()
        except mysql.Error as err:
            print(f"Error: Failed to close database.\n{err}")

def create_tables():
    mydb = None
    sqlcommand = None
    try:
        mydb, sqlcommand = get_db_connection()
        try:
            sqlcommand.execute("CREATE TABLE IF NOT EXISTS books(id INT AUTO_INCREMENT PRIMARY KEY, title VARCHAR(80) NOT NULL, author VARCHAR(50), genre VARCHAR(40), price INT DEFAULT 100, publication_year DATE, copies INT);")
            sqlcommand.execute("CREATE TABLE IF NOT EXISTS transactions(id INT AUTO_INCREMENT PRIMARY KEY, member_id INT, book_id INT, issue_date DATE, due_date DATE, return_date DATE, fine INT, FOREIGN KEY(book_id) REFERENCES books(id));")
            mydb.commit()
        except mysql.Error as err:
            print(f"Error: {err}")
            mydb.rollback()
    finally:
        if mydb is not None and sqlcommand is not None:
            close_db_connection(mydb, sqlcommand)
        elif mydb is not None:
            mydb.close()

def print_table(table_name):
    """Fetches and prints query results in a clean, SQL-like bordered table format."""
    mydb, sqlcommand = get_db_connection()
    try:
        sqlcommand.execute(f"SELECT * FROM {table_name};")
        rows = sqlcommand.fetchall()
        if not rows:
            print(f"\nNo records found in {table_name}.")
            return
        # Extract column names from the cursor description
        headers = [desc[0] for desc in sqlcommand.description]
        # Determine the maximum width needed for each column based on headers and data
        col_widths = [
            max(len(str(val)) for val in [h] + [str(row[i]) for row in rows])
            for i, h in enumerate(headers)
        ]
        # Build the header and separator rows
        header_row = " | ".join(
            str(h).ljust(col_widths[i]) for i, h in enumerate(headers)
        )
        separator = "-+-".join("-" * w for w in col_widths)
        # Print the table to the console
        print("\n" + separator)
        print(header_row)
        print(separator)
        for row in rows:
            print(
                " | ".join(
                    str(val if val is not None else "").ljust(col_widths[i])
                    for i, val in enumerate(row)
                )
            )
        print(separator + "\n")
    except Exception as e:
        print(f"Error retrieving table data: {e}")
    finally:
        close_db_connection(mydb, sqlcommand)

def print_record(sqlcommand, row):
    """Prints one or more database records in a bordered table format."""
    if not row:
        print("No record to display.")
        return

    # Normalize input so `rows` is always a list of row tuples/lists
    if isinstance(row, list):
        rows = row
    elif isinstance(row, (tuple, dict)):
        rows = [row]
    else:
        rows = list(row)

    if not rows:
        print("No record to display.")
        return

    # Extract column names from the cursor description
    headers = [desc[0] for desc in sqlcommand.description]

    # Determine the maximum width needed for each column based on headers and data
    col_widths = [
        max(len(str(val)) for val in [h] + [str(r[i]) for r in rows])
        for i, h in enumerate(headers)
    ]

    # Build the header and separator rows
    header_row = " | ".join(
        str(h).ljust(col_widths[i]) for i, h in enumerate(headers)
    )
    separator = "-+-".join("-" * w for w in col_widths)

    # Print the bordered table to the console
    print("\n" + separator)
    print(header_row)
    print(separator)

    for r in rows:
        print(
            " | ".join(
                str(val if val is not None else "").ljust(col_widths[i])
                for i, val in enumerate(r)
            )
        )
    print(separator + "\n")

def add_data(table_name):
    mydb = None
    sqlcommand = None
    print("\n*** RECORD ADDITION MENU ***")
    try:
        mydb, sqlcommand = get_db_connection()
        while True:
            match table_name:
                case "books":
                    try:
                        id = int(input("Enter the book id: "))
                        price = int(input("Enter the book price: "))
                        copies = int(input("Enter the number of copies: "))
                    except ValueError:
                        print("Error: Please enter a valid value")
                        continue
                    name = input("Enter the name of the book: ")
                    author = input("Enter the author name: ")
                    genre = input("Enter the genre(scientific/mathematical/theological/novel/fictional/autobiography/biography, etc.): ")
                    year = input("Enter the year of publication(yyyy-mm-dd): ")
                    try:
                        query = "INSERT INTO books(id, title, author, genre, price, publication_year, copies) VALUES(%s, %s, %s, %s, %s, %s, %s);"
                        values = (id, name, author, genre, price, year, copies)
                        sqlcommand.execute(query, values)
                    except mysql.Error as err:
                        mydb.rollback()
                        print(f"Database Error: {err}")
                        continue
                case "transactions":
                    try:
                        id = int(input("Enter the transaction id: "))
                        mem_id = int(input("Enter the member id: "))
                        book_id = int(input("Enter the book id: "))
                        fine = int(input("Enter the fine(if any): "))
                    except ValueError:
                        print("Error: Please enter a valid value")
                        continue
                    issue_date = input("Enter the issue date(yyyy-mm-dd): ")
                    due_date = input("Enter the due date(yyyy-mm-dd): ")
                    return_date = input("Enter the return date(yyyy-mm-dd, leave blank if not returned): ").strip() or None
                    try:
                        query = "INSERT INTO transactions(id, member_id, book_id, issue_date, due_date, return_date, fine) VALUES(%s, %s, %s, %s, %s, %s, %s);"
                        values = (id, mem_id, book_id, issue_date, due_date, return_date, fine)
                        sqlcommand.execute(query, values)
                    except mysql.Error as err:
                        mydb.rollback()
                        print(f"Database Error: {err}")
                        continue
                case _:
                    print("Error: Invalid table name")
                    break
            mydb.commit()
            sqlcommand.execute(f"SELECT * FROM {table_name} WHERE id = %s", (id, ))
            result = sqlcommand.fetchall()
            print_record(sqlcommand, result)
            print("System: Record added")
            ch = input("Do you want to add more entries(y/n)?: ").strip().lower()
            if(ch != 'y'):
                break
    finally:
        if mydb is not None and sqlcommand is not None:
            close_db_connection(mydb, sqlcommand)
        elif mydb is not None:
            mydb.close()

def update_data(table_name):
    mydb = None
    sqlcommand = None
    try:
        mydb, sqlcommand = get_db_connection()
        while True:
            match table_name:
                case "books":
                    try:
                        record_id = int(input("Enter the book id to update: "))
                    except ValueError:
                        print("Error: Please enter a valid book id")
                        continue

                    try:
                        sqlcommand.execute("SELECT * FROM books WHERE id = %s;", (record_id,))
                        result = sqlcommand.fetchall()
                    except mysql.Error as err:
                        mydb.rollback()
                        print(f"Database Error: {err}")
                        continue

                    if not result:
                        print("Error: No book found with that id")
                    else:
                        print_record(sqlcommand, result)
                        print("\nChoose a field to update")
                        print("1. Title")
                        print("2. Author")
                        print("3. Genre")
                        print("4. Price")
                        print("5. Publication Year (yyyy-mm-dd)")
                        print("6. Copies")

                        try:
                            field_choice = int(input("Choose field (1-6): "))
                        except ValueError:
                            print("Error: Please enter a valid option")
                            continue

                        if field_choice == 1:
                            new_val = input("Enter new title: ")
                            query = "UPDATE books SET title = %s WHERE id = %s;"
                        elif field_choice == 2:
                            new_val = input("Enter new author: ")
                            query = "UPDATE books SET author = %s WHERE id = %s;"
                        elif field_choice == 3:
                            new_val = input("Enter new genre: ")
                            query = "UPDATE books SET genre = %s WHERE id = %s;"
                        elif field_choice == 4:
                            try:
                                new_val = int(input("Enter new price: "))
                            except ValueError:
                                print("Error: Price must be an integer")
                                continue
                            query = "UPDATE books SET price = %s WHERE id = %s;"
                        elif field_choice == 5:
                            new_val = input("Enter new publication date (yyyy-mm-dd): ")
                            query = "UPDATE books SET publication_year = %s WHERE id = %s;"
                        elif field_choice == 6:
                            try:
                                new_val = int(input("Enter new number of copies: "))
                            except ValueError:
                                print("Error: Copies must be an integer")
                                continue
                            query = "UPDATE books SET copies = %s WHERE id = %s;"
                        else:
                            print("Error: Choose a valid field (1-6)")
                            continue

                        try:
                            sqlcommand.execute(query, (new_val, record_id))
                            mydb.commit()
                            print("System: Book record updated")
                            sqlcommand.execute("SELECT * FROM books WHERE id = %s;", (record_id,))
                            updated_row = sqlcommand.fetchall()
                            print_record(sqlcommand, updated_row)
                        except mysql.Error as err:
                            mydb.rollback()
                            print(f"Database Error: {err}")

                case "transactions":
                    try:
                        record_id = int(input("Enter the transaction id to update: "))
                    except ValueError:
                        print("Error: Please enter a valid transaction id")
                        continue

                    try:
                        sqlcommand.execute("SELECT * FROM transactions WHERE id = %s;", (record_id,))
                        result = sqlcommand.fetchall()
                    except mysql.Error as err:
                        mydb.rollback()
                        print(f"Database Error: {err}")
                        continue

                    if not result:
                        print("Error: No transaction found with that id")
                    else:
                        print_record(sqlcommand, result)
                        print("\nChoose a field to update")
                        print("1. Member ID")
                        print("2. Book ID")
                        print("3. Issue Date (yyyy-mm-dd)")
                        print("4. Due Date (yyyy-mm-dd)")
                        print("5. Return Date (yyyy-mm-dd)")
                        print("6. Fine")

                        try:
                            field_choice = int(input("Choose field (1-6): "))
                        except ValueError:
                            print("Error: Please enter a valid option")
                            continue

                        if field_choice == 1:
                            try:
                                new_val = int(input("Enter new member id: "))
                            except ValueError:
                                print("Error: Member id must be an integer")
                                continue
                            query = "UPDATE transactions SET member_id = %s WHERE id = %s;"
                        elif field_choice == 2:
                            try:
                                new_val = int(input("Enter new book id: "))
                            except ValueError:
                                print("Error: Book id must be an integer")
                                continue
                            query = "UPDATE transactions SET book_id = %s WHERE id = %s;"
                        elif field_choice == 3:
                            new_val = input("Enter new issue date (yyyy-mm-dd): ")
                            query = "UPDATE transactions SET issue_date = %s WHERE id = %s;"
                        elif field_choice == 4:
                            new_val = input("Enter new due date (yyyy-mm-dd): ")
                            query = "UPDATE transactions SET due_date = %s WHERE id = %s;"
                        elif field_choice == 5:
                            new_val = input("Enter new return date (yyyy-mm-dd, leave blank if not returned): ").strip() or None
                            query = "UPDATE transactions SET return_date = %s WHERE id = %s;"
                        elif field_choice == 6:
                            try:
                                new_val = int(input("Enter new fine: "))
                            except ValueError:
                                print("Error: Fine must be an integer")
                                continue
                            query = "UPDATE transactions SET fine = %s WHERE id = %s;"
                        else:
                            print("Error: Choose a valid field (1-6)")
                            continue

                        try:
                            sqlcommand.execute(query, (new_val, record_id))
                            mydb.commit()
                            print("System: Transaction record updated")
                            sqlcommand.execute("SELECT * FROM transactions WHERE id = %s;", (record_id,))
                            updated_row = sqlcommand.fetchall()
                            print_record(sqlcommand, updated_row)
                        except mysql.Error as err:
                            mydb.rollback()
                            print(f"Database Error: {err}")

                case _:
                    print("Error: Invalid table name")
                    break

            ch = input("Do you want to update more records(y/n)?: ").strip().lower()
            if ch != "y":
                break
    finally:
        if mydb is not None and sqlcommand is not None:
            close_db_connection(mydb, sqlcommand)
        elif mydb is not None:
            mydb.close()

def search_data(table_name):
    mydb = None
    sqlcommand = None
    try:
        mydb, sqlcommand = get_db_connection()
        while True:
            match table_name:
                case "books":
                    try:
                        id = int(input("Enter the book id: "))
                    except ValueError:
                        print("Error: Invalid value entered")
                        continue
                    try:
                        sqlcommand.execute("SELECT * FROM books WHERE id = %s;", (id, ))
                        result = sqlcommand.fetchall()
                        print_record(sqlcommand, result)
                    except mysql.Error as err:
                        mydb.rollback()
                        print(f"Database Error: {err}")
                        continue
                case "transactions":
                    try:
                        id = int(input("Enter the transaction id: "))
                    except ValueError:
                        print("Error: Invalid value entered")
                        continue
                    try:
                        sqlcommand.execute("SELECT * FROM transactions WHERE id = %s;", (id, ))
                        result = sqlcommand.fetchall()
                        print_record(sqlcommand, result)
                    except mysql.Error as err:
                        mydb.rollback()
                        print(f"Database Error: {err}")
                        continue
                case _:
                    print("Error: Invalid table name")
                    break
            ch = input("Do you want to search more entries(y/n)?: ").strip().lower()
            if(ch != 'y'):
                break
    finally:
        if mydb is not None and sqlcommand is not None:
            close_db_connection(mydb, sqlcommand)
        elif mydb is not None:
            mydb.close()

def delete_data(table_name):
    mydb = None
    sqlcommand = None
    try:
        mydb, sqlcommand = get_db_connection()
        while True:
            match table_name:
                case "books":
                    try: 
                        id = int(input("Enter book id: "))
                    except ValueError as err:
                        print(f"Error: {err}")
                        continue
                    try:
                        sqlcommand.execute("SELECT * FROM books WHERE id = %s;", (id, ))
                        result = sqlcommand.fetchall()
                        print_record(sqlcommand, result)
                    except mysql.Error as err:
                        mydb.rollback()
                        print(f"Error: {err}")
                        continue
                    if not result:
                        print("Error: No record found")
                    else:
                        ch = input("Are you sure you want to delete this book(y/n)?: ").strip().lower()
                        if(ch == 'y'):
                            try:
                                sqlcommand.execute("DELETE FROM books WHERE id = %s;", (id, ))
                                mydb.commit()
                                print("System: Book deleted")
                            except mysql.Error as err:
                                mydb.rollback()
                                print(f"Error: {err}")
                                continue
                        else:
                            break
                case "transactions":
                    try:
                        id = int(input("Enter the transaction id: "))
                    except ValueError as err:
                        print(f"Error: {err}")
                        continue
                    try:
                        sqlcommand.execute("SELECT * FROM transactions WHERE id = %s;", (id, ))
                        result = sqlcommand.fetchall()
                        print_record(sqlcommand, result)
                    except mysql.Error as err:
                        mydb.rollback()
                        print(f"Error: {err}")
                        continue
                    if not result:
                        print("Error: No record found")
                    else:
                        ch = input("Are you sure you want to delete this transaction(y/n)?: ").strip().lower()
                        if(ch == 'y'):
                            try:
                                sqlcommand.execute("DELETE FROM transactions WHERE id = %s;", (id, ))
                                mydb.commit()
                                print("System: Transaction deleted")
                            except mysql.Error as err:
                                mydb.rollback()
                                print(f"Error: {err}")
                                continue
                        else:
                            break
                case _:
                    print("Error: Invalid table name")
                    break
            ch = input("Do you want to delete more records(y/n)?: ").strip().lower()
            if(ch != 'y'):
                break
    finally:
        if mydb is not None and sqlcommand is not None:
            close_db_connection(mydb, sqlcommand)
        elif mydb is not None:
            mydb.close()

def menu():
    table_map = {'a': 'books', 'b': 'transactions'}
    while True:
        print("\n<<< LIBRARY MANAGEMENT SYSTEM >>>")
        print("a. Books")
        print("b. Transactions")
        print("c. Exit")
        ch = input("Choose an option(a-c): ").strip().lower()
        if(ch == 'a' or ch == 'b'):
            table_name = table_map[ch]
            print("\n*** Operations ***")
            print("1. Add data")
            print("2. Display Data")
            print("3. Update data")
            print("4. Search data")
            print("5. Delete data")
            print("6. Exit")
            try: 
                ch2 = int(input("Choose an option(1-6): "))
            except ValueError:
                print("Error: Please enter a valid value")
                continue
            match ch2:
                case 1:
                    add_data(table_name)
                case 2:
                    print_table(table_name)
                case 3:
                    update_data(table_name)
                case 4:
                    search_data(table_name)
                case 5:
                    delete_data(table_name)
                case 6:
                    print("System: Session terminated")
                    break
                case _:
                    print("Error: Please enter a valid number")
                    continue
        elif(ch == 'c'):
            print("System: Session Terminated")
            break
        else:
            print("Error: Choose a valid option")
            continue

if __name__ == "__main__":
    create_database()
    create_tables()
    menu()