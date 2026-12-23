from config import DB_PASSWORD, DB_HOST, DB_USER
import mysql.connector as mysql

def create_database():
    try:
        mydb = mysql.connect(host = DB_HOST, user = DB_USER, password = DB_PASSWORD)
        sqlcommand = mydb.cursor()
        sqlcommand.execute("CREATE DATABASE IF NOT EXISTS college;")
        mydb.commit()
    finally:
        if mydb is not None and sqlcommand is not None:
            close_db_connection(mydb, sqlcommand)

def get_db_connection():
    mydb = mysql.connect(host = DB_HOST, user = DB_USER, password = DB_PASSWORD, database = "college")
    sqlcommand = mydb.cursor()
    return mydb, sqlcommand

def close_db_connection(mydb, sqlcommand):
    sqlcommand.close()
    mydb.close()

def create_table():
 try:
    mydb, sqlcommand = get_db_connection()
    try:
        sqlcommand.execute("CREATE TABLE IF NOT EXISTS students(reg_no INT PRIMARY KEY, name VARCHAR(60) NOT NULL, aadhar VARCHAR(12), dob DATE, course ENUM('BTech', 'MBBS', 'BCA', 'BSC', 'BBA', 'LLB', 'BA'), fees INT, hostel_block ENUM('B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'G1', 'G2', 'G3', 'G4', 'G5', 'G6'), room_no VARCHAR(03));")
    except mysql.Error as err:
        print(f"Error: {err}")
        mydb.rollback()
 finally:
    if mydb is not None and sqlcommand is not None:
        close_db_connection(mydb, sqlcommand)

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

def enroll():
    mydb, sqlcommand = get_db_connection()
    try:
        while True:
            try:
                reg_no = int(input("Enter the registration number: "))
            except ValueError:
                print("Error: Please enter a valid number")
                continue
            name = input("Enter the student name: ")
            aadhar = input("Enter the student aadhar number: ")
            dob = input("Enter the student's dob(yyyy-mm-dd): ")
            course = input("Enter the student's course(BTech/MBBS/BCA/BSC/BBA/LLB/BA): ")
            try:
                fee = int(input(f"Enter {course}'s fee: "))
            except ValueError:
                print("Error: Please enter the correct value")
                continue
            block = input("Choose hostel block (B1-B6/G1-G6): ")
            try:
                room_no = int(input("Choose room(001-313): "))
            except ValueError:
                print("Error: Please enter a valid room number")
                continue
            try:
                query = "INSERT INTO students(reg_no, name, aadhar, dob, course, fees, hostel_block, room_no) VALUES(%s, %s, %s, %s, %s, %s, %s, %s);"
                values = (reg_no, name, aadhar, dob, course, fee, block, room_no)
                sqlcommand.execute(query, values)
                mydb.commit()
                sqlcommand.execute("SELECT * FROM students WHERE reg_no = %s;", (reg_no, ))
                result = sqlcommand.fetchall()
                print_record(sqlcommand, result)
                print("System: Student enrolled successfully")
                ch = input("Do you want to enroll more students(y/n)?: ").strip().lower()
                if(ch != 'y'):
                    break
            except mysql.Error as err:
                print(f"Error: {err}")
                mydb.rollback()
                continue
    finally:
        if mydb is not None and sqlcommand is not None:
            close_db_connection(mydb, sqlcommand)

def unenroll():
    mydb, sqlcommand = get_db_connection()
    try:
        while True:
            try:
                reg_no = int(input("Enter student's registration number to unenroll: "))
            except ValueError:
                print("Error: Please enter valid registration number")
                continue
            try:
                sqlcommand.execute("SELECT * FROM students WHERE reg_no = %s;", (reg_no, ))
                result = sqlcommand.fetchall()
                if not result:
                    print("Error: No records found")
                    continue
            except mysql.Error as err:
                print(f"Database Error: {err}")
                continue
            print_record(sqlcommand, result)
            ch = input("Are you sure you want to delete this entry(y/n): ").strip().lower()
            if(ch == 'y'):
                try:
                    sqlcommand.execute("DELETE FROM students WHERE reg_no = %s;", (reg_no, ))
                    mydb.commit()
                    print("System: Student unenrolled successfully")
                except mysql.Error as err:
                    mydb.rollback()
                    print(f"Database Error: {err}")
                    continue
            else:
                print("System: Record deletion aborted\n")
                continue
            ch2 = input("Do you want to delete more entries(y/n)?: ").strip().lower()
            if(ch2 != 'y'):
                break
    finally:
        if mydb is not None and sqlcommand is not None:
            close_db_connection(mydb, sqlcommand)

