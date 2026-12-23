from config import DB_USER, DB_HOST, DB_PASSWORD
import mysql.connector as mysql

def create_database():
   mydb = None
   sqlcommand = None
   try:
      mydb = mysql.connect(host = DB_HOST, user = DB_USER, password = DB_PASSWORD)
      sqlcommand = mydb.cursor()
      sqlcommand.execute("CREATE DATABASE IF NOT EXISTS bank;")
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

def get_db_connection():
    mydb = mysql.connect(host = DB_HOST, user = DB_USER, password = DB_PASSWORD, database = "bank")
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

def create_file():
   try:
      mydb, sqlcommand = get_db_connection()
      sqlcommand.execute("CREATE TABLE IF NOT EXISTS account(acc_no INT PRIMARY KEY, name VARCHAR(50), age INT, phone BIGINT, dob VARCHAR(20), address VARCHAR(50), aadhar_no BIGINT, bank_balance BIGINT);")
      sqlcommand.execute("CREATE TABLE IF NOT EXISTS loan(acc_no INT , aadhar_no BIGINT, name VARCHAR(50), phone BIGINT, principal INT, time INT, rate INT, FOREIGN KEY(acc_no) REFERENCES account(acc_no));")
      mydb.commit()
   except mysql.Error as err:
      print(f"Error: {err}")
      mydb.rollback()
      return False
   finally:
      if mydb is not None and sqlcommand is not None:
         close_db_connection(mydb, sqlcommand)
      elif mydb is not None:
         mydb.close()
   return True

def master_check_balance():
   try:
      mydb, sqlcommand = get_db_connection()
      sqlcommand.execute("SELECT * FROM account;")
      result = sqlcommand.fetchall()
      print_table(sqlcommand, result)
   except mysql.Error as err:
      print(f"Error: {err}")
      mydb.rollback()
   finally:
      if mydb is not None and sqlcommand is not None:
         close_db_connection(mydb, sqlcommand)
      elif mydb is not None:
         mydb.close()

def check_balance():
   mydb = None
   sqlcommand = None
   try:
      mydb, sqlcommand = get_db_connection()
      try:
         acc = int(input("Enter the account number: "))
      except ValueError as err:
         print(f"Error: {err}")
      try:
         sqlcommand.execute("SELECT name, bank_balance FROM account WHERE acc_no = %s;", (acc,))
         result = sqlcommand.fetchone()
      except mysql.Error as err:
         print(f"Error: {err}")
         mydb.rollback()
      if result:
         # print(f"\nBank Balance for {result[0]} is {result[1]}")
         print_table(sqlcommand, [result])
      else:
         print("\nError: Account Number is invalid")
   finally:
      if mydb is not None and sqlcommand is not None:
         close_db_connection(mydb, sqlcommand)
      elif mydb is not None:
         mydb.close()

def create_account():
   mydb = None
   sqlcommand = None
   try:
      while True:
         mydb, sqlcommand = get_db_connection()
         ch = input("Do you want to create a new account(y/n)?: ")
         if(ch != 'y'):
            print("\nError: Account creation cancelled")
            break
         try:
            acc_no = int(input("Enter the Account Number of the client : "))
            aadhar_no = int(input("Enter the Adhaar number of the client : "))
            age = int(input("Enter the Age of the client : "))
            ph_no = int(input("Enter the Phone Number of the client : "))
            bank_blnc = int(input("Enter the Bank Balance of the client : "))
         except ValueError as err:
            print(f"Error: {err}")
            continue
         name = input("Enter the Name of the client : ")
         addrs = input("Enter the Address of the client : ")
         dob = input("Enter the Date of Birth of the client : ")
         try:
            query = "INSERT INTO account (acc_no,name,age,phone,dob,address,aadhar_no,bank_balance) VALUES(%s,%s,%s,%s,%s,%s,%s,%s);"
            values = (acc_no,name,age,ph_no,dob,addrs,aadhar_no,bank_blnc)
            sqlcommand.execute(query,values)
            mydb.commit()
         except mysql.Error as err:
            print(f"Error: {err}")
            mydb.rollback()
         ch = input("Do you want to enter more entries(y/n)? : ").strip().lower()
         if ch == 'n':
            print("\nAccount Registration complete. Thank You for trusting us")
            break
   finally:
      if mydb is not None and sqlcommand is not None:
         close_db_connection(mydb, sqlcommand)
      elif mydb is not None:
         mydb.close()

