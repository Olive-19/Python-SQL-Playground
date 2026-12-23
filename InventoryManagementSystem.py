from config import DB_USER, DB_HOST, DB_PASSWORD
import mysql.connector as mysql

def create_database():
   mydb = None
   sqlcommand = None
   try:
      mydb = mysql.connect(host = DB_HOST, user = DB_USER, password =  DB_PASSWORD)
      sqlcommand = mydb.cursor()
      sqlcommand.execute("CREATE DATABASE IF NOT EXISTS inventory;")
      mydb.commit()
   except mysql.Error as err:
      print(f"Error: {err}")
      return False
   finally:
      if mydb is not None and sqlcommand is not None:
         close_db_connection(mydb, sqlcommand)
      elif mydb is not None:
         mydb.close()
   return True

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

def get_db_connection():
    mydb = mysql.connect(host = DB_HOST, user = DB_USER, password = DB_PASSWORD, database = "inventory")
    try:
        sqlcommand = mydb.cursor()
    except Exception as e:
        print(f"Error: {e}")
        mydb.close()
        raise
    return mydb, sqlcommand

def create_tables():
   mydb = None
   sqlcommand = None
   try:
      mydb, sqlcommand = get_db_connection()
      sqlcommand.execute("CREATE TABLE IF NOT EXISTS suppliers(supplier_id INT PRIMARY KEY, supplier_name VARCHAR(50), aadhar_no BIGINT, phone BIGINT, address VARCHAR(50));")
      sqlcommand.execute("CREATE TABLE IF NOT EXISTS products(product_id INT PRIMARY KEY, product_name VARCHAR(50), category VARCHAR(50), price INT, frequency INT, threshold INT, supplier_id INT, FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id));")
      sqlcommand.execute("CREATE TABLE IF NOT EXISTS customers(customer_id INT PRIMARY KEY, customer_name VARCHAR(50), phone BIGINT, address VARCHAR(50));")
      sqlcommand.execute("CREATE TABLE IF NOT EXISTS users(user_id INT PRIMARY KEY, user_name VARCHAR(50), password VARCHAR(20), designation VARCHAR(20));")
      sqlcommand.execute("CREATE TABLE IF NOT EXISTS transactions(transaction_id INT PRIMARY KEY, transaction_type VARCHAR(20), transaction_date DATE, user_id INT, product_id INT, FOREIGN KEY (product_id) REFERENCES products(product_id), FOREIGN KEY(user_id) REFERENCES users(user_id));")
      mydb.commit()
   except mysql.Error as err:
      if mydb is not None:
         mydb.rollback()
      print(f"Error: {err}")
      return False
   
   finally:
    if mydb is not None and sqlcommand is not None:
      close_db_connection(mydb, sqlcommand)
    elif mydb is not None:
       mydb.close()
   return True

def _render_table(headers, rows):
    """Renders normalized headers and rows in a bordered SQL-like table."""
    normalized_rows = [
        ["" if val is None else str(val) for val in row]
        for row in rows
    ]
    col_widths = [
        max([len(str(h))] + [len(r[i]) for r in normalized_rows])
        for i, h in enumerate(headers)
    ]
    header_row = " | ".join(
        str(h).ljust(col_widths[i]) for i, h in enumerate(headers)
    )
    separator = "-+-".join("-" * w for w in col_widths)

    print("\n" + separator)
    print(header_row)
    print(separator)
    for r in normalized_rows:
        print(" | ".join(r[i].ljust(col_widths[i]) for i in range(len(headers))))
    print(separator + "\n")

def print_table(table_name):
    """Fetches and prints query results in a clean, SQL-like bordered table format."""
    mydb = None
    sqlcommand = None
    try:
        mydb, sqlcommand = get_db_connection()
        sqlcommand.execute(f"SELECT * FROM {table_name};")
        rows = sqlcommand.fetchall()
        if not rows:
            print(f"\nNo records found in {table_name}.")
            return
        headers = [desc[0] for desc in sqlcommand.description]
        _render_table(headers, rows)
    except Exception as e:
        print(f"Error retrieving table data: {e}")
    finally:
        if mydb is not None and sqlcommand is not None:
            close_db_connection(mydb, sqlcommand)
        elif mydb is not None:
            mydb.close()

def print_record(sqlcommand, row):
    """Prints one or more database records in a bordered table format."""
    if not row or sqlcommand is None or not sqlcommand.description:
        print("No record to display.")
        return

    headers = [desc[0] for desc in sqlcommand.description]

    # Normalize input so `rows` is always a list of indexable sequences
    if isinstance(row, dict):
        rows = [[row.get(h) for h in headers]]
    elif isinstance(row, list):
        rows = [
            [r.get(h) for h in headers] if isinstance(r, dict) else r
            for r in row
        ]
    elif isinstance(row, tuple):
        rows = [row]
    else:
        rows = list(row)

    if not rows:
        print("No record to display.")
        return

    _render_table(headers, rows)     