def update():
    mydb, sqlcommand = get_db_connection()
    try:
        while True: 
            try:
                reg_no = int(input("Enter the student's registration number: "))
            except ValueError:
                print("Error: Please enter valid registration number")
                continue
            try:
                sqlcommand.execute("SELECT * FROM students WHERE reg_no = %s;", (reg_no, ))
                result = sqlcommand.fetchall()
            except mysql.Error as err:
                print(f"Database Error: {err}")
                continue
            if not result:
                print("Error: No records with the given registration number found")
                continue
            else:
                print_record(sqlcommand, result)
                print("\nChoose a field to update")
                print("a. Name\nb. Aadhar Number\nc. DOB\nd. Course\ne. Fees\nf. Hostel Block\ng. Room Number\nh. Exit")
                ch = input("Choose an option(a-h): ").strip().lower()
                match ch:
                    case 'a':
                        new_name = input("Enter the new name: ")
                        try:
                            sqlcommand.execute("UPDATE students SET name = %s WHERE reg_no = %s;", (new_name, reg_no))
                        except mysql.Error as err:
                            print(f"Error: {err}")
                            mydb.rollback()
                            continue
                    
                    case 'b':
                        new_aadhar = input("Enter the new aadhar number: ")
                        try:
                            sqlcommand.execute("UPDATE students SET aadhar = %s WHERE reg_no = %s;", (new_aadhar, reg_no))
                        except mysql.Error as err:
                            print(f"Error: {err}")
                            mydb.rollback()
                            continue

                    case 'c':
                        new_dob = input("Enter new dob(yyyy-mm-dd): ")
                        try:
                            sqlcommand.execute("UPDATE students SET dob = %s WHERE reg_no = %s;", (new_dob, reg_no))
                        except mysql.Error as err:
                            print(f"Error: {err}")
                            mydb.rollback()
                            continue
                   
                    case 'd':
                        new_course = input("Enter the new course: ")
                        try:
                            sqlcommand.execute("UPDATE students SET course = %s WHERE reg_no = %s;", (new_course, reg_no))
                        except mysql.Error as err:
                            print(f"Error: {err}")
                            mydb.rollback()
                            continue
                        
                    case 'e':
                        try:
                            new_fee = int(input("Enter new fee: "))
                        except ValueError:
                           print("Error: Please enter a valid fee")
                           continue
                        try:
                            sqlcommand.execute("UPDATE students SET fees = %s WHERE reg_no = %s;", (new_fee, reg_no))
                        except mysql.Error as err:
                            print(f"Error: {err}")
                            mydb.rollback()
                            continue

                    case 'f':
                        new_hostel = input("Enter new hostel block(B1-B6/G1-G6): ")
                        try:
                            sqlcommand.execute("UPDATE students SET hostel_block = %s WHERE reg_no = %s;", (new_hostel, reg_no))
                        except mysql.Error as err:
                            print(f"Error: {err}")
                            mydb.rollback()
                            continue
                        
                    case 'g':
                        try:
                            new_room = int(input("Choose new room(001-313): "))
                        except ValueError:
                           print("Error: Please enter a valid room number")
                           continue
                        try:
                            sqlcommand.execute("UPDATE students SET room_no = %s WHERE reg_no = %s;", (new_room, reg_no))
                        except mysql.Error as err:
                            print(f"Error: {err}")
                            mydb.rollback()
                            continue
                    
                    case 'h':
                        print("System: Session terminated\n")
                        return

                    case _:
                       print("Error: Select a valid option")
                       continue
                mydb.commit()
                sqlcommand.execute("SELECT * FROM students WHERE reg_no = %s;", (reg_no, ))
                result = sqlcommand.fetchall()
                print_record(sqlcommand, result)
                print("System: Record Updated successfully")
                ch = input("Do you want to update more entries(y/n)?: ").strip().lower()
                if(ch != 'y'):
                    break
    except mysql.Error as err:
        print(f"Error: {err}")
        mydb.rollback()

    finally:
        if mydb is not None and sqlcommand is not None:
            close_db_connection(mydb, sqlcommand)

def search():
    mydb, sqlcommand = get_db_connection()
    try:
        while True:
            try:
                reg_no = int(input("Enter the registration number: "))
            except ValueError:
                print("Error: Invalid registration number entered")
                break
            try:
                sqlcommand.execute("SELECT * FROM students WHERE reg_no = %s;", (reg_no, ))
                result = sqlcommand.fetchall()
            except mysql.Error as err:
                print(f"Database Error: {err}")
                continue
            if not result:
                print(f"Error: No records found with registration number {reg_no}")
                break
            else:
                print_record(sqlcommand, result)
                ch = input("Do you want to search more entries(y/n)?: ").strip().lower()
                if(ch != 'y'):
                    break
    finally:
        if mydb is not None and sqlcommand is not None:
            close_db_connection(mydb, sqlcommand)

def menu():
    tablename = "students"
    while True:
        print("\n*** STUDENT MANAGEMENT SYSTEM ***")
        print("1. Enroll Student")
        print("2. Unenroll Student")
        print("3. Update Student Details")
        print("4. Search Student")
        print("5. Display All Students")
        print("6. Exit")
        try:
            ch = int (input("Choose an option(1-6): "))
        except ValueError:
            print("\nError: Please enter a valid value")
            break
        match ch:
            case 1:
                enroll()
            case 2:
                unenroll()
            case 3:
                update()
            case 4:
                search()
            case 5:
                print_table(tablename)
            case 6:
                print("System: Session terminated")
                break
            case _:
                print("Error: Please enter a valid value")
                break

if __name__ == "__main__":
    create_database()
    create_table()
    menu()