def deposit_money():
   mydb = None
   sqlcommand = None
   try:
      mydb, sqlcommand = get_db_connection()
      while True:
         ch = input("Do you want to deposit money(y/n)?: ").strip().lower()
         if(ch != 'y'):
            print("\nError: Money cannot be deposited")
            break
         try:
            acc_no = int(input("Enter the account number: "))
         except ValueError as err:
            print(f"Error: {err}")
            continue
         try:
            sqlcommand.execute("SELECT * FROM account WHERE acc_no = %s;", (acc_no, ))
            result = sqlcommand.fetchone()
         except mysql.Error as err:
            print(f"Error: {err}")
            mydb.rollback()
            continue
         if not result:
            print("\nError: Account Number not found")
            break
         else:
            try:
               deposit_amount = int(input("Enter the amount to be deposited"))
               if(deposit_amount <= 0):
                  print("\nError: Amount less than ₹1 cannot be deposited")
                  break
            except ValueError as err:
               print(f"Error: {err}")
               continue
            try:
               sqlcommand.execute("UPDATE account SET bank_balance = bank_balance + %s WHERE acc_no = %s;", (deposit_amount, acc_no))
               print("System: Bank Balance updated")
               mydb.commit() 
            except mysql.Error as err:
               print(f"Error: {err}")
               mydb.rollback()
   finally:
      if mydb is not None and sqlcommand is not None:
         close_db_connection(mydb, sqlcommand)
      elif mydb is not None:
         mydb.close()
   
def withdraw_money():
   mydb = None
   sqlcommand = None
   try:
      mydb, sqlcommand = get_db_connection()
      while True:
         ch = input("Do you want to withdraw money(y/n)?: ").strip().lower()
         if(ch != 'y'):
            print("\nError: Money cannot be withdrawn")
            break
         try:
            acc_no = int(input("Enter the account number: "))
         except ValueError as err:
            print(f"Error: {err}")
            continue
         try:
            sqlcommand.execute("SELECT * FROM account WHERE acc_no = %s;", (acc_no, ))
            result = sqlcommand.fetchone()
            if not result:
               print("\nError: Account Number not found")
               break
         except mysql.Error as err:
            print(f"Error: {err}")
            mydb.rollback()
            continue
         try:
            withdraw_amount = int(input("Enter the amount to be withdrawn: "))
            available_money = result[7]
            if(withdraw_amount <= 0):
               print("\nError: Amount cannot be less than 1")
               break
            if (withdraw_amount > available_money):
               print("\nError: Insufficient amount for withdrawal")
               break
         except ValueError as err:
            print(f"Error: {err}")
            continue
         try:
            sqlcommand.execute("UPDATE account SET bank_balance = bank_balance - %s WHERE acc_no = %s;", (withdraw_amount, acc_no))
            print("\nBank Balance updated")
            mydb.commit()
         except mysql.Error as err:
            print(f"Error: {err}")
            mydb.rollback()
            continue
   finally:
      if mydb is not None and sqlcommand is not None:
         close_db_connection(mydb, sqlcommand)
      elif mydb is not None:
         mydb.close()