def add_data(table_name):
   mydb = None
   sqlcommand = None
   print("\n*** RECORD ADDITION MENU ***")
   try:
      mydb, sqlcommand = get_db_connection()
      while True:
         match table_name:
            case "products":
                  try:
                     supplier_id = int(input("Enter the supplier id: "))
                     product_id = int(input("Enter the product id: "))
                     price = int(input("Enter the product price: "))
                     quantity = int(input("Enter the quantity: "))
                     threshold = int(input("Enter the re-order level: "))
                  except ValueError as err:
                     print(f"Error: Please enter a valid value.\n{err}")
                     continue
                  category = input("Enter the product category: ")
                  product_name = input("Enter the product name: ")
                  try:
                     query = "INSERT INTO products(product_id, product_name, category, price, frequency, threshold, supplier_id) VALUES(%s, %s, %s, %s, %s, %s, %s);"
                     values = (product_id, product_name, category, price, quantity, threshold, supplier_id)
                     sqlcommand.execute(query, values)
                     mydb.commit()
                     print("System: Record added successfully\n")
                  except mysql.Error as err:
                     mydb.rollback()
                     print(f"Error: {err}")
                     continue
                  ch = input("Do you want to add more entries(y/n)?: ").strip().lower()
                  if(ch != 'y'):
                     break
            
            case "suppliers":
                  try:
                     supplier_id = int(input("Enter the supplier id: "))
                     aadhar = int(input("Enter the supplier aadhar: "))
                     phone = int(input("Enter the supplier phone number: "))
                  except ValueError as err:
                     print(f"Error: {err}")
                     continue
                  supplier_name = input("Enter the supplier name: ")
                  address = input("Enter the supplier address: ")
                  try:
                     query = "INSERT INTO suppliers(supplier_id, supplier_name, aadhar_no, phone, address) VALUES(%s, %s, %s, %s, %s);"
                     values = (supplier_id, supplier_name, aadhar,  phone, address)
                     sqlcommand.execute(query, values)
                     mydb.commit()
                     print("System: Record added successfully\n")
                  except mysql.Error as err:
                     mydb.rollback()
                     print(f"Error: {err}")
                     continue
                  ch = input("Do you want to enter more entries(y/n)?: ").strip().lower()
                  if(ch != 'y'):
                     break

            case "customers":
                  try:
                     phone = int(input("Enter the customer phone number: "))
                     customer_id = int(input("Enter the customer id: "))
                  except ValueError as err:
                     print(f"Error: {err}")
                     continue
                  customer_name = input("Enter the customer name: ")
                  address = input("Enter the customer address: ")
                  try:
                     query = "INSERT INTO customers(customer_id, customer_name, phone, address) VALUES(%s, %s, %s, %s);"
                     values = (customer_id, customer_name, phone, address)
                     sqlcommand.execute(query, values)
                     mydb.commit()
                     print("System: Record added successfully\n")
                  except mysql.Error as err:
                     mydb.rollback()
                     print(f"Error: {err}")
                     continue
                  ch = input("Do you want to enter more entries(y/n)?: ").strip().lower()
                  if(ch != 'y'):
                     break

            case "transactions":
                  try:
                     user_id = int(input("Enter the user id: "))
                     prod_id = int(input("Enter the product id: "))
                     transaction_id = int(input("Enter the transaction id: "))
                  except ValueError as err:
                     print(f"Error: {err}")
                     continue
                  type = input("Enter the transaction type: ")
                  date = input("Enter the transaction date: ")
                  try:
                     query = "INSERT INTO transactions(transaction_id, transaction_type, transaction_date, user_id, product_id) VALUES(%s, %s,  %s, %s, %s);"
                     values = (transaction_id, type, date, user_id, prod_id)
                     sqlcommand.execute(query, values)
                     mydb.commit()
                     print("System: Record added successfully\n")
                  except mysql.Error as err:
                     mydb.rollback()
                     print(f"Error: {err}")
                     continue
                  ch = input("Do you want to enter more entries(y/n)?: ").strip().lower()
                  if(ch != 'y'):
                     break

            case "users":
                  try:
                     user_id = int(input("Enter the user id: "))
                  except ValueError as err:
                     print(f"Error: {err}")
                     continue
                  user_name = input("Enter the user name: ")
                  password = input("Enter the user password: ")
                  designation = input("Enter the user's designation: ")
                  try:
                     query = "INSERT INTO users(user_id, user_name, password, designation) VALUES(%s, %s, %s, %s);"
                     values = (user_id, user_name, password, designation)
                     sqlcommand.execute(query, values)
                     mydb.commit()
                     print("System: Record added successfully\n")
                  except mysql.Error as err:
                     mydb.rollback()
                     print(f"Error: {err}")
                     continue
                  ch = input("Do you want to enter more entries(y/n)?: ").strip().lower()
                  if(ch != 'y'):                
                     break

            case _:
                  print("Error: Invalid value entered\n")
                  break
  
   except mysql.Error as err:
      print(f"Error: {err}")
      if mydb is not None:
         mydb.rollback()
  
   finally:
      if mydb is not None and sqlcommand is not None:
         close_db_connection(mydb, sqlcommand)
      elif mydb is not None:
         mydb.close()