def update_details():
 mydb = None
 sqlcommand = None
 try:
   mydb, sqlcommand = get_db_connection()
   while True:
      ch = input("Do you want to update details(y/n)?: ").strip().lower()
      if (ch != 'y'):
         print("\nError: Account details cannot be updated")
         break
      try:
         acc_no = int(input("Enter the Account Number: "))
         sqlcommand.execute("SELECT * FROM account WHERE acc_no = %s;", (acc_no,))
         result = sqlcommand.fetchone()
         if not result:
            print("\nError: Account Number not found")
            break
      except ValueError as err:
         print(f"Error: {err}")
         continue
      except mysql.Error as err:
         print(f"Error: {err}")
         mydb.rollback()
         continue
      print("Select what you want to update ")
      print("Press a to change the name of client ")
      print("Press b to change the aadhaar number of client ")
      print("Press c to change the phone number of client ")
      print("Press d to change the age of client ")
      print("Press e to change the date of birth of client ")
      print("Press f to change the address of client ")
      print("Press g to cancel the updation")
      ch = input("Enter your choice(a-g): ").strip().lower()
      match ch:
         case 'a':
            new_name = input("Enter the new name of the client: ")
            try:
               sqlcommand.execute("UPDATE account SET name = %s WHERE acc_no = %s;", (new_name, acc_no))
               print("System: Record Updated")
            except mysql.Error as err:
               print(f"Error: {err}")
               mydb.rollback()
               continue
         
         case 'b':
            try:
               new_aadhar = int(input("Enter new aadhar number of the client: "))
               sqlcommand.execute("UPDATE account SET aadhar_no = %s WHERE acc_no = %s;", (new_aadhar, acc_no))
               print("System: Record Updated")
            except ValueError as err:
               print(f"Error: {err}")
               continue
            except mysql.Error as err:
               print(f"Error: {err}")
               mydb.rollback()
               continue

         case 'c':
            try:
               new_ph = int(input("Enter the new phone number of the client: "))
               sqlcommand.execute("UPDATE account SET phone = %s WHERE acc_no = %s;", (new_ph, acc_no))
               print("System: Record Updated")
            except ValueError as err:
               print(f"Error: {err}")
               continue
            except mysql.Error as err:
               print(f"Error: {err}")
               mydb.rollback()
               continue

         case 'd':
            try:
               new_age = int(input("Enter new age of the client: "))
               if not(new_age <= 0):
                  sqlcommand.execute("UPDATE account SET age = %s WHERE acc_no = %s;", (new_age, acc_no))
                  print("System: Record updated")
               else:
                  print("Error: Invalid age entered")
                  break
            except ValueError as err:
               print(f"Error: {err}")
               continue
            except mysql.Error as err:
               print(f"Error: {err}")
               mydb.rollback()
               continue
            
         case 'e':
            new_dob = input("Enter the new date of birth of the client: ")
            try:
               sqlcommand.execute("UPDATE account SET dob = %s WHERE acc_no = %s;", (new_dob, acc_no))
               print("System: Record Updated")
            except mysql.Error as err:
               print(f"Error: {err}")
               mydb.rollback()
               continue
            
         case 'f':
            new_addrs = input("Enter the new address of the client: ")
            try:
               sqlcommand.execute("UPDATE account SET address = %s WHERE acc_no = %s;", (new_addrs, acc_no))
               print("\nSystem: Record Updated")
            except mysql.Error as err:
               print(f"Error: {err}")
               mydb.rollback()
               continue

         case 'g':
            print("\nError: Updation Cancelled")
            break
      mydb.commit()
 finally:
   if mydb is not None and sqlcommand is not None:
      close_db_connection(mydb, sqlcommand)
   elif mydb is not None:
      mydb.close()

def delete_account():
 mydb = None
 sqlcommand = None
 try:
   mydb, sqlcommand = get_db_connection()
   while True:
      try:
         ch = input("Do you want to delete account(y/n)?: ").strip().lower()

         if(ch != 'y'):
            print("\nError: Account deletion cancelled")
            break
         
         acc_no = int(input("Enter the account number of the account to be deleted: "))
         sqlcommand.execute("SELECT bank_balance FROM account WHERE acc_no = %s;", (acc_no, ))
         result = sqlcommand.fetchone()

         if not result:
            print("\nError: Account Number not found")
            continue
         balance = result[0]
         if (balance > 0):
            print("\nError: Account cannot be deleted withdraw remaining amount first")
            withdraw_money()
            break

         sqlcommand.execute("SELECT * FROM loan WHERE acc_no = %s;", (acc_no, ))
         loan_result = sqlcommand.fetchone()

         if loan_result:
            print(f"\nError: Active loan(s) found, account cannot be deleted")
            print("Clear all dues for activate account closure")
            break

         ch2 = input("Are you sure you want to delete this account(y/n)?: ") 
         if(ch2 != 'y'):
            print("\nSystem: Account Deletion Cancelled")
            break

         sqlcommand.execute("DELETE FROM account WHERE acc_no = %s;", (acc_no, ))
         print("\nSystem: Account Deleted. successfully")
         mydb.commit()
      except ValueError as err:
         print(f"Error: {err}")
         continue
      except mysql.Error as err:
         print(f"Error: {err}")
         mydb.rollback()
         continue
 finally:
   if mydb is not None and sqlcommand is not None:
      close_db_connection(mydb, sqlcommand)
   elif mydb is not None:
      mydb.close()
    