def update_data(table_name):
   mydb = None
   sqlcommand = None
   print("\n*** RECORD UPDATION MENU ***")
   try:
      mydb, sqlcommand = get_db_connection()
      while True:
         match table_name:
            case "products":
               try:
                  prod_id = int(input("Enter the product id: "))
               except ValueError:
                  print("Error: Please enter a valid product id")
                  continue
               try:
                  sqlcommand.execute("SELECT * FROM products WHERE product_id = %s;", (prod_id, ))
                  result = sqlcommand.fetchall()
               except mysql.Error as err:
                  mydb.rollback()
                  print(f"Error: {err}")
                  continue
               if not result:
                  print("Error: Product not found")
                  continue
               print_record(sqlcommand, result)
               print("\nChoose a field to update: ")
               print("a. Product Name")
               print("b. Category")
               print("c. Price ")
               print("d. Quantity")
               print("e. Supplier ID")
               print("f. Reorder Level")
               print("g. Exit")
               ch = input("Select an option(a-g): ").strip().lower()
               try:
                  if(ch  == 'a'):
                     new_name = input("Enter the new name: ")
                     sqlcommand.execute("UPDATE products SET product_name = %s WHERE product_id = %s;", (new_name, prod_id))
                     mydb.commit()
                     print("System: Record Updated\n")
                  elif (ch == 'b'):
                     new_category = input("Enter the new category: ")
                     sqlcommand.execute("UPDATE products SET category = %s WHERE product_id = %s;", (new_category, prod_id))
                     mydb.commit()
                     print("System: Record Updated\n")
                  elif (ch == 'c'):
                     try:
                        new_price = int(input("Enter the new price: "))
                     except ValueError:
                        print("Error: Please enter a valid price")
                        continue
                     sqlcommand.execute("UPDATE products SET price = %s WHERE product_id = %s;", (new_price, prod_id))
                     mydb.commit()
                     print("System: Record Updated\n")
                  elif (ch == 'd'):
                     try:
                        new_quantity = int(input("Enter the new  quantity: "))
                     except ValueError:
                        print(f"Error: Please enter a valid quantity")
                        continue
                     sqlcommand.execute("UPDATE products SET frequency = %s WHERE product_id = %s;", (new_quantity, prod_id))
                     mydb.commit()
                     print("System: Record Updated\n")
                  elif(ch == 'e'):
                     try:
                        new_supp = int(input("Enter the new supplier id: "))
                     except ValueError:
                        print("Error: Please enter a valid supplier id")
                        continue
                     sqlcommand.execute("UPDATE products SET supplier_id = %s WHERE product_id = %s;", (new_supp, prod_id))
                     mydb.commit()
                     print("System: Record Updated\n")
                  elif(ch == 'f'):
                     try:
                        new_threshold = int(input("Enter the new re-order level: "))
                     except ValueError:
                        print("Error: Please enter a valid re-order level.")
                        continue
                     sqlcommand.execute("UPDATE products SET threshold =  %s WHERE product_id = %s;", (new_threshold, prod_id))
                     mydb.commit()
                     print("System: Record Updated\n")
                  elif(ch == 'g'):
                     break
                  else:
                     print("Error: Invalid value entered\n")
                     continue
                  ch2 = input("Do you want to update more entries(y/n)?: ").strip().lower()
                  if(ch2 != 'y'):
                     break
               except mysql.Error as err:
                  mydb.rollback()
                  print(f"Error: {err}")
                  continue
            
            case "suppliers":
               try:
                  supplier_id = int(input("Enter the supplier id: "))
               except ValueError as err:
                  print(f"Error: Please enter a valid supplier id.\n{err}")
                  continue
               try:
                  sqlcommand.execute("SELECT * FROM suppliers WHERE supplier_id = %s;",(supplier_id, ))
                  result = sqlcommand.fetchall()
               except mysql.Error as err:
                  mydb.rollback()
                  print(f"Error: {err}")
                  continue
               if not result:
                  print("Error: Record not found.\n")
                  continue
               print_record(sqlcommand, result)
               print("\nChoose a field to update: ")
               print("a. Supplier Name")
               print("b. Supplier Aadhaar")
               print("c. Supplier Phone")
               print("d. Supplier Address")
               print("e. Exit")
               ch = input("Select an option(a-e): ").strip().lower()
               try:
                  if(ch == 'a'):
                     new_name = input("Enter the new supplier name: ")
                     sqlcommand.execute("UPDATE suppliers SET supplier_name = %s WHERE supplier_id = %s;", (new_name, supplier_id))
                     mydb.commit()
                     print("System: Record Updated")
                  elif(ch == 'b'):
                     try:
                        new_aadhar = int(input("Enter the new aadhar number: "))
                     except ValueError:
                        print("Error: Please enter a valid aadhar number.")
                        continue
                     sqlcommand.execute("UPDATE suppliers SET aadhar_no = %s WHERE supplier_id = %s;", (new_aadhar, supplier_id))
                     mydb.commit()
                     print("System: Record Updated")
                  elif(ch == 'c'):
                     try:
                        new_ph = int(input("Enter the new supplier phone number: "))
                     except ValueError:
                        print("Error: Please enter a valid supplier phone number.")
                        continue
                     sqlcommand.execute("UPDATE  suppliers SET phone = %s WHERE supplier_id = %s;",  (new_ph, supplier_id))
                     mydb.commit()
                     print("System: Record Updated")
                  elif(ch == 'd'):
                     new_add = input("Enter new supplier address: ")
                     sqlcommand.execute("UPDATE suppliers  SET address = %s WHERE supplier_id = %s;", (new_add, supplier_id))
                     mydb.commit()
                     print("System: Record Updated")
                  elif(ch == 'e'):
                     break
                  else:
                     print("Error: Invalid value entered\n")
                     continue
                  ch2 = input("Do you want to update more entries(y/n)?: ").strip().lower()
                  if(ch2 != 'y'):
                     break
               except mysql.Error as err:
                  mydb.rollback()
                  print(f"Error: {err}")
                  continue
            
            case "customers":
               try:
                  cust_id = int(input("Enter the customer id: "))
               except ValueError:
                  print(f"Error: Please enter a valid customer id")
                  continue
               try:
                  sqlcommand.execute("SELECT * FROM customers WHERE customer_id = %s;", (cust_id, ))
                  result = sqlcommand.fetchall()
               except mysql.Error as err:
                  mydb.rollback()
                  print(f"Error: {err}")
                  continue
               if not result:
                  print("Error: Record not found")
                  continue
               print_record(sqlcommand, result)
               print("\nChoose a field to update: ")
               print("a. Customer Name")
               print("b. Customer Phone")
               print("c. Customer Address")
               print("d. Exit")
               ch = input("Select an option(a-d): ").strip().lower()
               try:
                  if(ch == 'a'):
                     new_name = input("Enter the new customer name: ")
                     sqlcommand.execute("UPDATE customers SET customer_name = %s WHERE customer_id = %s;", (new_name, cust_id))
                     mydb.commit()
                     print("System: Record Updated")
                  elif(ch == 'b'):
                     try:
                        new_phone = int(input("Enter the new customer phone number: "))
                     except ValueError:
                        print(f"Error: Please enter a valid phone number")
                        continue
                     sqlcommand.execute("UPDATE customers SET phone = %s WHERE customer_id = %s;", (new_phone, cust_id))
                     mydb.commit()
                     print("System: Record Updated")
                  elif(ch == 'c'):
                     new_add = input("Enter the new customer address: ")
                     sqlcommand.execute("UPDATE customers SET address = %s WHERE customer_id = %s;",  (new_add, cust_id))
                     mydb.commit()
                     print("System: Record Updated")       
                  elif(ch == 'd'):
                     break
                  else:
                     print("Error: Invalid value entered\n")
                     continue
                  ch2 = input("Do you want to update more entries(y/n)?: ").strip().lower()
                  if(ch2 != 'y'):
                     break
               except mysql.Error as err:
                  mydb.rollback()
                  print(f"Error: {err}")
                  continue
               
            case "users":
               try:
                  user_id = int(input("Enter the user id: "))
               except ValueError as err:
                  print(f"Error: Please enter a valid user id.\n{err}")
                  continue
               try:
                  sqlcommand.execute("SELECT * FROM users WHERE user_id = %s;", (user_id, ))
                  result  = sqlcommand.fetchall()
               except mysql.Error as err:
                  mydb.rollback()
                  print(f"Error: {err}")
                  continue
               if not result:
                  print("Error: Record not found")
                  continue
               print_record(sqlcommand, result)
               print("\nChoose a field to update: ")
               print("a. User Name")
               print("b. User Designation")
               print("c. User Password")
               print("d. Exit")
               ch = input("Select an option(a-d): ").strip().lower()
               try:
                  if(ch == 'a'):
                     new_name = input("Enter the new user name: ")
                     sqlcommand.execute("UPDATE users  SET user_name = %s WHERE  user_id = %s;", (new_name, user_id))
                     mydb.commit()
                     print("System: Record Updated")
                  elif(ch == 'b'):
                     new_desi = input("Enter the new user designation: ")
                     sqlcommand.execute("UPDATE users SET designation = %s WHERE user_id = %s;", (new_desi, user_id))
                     mydb.commit()
                     print("System: Record Updated")
                  elif(ch == 'c'):
                     passw = input("Enter password:")
                     sqlcommand.execute("SELECT password FROM users WHERE user_id = %s;", (user_id, ))
                     pwd = sqlcommand.fetchone()
                     if(pwd and pwd[0] == passw):
                        new_pass = input("Enter the new user password: ")
                        sqlcommand.execute("UPDATE users SET password  = %s WHERE user_id = %s;", (new_pass, user_id))
                        mydb.commit()
                        print("System: Record Updated")
                     else:
                        print("Error: Invalid password")
                        continue
                  elif(ch == 'd'):
                     break
                  else:
                     print("Error: Invalid value entered\n")
                     continue
                  ch2 = input("Do you want to update more entries(y/n)?: ").strip().lower()
                  if(ch2 != 'y'):
                     break
               except mysql.Error as err:
                  mydb.rollback()
                  print(f"Error: {err}")
                  continue
            
            case "transactions":
               try:
                  trans_id = int(input("Enter the transaction id: "))
               except ValueError as err:
                  print(f"Error: {err}")
                  continue
               try:
                  sqlcommand.execute("SELECT * FROM transactions WHERE  transaction_id  = %s;", (trans_id, ))
                  result = sqlcommand.fetchall()
               except mysql.Error as err:
                  mydb.rollback()
                  print(f"Error: {err}")
                  continue
               if not result:
                  print("Error: Record not found")
                  continue
               print_record(sqlcommand, result)
               print("\nChoose a field to update: ")
               print("a. Transaction Type")
               print("b. Transaction Date")
               print("c. Exit")
               ch = input("Select an option(a-c): ").strip().lower()
               try:
                  if(ch == 'a'):
                     type = input("Enter the transaction type: ")
                     sqlcommand.execute("UPDATE transactions SET transaction_type = %s WHERE transaction_id = %s;", (type, trans_id))
                     mydb.commit()
                     print("System: Record Updated")
                  elif(ch == 'b'):
                     date = input("Enter the transaction date: ")
                     sqlcommand.execute("UPDATE transactions SET transaction_date = %s WHERE transaction_id = %s;", (date, trans_id))
                     mydb.commit()
                     print("System: Record Updated")
                  elif(ch == 'c'):
                     break
                  else:
                     print("Error: Invalid value entered\n")
                     continue
                  ch2 = input("Do you want to update more entries(y/n)?: ").strip().lower()
                  if(ch2 != 'y'):
                     break
               except mysql.Error as err:
                  mydb.rollback()
                  print(f"Error: {err}")
                  continue
            
            case _:
               print("Error: Invalid table name")
               return
   finally:
      if mydb is not None and sqlcommand is not None:
         close_db_connection(mydb, sqlcommand)
      elif mydb is not None:
         mydb.close()

def search_data(table_name):
   mydb = None
   sqlcommand = None
   print("\n*** RECORD SEARCH MENU ***")
   try:
      mydb, sqlcommand = get_db_connection()
      while True:
         match table_name:
            case "products":
               try:
                  print("How do you want to search records in this table? : \n1. Product ID\n2. Product Name\n3. Category\n4. Price\n5. Stock\n6. Threshold Value\n7. Supplier ID")
                  choice = int(input("Enter your choice(1-7):"))
                  if (choice == 1):
                     prod_id = int(input("Enter the product id: "))
                     sqlcommand.execute("SELECT * FROM products WHERE product_id = %s", (prod_id, ))
                     result = sqlcommand.fetchall()
                     print_record(sqlcommand, result)
                  elif(choice == 2):
                     prod_name = input("Enter the product name: ")
                     sqlcommand.execute("SELECT * FROM products WHERE product_name = %s", (prod_name, ))
                     result = sqlcommand.fetchall()
                     print_record(sqlcommand, result)
                  elif(choice == 3):
                     cat = input("Enter the product category: ")
                     sqlcommand.execute("SELECT * FROM products WHERE category = %s", (cat, ))
                     result = sqlcommand.fetchall()
                     print_record(sqlcommand, result)
                  elif(choice == 4):
                     price = int(input("Enter the product price: "))
                     sqlcommand.execute("SELECT * FROM products WHERE price = %s", (price, ))
                     result = sqlcommand.fetchall()
                     print_record(sqlcommand, result)
                  elif(choice == 5):
                     stock = int(input("Enter the stock value: "))
                     sqlcommand.execute("SELECT * FROM products WHERE frequency = %s", (stock, ))
                     result = sqlcommand.fetchall()
                     print_record(sqlcommand, result)
                  elif(choice == 6):
                     freq = int(input("Enter the threshold level: "))
                     sqlcommand.execute("SELECT * FROM products WHERE threshold = %s", (freq, ))
                     result = sqlcommand.fetchall()
                     print_record(sqlcommand, result)
                  elif(choice == 7):
                     supp = int(input("Enter the supplier id: "))
                     sqlcommand.execute("SELECT * FROM products WHERE supplier_id = %s", (supp, ))
                     result = sqlcommand.fetchall()
                     print_record(sqlcommand, result)
                  else:
                     print("Error: Invalid choice\n")
                     continue
                  ch2 = input("Do you want to search more entries(y/n)?: ").strip().lower()
                  if(ch2 != 'y'):
                     break
               except ValueError as err:
                  print(f"Error: {err}")
                  continue
               except mysql.Error as err:
                  if mydb is not None:
                     mydb.rollback()
                  print(f"Error: {err}")
                  continue
            
            case "suppliers":
               try:
                  print("How do you want to search records in this table? : \n1. Supplier ID\n2. Supplier Name\n3. Supplier Aadhar Number\n4. Supplier Phone Number\n5. Supplier Address")
                  choice = int(input("Enter your choice(1-5): "))
                  if(choice == 1):
                     supp_id = int(input("Enter the supplier id: "))
                     sqlcommand.execute("SELECT * FROM suppliers WHERE supplier_id = %s", (supp_id, ))
                     result = sqlcommand.fetchall()
                     print_record(sqlcommand, result)
                  elif(choice == 2):
                     supp_name = input("Enter the supplier name: ")
                     sqlcommand.execute("SELECT * FROM suppliers WHERE supplier_name = %s", (supp_name, ))
                     result = sqlcommand.fetchall()
                     print_record(sqlcommand, result)
                  elif(choice == 3):
                     supp_aad = int(input("Enter the supplier aadhar number: "))
                     sqlcommand.execute("SELECT * FROM suppliers WHERE aadhar_no = %s", (supp_aad, ))
                     result = sqlcommand.fetchall()
                     print_record(sqlcommand, result)
                  elif(choice == 4):
                     supp_phone = int(input("Enter the supplier phone number: "))
                     sqlcommand.execute("SELECT * FROM suppliers WHERE phone = %s", (supp_phone, ))
                     result = sqlcommand.fetchall()
                     print_record(sqlcommand, result)
                  elif(choice == 5):
                     supp_add = input("Enter the supplier address: ")
                     sqlcommand.execute("SELECT * FROM suppliers WHERE LOWER(address) LIKE LOWER(%s)", (f"%{supp_add}%",))
                     result = sqlcommand.fetchall()
                     print_record(sqlcommand, result)
                  else:
                     print("Error: Invalid choice\n")
                     continue
                  ch2 = input("Do you want to search more entries(y/n)?: ").strip().lower()
                  if(ch2 != 'y'):
                     break
               except ValueError as err:
                  print(f"Error: {err}")
                  continue
               except mysql.Error as err:
                  if mydb is not None:
                     mydb.rollback()
                  print(f"Error: {err}")
                  continue

            case "customers":
               try:
                  print("How do you want to search records in this table?: \n1. Customer ID\n2. Customer Name\n3. Customer Phone Number\n4. Customer Address")
                  choice = int(input("Enter your choice(1-4): "))
                  if(choice == 1):
                     cust_id = int(input("Enter the customer id: "))
                     sqlcommand.execute("SELECT * FROM  customers WHERE customer_id = %s", (cust_id, ))
                     result = sqlcommand.fetchall()
                     print_record(sqlcommand, result)
                  elif(choice == 2):
                     cust_name = input("Enter the customer name: ")
                     sqlcommand.execute("SELECT * FROM  customers WHERE customer_name = %s", (cust_name, ))
                     result = sqlcommand.fetchall()
                     print_record(sqlcommand, result)
                  elif(choice == 3):
                     phone = int(input("Enter the customer phone number: "))
                     sqlcommand.execute("SELECT * FROM customers WHERE phone = %s", (phone, ))
                     result = sqlcommand.fetchall()
                     print_record(sqlcommand, result)
                  elif(choice == 4):
                     add = input("Enter the customer address: ")
                     sqlcommand.execute("SELECT * FROM customers WHERE LOWER(address) LIKE LOWER(%s)", (f"%{add}%",))
                     result = sqlcommand.fetchall()
                     print_record(sqlcommand, result)
                  else:
                     print("Error: Invalid choice\n")
                     continue
                  ch2 = input("Do you want to search more entries(y/n)?: ").strip().lower()
                  if(ch2 != 'y'):
                     break
               except ValueError as err:
                  print(f"Error: {err}")
                  continue
               except mysql.Error as err:
                  if mydb is not None:
                     mydb.rollback()
                  print(f"Error: {err}")
                  continue

            case "users":
               try:
                  print("How do you want to search records in this table ?\n1. User ID\n2. User Name\n3. User Designation\n4. User Password")
                  choice = int(input("Enter your choice(1-4): "))
                  if(choice == 1):
                     user_id = int(input("Enter the user id: "))
                     sqlcommand.execute("SELECT * FROM  users WHERE user_id = %s", (user_id, ))
                     result = sqlcommand.fetchall()
                     print_record(sqlcommand, result)
                  elif(choice == 2):
                     user_name = input("Enter the user name: ")
                     sqlcommand.execute("SELECT * FROM  users WHERE user_name = %s", (user_name, ))
                     result = sqlcommand.fetchall()
                     print_record(sqlcommand, result)
                  elif(choice == 3):
                     designation = input("Enter the user designation: ")
                     sqlcommand.execute("SELECT * FROM users WHERE designation = %s", (designation, ))
                     result = sqlcommand.fetchall()
                     print_record(sqlcommand, result)
                  elif(choice == 4):
                     password = input("Enter the user password: ")
                     sqlcommand.execute("SELECT * FROM users WHERE password = %s", (password, ))
                     result = sqlcommand.fetchall()
                     print_record(sqlcommand, result)
                  else:
                     print("Error: Invalid choice\n")
                     continue
                  ch2 = input("Do you want to search more entries(y/n)?: ").strip().lower()
                  if(ch2 != 'y'):
                     break
               except ValueError as err:
                  print(f"Error: {err}")
                  continue
               except mysql.Error as err:
                  if mydb is not None:
                     mydb.rollback()
                  print(f"Error: {err}")
                  continue

            case "transactions":
                  try:
                     print("How do you want to search records in this table?\n1. Transaction ID\n2. Transaction Type\n3. User ID\n4. Product ID\n5. Transaction Date")
                     choice =  int(input("Enter your choice(1-5): "))
                     if(choice == 1):
                        transaction_id = int(input("Enter the transaction id: "))
                        sqlcommand.execute("SELECT * FROM  transactions WHERE transaction_id = %s", (transaction_id, ))
                        result = sqlcommand.fetchall()
                        print_record(sqlcommand, result)
                     elif(choice == 2):
                        transaction_type = input("Enter the transaction type: ")
                        sqlcommand.execute("SELECT * FROM  transactions WHERE transaction_type = %s", (transaction_type, ))
                        result = sqlcommand.fetchall()
                        print_record(sqlcommand, result)
                     elif(choice == 3):
                        user_id = int(input("Enter the user id: "))
                        sqlcommand.execute("SELECT * FROM transactions WHERE user_id = %s", (user_id, ))
                        result = sqlcommand.fetchall()
                        print_record(sqlcommand, result)
                     elif(choice == 4):
                        prod_id = int(input("Enter the product id: "))
                        sqlcommand.execute("SELECT * FROM transactions WHERE product_id = %s", (prod_id, ))
                        result = sqlcommand.fetchall()
                        print_record(sqlcommand, result)
                     elif(choice == 5):
                        tran_date = input("Enter the transaction date: ")
                        sqlcommand.execute("SELECT *  FROM transactions WHERE transaction_date = %s", (tran_date, ))
                        result = sqlcommand.fetchall()
                        print_record(sqlcommand, result)
                     else:
                        print("Error: Invalid choice\n")
                        continue
                     ch2 = input("Do you want to search more entries(y/n)?: ").strip().lower()
                     if(ch2 != 'y'):
                        break
                  except ValueError as err:
                     print(f"Error: {err}")
                     continue
                  except mysql.Error as err:
                     if mydb is not None:
                        mydb.rollback()
                     print(f"Error: {err}")
                     continue
            
            case _:
               print("Error: Invalid table name\n") 
               break
            
   except mysql.Error as err:
      if mydb is not None:
         mydb.rollback()
      print(f"Error: {err}")

   finally:
      if mydb is not None and sqlcommand is not None:
         close_db_connection(mydb, sqlcommand)
      elif mydb is not None:
         mydb.close()