def search_account():
 try:
   mydb, sqlcommand = get_db_connection()
   while True:
    try:
      choice = input("Do you want to search record(s)(y/n)?:").strip().lower()
      if(choice != 'y'):
         print("\nError: Account record search cancelled")
         break
      print("Enter the account number or the aadhar number of the client to search for records ")
      ch = input("Enter your choice(a/b): ").strip().lower()
      if(ch != 'a' and ch != 'b'):
         print("\nError: Invalid value entered. Account search cancelled")
         break
      elif ch == 'a':
         acc_no = int(input("Enter the account number: "))
         sqlcommand.execute("SELECT * FROM account WHERE acc_no = %s;", (acc_no, ))
         result = sqlcommand.fetchall()
         print_table(sqlcommand, result)
      elif ch == 'b':
         aadhar_no = int(input("Enter the aadhar number of the client: "))
         sqlcommand.execute("SELECT * FROM account WHERE aadhar_no = %s;", (aadhar_no, ))
         result = sqlcommand.fetchall()
         print_table(sqlcommand, result)
    except ValueError as err:
       print(f"Error: {err}")
       continue
    except mysql.Error as err:
       print(f"Error: {err}")
       mydb.rollback()
       continue
 finally:
   if mydb is not None and sqlcommand is not None:
      close_db_connection(mydb, sqlcommand)
   elif mydb is not None:
      mydb.close()

def add_loan():
 mydb = None
 sqlcommand = None
 try:
   mydb, sqlcommand = get_db_connection()
   while True:
      try:
         ch = input("Do you want to avail loan services(y/n)?: ").strip().lower()
         if(ch != 'y'):
            print("\nError: Loan Servies declined")
            break
         acc_no = int(input("Enter the account number: "))
         sqlcommand.execute("SELECT * FROM account WHERE acc_no = %s ;", (acc_no, ))
         result = sqlcommand.fetchone()
         if not result:
            print("\nError: Account Number not found")
            break
         sqlcommand.execute("SELECT * FROM loan WHERE acc_no = %s;", (acc_no, ))
         result1 = sqlcommand.fetchone()
         if result1:
            print("\nError: Active loan record found. Clear all dues to avail loan services.")
         elif not result1:   
            aadhar_no = int(input("Enter your aadhar number: "))
            name = input("Enter your name: ")
            phone = int(input("Enter your phone number: "))
            principal = int(input("Enter the principal amount: "))
            time = int(input("Enter the time duration for loan (in years): "))
            rate = int(input("Enter the loan rate: "))
            query = "INSERT INTO loan (acc_no, aadhar_no, name, phone, principal, time, rate) VALUES(%s, %s, %s, %s, %s, %s, %s);"
            values = (acc_no, aadhar_no, name, phone, principal, time, rate)
            sqlcommand.execute(query, values)
            mydb.commit()
            print(f"\nSystem: Loan Registered for acccount number = {acc_no}\n")
            ch2 = input("Do you want to continue with more entries(y/n)?: ").strip().lower()
            if(ch2 != 'y'):
               print("\nLoan Registraion complete. Thank You for choosing us\n")
               break
      except ValueError as err:
         print(f"Error: {err}")
         continue
      except mysql.Error as err:
         print(f"Error: {err}")
         mydb.rollback()
         continue
 finally:
      if mydb is not None and sqlcommand is not None:
         close_db_connection(mydb, sqlcommand)
      elif mydb is not None:
         mydb.close()