def delete_data(table_name):
 mydb = None
 sqlcommand = None
 print("\n*** RECORD DELETION MENU ***")
 try:
   mydb, sqlcommand = get_db_connection()
   while True:
      match table_name:
         case "products":
            try:
               id = int(input("Enter the product id: "))
            except ValueError:
               print(f"Error: Please enter a valid product id")
               continue
            try:
               sqlcommand.execute("SELECT * FROM products WHERE  product_id  = %s;", (id, ))
               result = sqlcommand.fetchall()
            except mysql.Error as err:
               mydb.rollback()
               print(f"Error: {err}")
               continue
            if not result:
               print("Error: Record not found")
               continue
            print_record(sqlcommand, result)
            ch = input("Are you sure you want to delete this record (y/n)?: ").strip().lower()
            try:
               if(ch  == 'y'):
                  sqlcommand.execute("DELETE FROM products WHERE product_id = %s;", (id, ))
                  mydb.commit()
                  print("System: Record Deleted")
               elif(ch == 'n'):
                  print("System: Record deletion aborted")
                  break
               else:
                  print("Error: Invalid value entered\n")
                  continue
               ch2 = input("Do you want to delete more entries(y/n)?: ").strip().lower()
               if(ch2 != 'y'):
                  break
            except mysql.Error as err:
               mydb.rollback()
               print(f"Error: {err}")
               continue
         
         case "suppliers":
            try:
               id = int(input("Enter the supplier id: "))
            except ValueError:
               print(f"Error: Please enter a valid supplier id")
               continue
            try:
               sqlcommand.execute("SELECT * FROM suppliers WHERE  supplier_id  = %s;", (id, ))
               result = sqlcommand.fetchall()
            except mysql.Error as err:
               mydb.rollback()
               print(f"Error: {err}")
               continue
            if not result:
               print("Error: Record not found")
               continue
            print_record(sqlcommand, result)       
            ch = input("Are you sure you want to delete this record (y/n)?: ").strip().lower()
            try:
               if(ch  == 'y'):
                  sqlcommand.execute("DELETE FROM suppliers WHERE supplier_id = %s;", (id, ))
                  mydb.commit()
                  print("System: Record Deleted")
               elif(ch == 'n'):
                  print("System: Record deletion aborted")
                  break
               else:
                  print("Error: Invalid value entered\n")   
                  continue
               ch2 = input("Do you want to delete more entries(y/n)?: ").strip().lower()
               if(ch2 != 'y'):
                  break
            except mysql.Error as err:
               mydb.rollback()
               print(f"Error: {err}")
               continue
         
         case "customers":
            try:
               id = int(input("Enter the customer id: "))
            except ValueError:
               print("Error: Please enter a valid customer id")
               continue
            try:
               sqlcommand.execute("SELECT * FROM customers WHERE  customer_id  = %s;", (id, ))
               result = sqlcommand.fetchall()
            except mysql.Error as err:
               mydb.rollback()
               print(f"Error: {err}")
               continue
            if not result:
               print("Error: Record not found")
               continue
            print_record(sqlcommand, result)
            ch = input("Are you sure you want to delete this record (y/n)?: ").strip().lower()
            try:
               if(ch  == 'y'):
                  sqlcommand.execute("DELETE FROM customers WHERE customer_id = %s;", (id, ))
                  mydb.commit()
                  print("System: Record Deleted")
               elif(ch == 'n'):
                  print("System: Record deletion aborted")
                  break
               else:
                  print("Error: Invalid value entered\n")
                  continue
               ch2 = input("Do you want to delete more entries(y/n)?: ").strip().lower()
               if(ch2 != 'y'):
                  break
            except mysql.Error as err:
               mydb.rollback()
               print(f"Error: {err}")
               continue
         
         case "users":
            try:
               id = int(input("Enter the user id: "))
            except ValueError:
               print("Error: Please enter a valid user id")
               continue
            try:
               sqlcommand.execute("SELECT * FROM users WHERE  user_id  = %s;", (id, ))
               result = sqlcommand.fetchall()
            except mysql.Error as err:
               mydb.rollback()
               print(f"Error: {err}")
               continue
            if not result:
               print("Error: Record not found")
               continue
            print_record(sqlcommand, result)
            ch = input("Are you sure you want to delete this record (y/n)?: ").strip().lower()
            try:
               if(ch  == 'y'):
                  sqlcommand.execute("DELETE FROM users WHERE user_id = %s;", (id, ))
                  mydb.commit()
                  print("System: Record Deleted")
               elif(ch == 'n'):
                  print("System: Record deletion aborted")
                  break
               else:
                  print("Error: Invalid value entered\n")
                  continue
               ch2 = input("Do you want to delete more entries(y/n)?: ").strip().lower()
               if(ch2 != 'y'):
                  break
            except mysql.Error as err:
               mydb.rollback()
               print(f"Error: {err}")
               continue
         
         case "transactions":
            try:
               id = int(input("Enter the transaction id: "))
            except ValueError:
               print("Error: Please enter a valid transaction id")
               continue
            try:
               sqlcommand.execute("SELECT * FROM transactions WHERE  transaction_id  = %s;", (id, ))
               result = sqlcommand.fetchall()
            except mysql.Error as err:
               mydb.rollback()
               print(f"Error: {err}")
               continue
            if not result:
               print("Error: Record not found")
               continue
            print_record(sqlcommand, result)
            ch = input("Are you sure you want to delete this record (y/n)?: ").strip().lower()
            try:
               if(ch  == 'y'):
                  sqlcommand.execute("DELETE FROM transactions WHERE transaction_id = %s;", (id, ))
                  mydb.commit()
                  print("System: Record Deleted")
               elif(ch == 'n'):
                  print("System: Record deletion aborted")
                  break
               else:
                  print("Error: Invalid value entered\n")
                  continue
               ch2 = input("Do you want to delete more entries(y/n)?: ").strip().lower()
               if(ch2 != 'y'):
                  break
            except mysql.Error as err:
               mydb.rollback()
               print(f"Error: {err}")
               continue
         
         case _:
            print("Error: Invalid table name")
            return
 finally:
   if mydb is not None and sqlcommand is not None:
      close_db_connection(mydb, sqlcommand)
   elif mydb is not None:
      mydb.close()