def search_loan_data():
   mydb = None
   sqlcommand = None
   try:
      mydb, sqlcommand = get_db_connection()
      while True:
         try:
            acc_no = int(input("Enter the account number to search for active loans: "))
            sqlcommand.execute("SELECT * FROM loan WHERE acc_no = %s;", (acc_no, ))
            result = sqlcommand.fetchone()
            if not result:
               print("System:  No active loan record found")
               break
            sqlcommand.execute("SELECT (principal*rate*time/100) AS interest FROM loan WHERE acc_no = %s;", (acc_no, ))
            interest = sqlcommand.fetchone()
            print(f"1 active loan record found for {acc_no} issued in the name of {result[2]}, interest: {interest[0]}")
            ch = input("Do you want to continue searching loan records for further entries(y/n)?: ").strip().lower()
            if(ch != 'y'):
               print("System: Loan record search cancelled")
               break
         except ValueError as err:
            print(f"Error: {err}")
            continue
         except mysql.Error as err:
            print(f"Error: {err}")
            mydb.rollback()
            continue
   finally:
      if mydb is not None and sqlcommand is not None:
         close_db_connection(mydb, sqlcommand)
      elif mydb is not None:
         mydb.close()

def delete_loan():
 mydb = None
 sqlcommand = None
 try:
   mydb, sqlcommand = get_db_connection()
   while True:
      try:
         ch = input("Do you want to delete a loan record(y/n)?: ").strip().lower()
         if(ch != 'y'):
            print("\nError: Loan Deletion cancelled")
            break
         acc_no = int(input("Enter the account number: "))
         sqlcommand.execute("SELECT * FROM loan WHERE acc_no = %s;", (acc_no, ))
         result = sqlcommand.fetchone()
         if not result:
            print(f"\nError: No active loan record found for {acc_no}")
            break
         interest = (result[4] * result[5] * result[6] / 100)
         total_due = interest + result[4]
         print(f"Total due: ₹{total_due}\nHas this loan fully settled(y/n)?: ")
         ch2 = input().strip().lower()
         if(ch2 != 'y'):
            print("\nError: Loan record retention maintained. Deletion aborted")
            break
         sqlcommand.execute("DELETE FROM loan WHERE acc_no = %s", (acc_no, ))
         mydb.commit()
      except ValueError as err:
         print(f"Error: {err}")
         continue
      except mysql.Error as err:
         print(f"Error: {err}")
         mydb.rollback()
         continue
 finally:
   if mydb is not None and sqlcommand is not None:
      close_db_connection(mydb, sqlcommand)
   elif mydb is not None:
      mydb.close()

def menu():
    while True:
     print("\n*** BANK MANAGEMENT SYSTEM ***\n")
     print("Press 1 to create account")
     print("Press 2 to check balance")
     print("Press 3 to deposit money")
     print("Press 4 to withdraw money")
     print("Press 5 to update account details")
     print("Press 6 to delete account")
     print("Press 7 to search data")
     print("Press 8 to apply for loan")
     print("Press 9 to calculate interest amount on loan")
     print("Press 10 to delete amount from loan table")
     print("Press 11 to print bank record")
     print("Press 12 to exit")
     ch = input("Enter your choice(1-12): ")
                
     if ch == '1':
        create_account()
     
     elif ch == '2':
        check_balance()
        
     elif ch == '3':
        deposit_money()
                
     elif ch == '4':
        withdraw_money()
        
     elif ch == '5':
        update_details()
                
     elif ch == '6':
        delete_account()
                
     elif ch == '7':
        search_account()
                
     elif ch == '8':
        add_loan()
        
     elif ch == '9':
        search_loan_data()
        
     elif ch == '10':
        delete_loan()
        
     elif ch == '11':
        print_table("accounts")
        print("\n")
        print_table("loans")
     
     elif ch == '12':
        print("Session Terminated\nClosing the program")
        break

     else:
        print("Invalid choice. Please enter a number between (1-12) : ")

if __name__ == "__main__":
   create_database()
   create_file()
   menu()