def menu():
   TABLE_MAP = {
    'a': 'products',
    'b': 'suppliers',
    'c': 'customers',
    'd': 'transactions',
    'e': 'users'
}
   while True:
      print("\n*** INVENTORY MANAGEMENT SYSTEM ***")
      print("a. Products")
      print("b. Suppliers")
      print("c. Customers")
      print("d. Transactions")
      print("e. Users")
      print("f. Exit")
      ch = input("Enter your choice(a-f): ").strip().lower()
      if(ch in TABLE_MAP):
         table_name = TABLE_MAP[ch]
         print("\n** Operations **")
         print("1. Add Data")
         print("2. Update Data")
         print("3. Search Data")
         print("4. Delete Data")
         print("5. Display Data")
         print("6. Exit")
         try:
            ch2 = int(input("Enter your choice(1-6): "))
         except ValueError as err:
            print(f"Error: {err}")
            continue
         match ch2:
            case 1:
              add_data(table_name)
            case 2:
              update_data(table_name)
            case 3:
              search_data(table_name)
            case 4:
              delete_data(table_name)
            case 5:
               print_table(table_name)
            case 6:
               print("System: Session Terminated.\n")
               return
            case _:
               print("Error: Invalid value entered.\n")

      elif (ch == 'f'):
         print("System: Session Terminated.\n")
         break
      else:
         print("Error: Invalid value entered\n")
         continue

if __name__ == "__main__":
   create_database()
   create_tables()
   menu()