from config import DB_USER, DB_HOST, DB_PASSWORD
import mysql.connector as mysql
PK_MAP = {
    "departments": "department_code",
    "doctors": "doc_id",
    "patients": "pat_no",
    "rooms": "room_no",
    "appointments": "app_id",
    "medical_records": "record_id",
    "lab_tests": "test_id",
    "lab_bills": "bill_id",
    "inventory": "med_id",
    "pharmacy": "dispense_id",
}

def create_database():
    mydb = None
    sqlcommand = None
    try:
        mydb = mysql.connect(host = DB_HOST, user = DB_USER, password =  DB_PASSWORD)
        sqlcommand = mydb.cursor()
        sqlcommand.execute("CREATE DATABASE IF NOT EXISTS hospital;")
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
    mydb = mysql.connect(host = DB_HOST, user = DB_USER, password = DB_PASSWORD, database = "hospital")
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
        sqlcommand.execute("CREATE TABLE IF NOT EXISTS departments(department_code INT PRIMARY KEY, department_name VARCHAR(20), location VARCHAR(30));")
        sqlcommand.execute("CREATE TABLE IF NOT EXISTS doctors(doc_id INT PRIMARY KEY, doc_name VARCHAR(20), specialist VARCHAR(20), phone VARCHAR(12) NOT NULL, department_code INT, FOREIGN KEY(department_code) REFERENCES departments(department_code));")
        sqlcommand.execute("CREATE TABLE IF NOT EXISTS patients(pat_no INT PRIMARY KEY, name VARCHAR(20), aadhar VARCHAR(12) NOT NULL, dob DATE, gender ENUM('Male', 'Female', 'Other'), phone VARCHAR(12) NOT NULL, address VARCHAR(50), doc_id INT, FOREIGN KEY(doc_id) REFERENCES doctors(doc_id));")
        sqlcommand.execute("CREATE TABLE IF NOT EXISTS rooms(room_no INT PRIMARY KEY, room_capacity INT, room_type ENUM('General Ward', 'Maternity', 'ICU', 'Private'), status ENUM('occupied', 'vacant'), pat_no INT, FOREIGN KEY(pat_no) REFERENCES patients(pat_no));")
        sqlcommand.execute("CREATE TABLE IF NOT EXISTS appointments(app_id INT PRIMARY KEY, pat_no INT, doc_id INT, date DATE, time TIME, status ENUM('Completed', 'Pending', 'Cancelled') DEFAULT 'Pending', amount INT DEFAULT 500, payment_status ENUM('Paid', 'Pending'), FOREIGN KEY(pat_no) REFERENCES patients(pat_no), FOREIGN KEY(doc_id) REFERENCES doctors(doc_id));")
        sqlcommand.execute("CREATE TABLE IF NOT EXISTS medical_records(record_id INT PRIMARY KEY, pat_no INT, doc_id INT, app_id INT, diagnosis VARCHAR(30), prescription VARCHAR(40), FOREIGN KEY(pat_no) REFERENCES patients(pat_no), FOREIGN KEY(doc_id) REFERENCES doctors(doc_id), FOREIGN KEY(app_id) REFERENCES appointments(app_id));")
        sqlcommand.execute("CREATE TABLE IF NOT EXISTS lab_tests(test_id INT PRIMARY KEY, test_name VARCHAR(30), cost INT);")
        sqlcommand.execute("CREATE TABLE IF NOT EXISTS lab_bills(bill_id INT PRIMARY KEY, pat_no INT, test_id INT, cost INT, FOREIGN KEY(pat_no) REFERENCES patients(pat_no), FOREIGN KEY(test_id) REFERENCES lab_tests(test_id));")
        sqlcommand.execute("CREATE TABLE IF NOT EXISTS inventory(med_id INT PRIMARY KEY, med_name VARCHAR(20), stock INT NOT NULL DEFAULT 0 CHECK(stock >= 0), price DECIMAL(10, 2), type VARCHAR(20), expiry_date DATE);")
        sqlcommand.execute("CREATE TABLE IF NOT EXISTS pharmacy(dispense_id INT PRIMARY KEY, pat_no INT, med_id INT, quantity INT, cost DECIMAL(10, 2), amount DECIMAL(10, 2), Dispensed DATE, FOREIGN KEY(pat_no) REFERENCES patients(pat_no), FOREIGN KEY(med_id) REFERENCES inventory(med_id));")
        sqlcommand.execute("DROP TRIGGER IF EXISTS before_pharmacy_insert")
        sqlcommand.execute("""
        CREATE TRIGGER before_pharmacy_insert
        BEFORE INSERT ON pharmacy
        FOR EACH ROW
        BEGIN
            DECLARE available_stock INT;
            DECLARE unit_price DECIMAL(10, 2);
            SELECT stock, price
            INTO available_stock, unit_price
            FROM inventory
            WHERE med_id = NEW.med_id
            FOR UPDATE;
            IF available_stock IS NULL THEN
                SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'Error: Medicine ID does not exist in inventory';
            END IF;
            IF NEW.quantity > available_stock THEN
                SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'Error: Quantity exceeds available stock';
            END IF;
            SET NEW.cost = unit_price;
            SET NEW.amount = NEW.quantity * unit_price;
            UPDATE inventory
            SET stock = stock - NEW.quantity
            WHERE med_id = NEW.med_id;
        END
        """)
        sqlcommand.execute("DROP TRIGGER IF EXISTS after_pharmacy_delete")
        sqlcommand.execute("""
        CREATE TRIGGER after_pharmacy_delete
        AFTER DELETE ON pharmacy
        FOR EACH ROW
        BEGIN
            UPDATE inventory
            SET stock = stock + OLD.quantity
            WHERE med_id = OLD.med_id;
        END
        """)
        sqlcommand.execute("DROP TRIGGER IF EXISTS before_lab_bills_insert")
        sqlcommand.execute("""
        CREATE TRIGGER before_lab_bills_insert
        BEFORE INSERT ON lab_bills
        FOR EACH ROW
        BEGIN
            DECLARE test_cost INT;
            SELECT cost
            INTO test_cost
            FROM lab_tests
            WHERE test_id = NEW.test_id;
            IF test_cost IS NULL THEN
                SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'Error: Test ID does not exist in lab_tests';
            END IF;
            SET NEW.cost = test_cost;
        END
        """)
        sqlcommand.execute("DROP TRIGGER IF EXISTS before_lab_bills_update")
        sqlcommand.execute("""
        CREATE TRIGGER before_lab_bills_update
        BEFORE UPDATE ON lab_bills
        FOR EACH ROW
        BEGIN
            DECLARE test_cost INT;
            SELECT cost
            INTO test_cost
            FROM lab_tests
            WHERE test_id = NEW.test_id;
            IF test_cost IS NULL THEN
                SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'Error: Test ID does not exist in lab_tests';
            END IF;
            SET NEW.cost = test_cost;
        END
        """)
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

def menu():
    TABLE_MAP = {
        'a' : 'departments',
        'b' : 'doctors',
        'c' : 'patients',
        'd' : 'rooms',
        'e' : 'appointments',
        'f' : 'medical_records',
        'g' : 'lab_tests',
        'h' : 'lab_bills',
        'i' : 'inventory',
        'j' : 'pharmacy'
    }
    while True:
        print("\n*** Hospital Management System ***\n")
        print("a. Departments")
        print("b. Doctors")
        print("c. Patients")
        print("d. Rooms")
        print("e. Appointments")
        print("f. Medical Records")
        print("g. Lab Tests")
        print("h. Lab Bills")
        print("i. Inventory")
        print("j. Pharmacy")
        print("k. Exit")
        ch = input("Choose an option(a-k): ").strip().lower()
        if ch in TABLE_MAP:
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
            except ValueError:
                print("Error: Please enter a valid number.\n")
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

        elif (ch == 'k'):
            print("System: Session Terminated.\n")
            break
        else:
            print("Error: Invalid value entered\n")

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
    try:
        mydb, sqlcommand = get_db_connection()
        while True:
            match table_name:
                case "departments":
                    try:
                        id = int(input("Enter department id: "))
                    except ValueError:
                        print("Error: Please enter a valid number")
                        continue
                    name = input("Enter the department name: ")
                    loc = input("Enter the department location: ")
                    try:
                        query = "INSERT INTO  departments(department_code, department_name, location) VALUES(%s, %s, %s);"
                        values = (id, name, loc)
                        sqlcommand.execute(query, values)
                        mydb.commit()
                        sqlcommand.execute("SELECT * FROM departments WHERE department_code = %s;", (id,  ))
                        result = sqlcommand.fetchall()
                        print_record(sqlcommand, result)
                        print("System: Record added")
                    except mysql.Error as err:
                        mydb.rollback()
                        print(f"Error: {err}")
                        continue
                    ch = input("Do you want to add more entries(y/n)?: ").strip().lower()
                    if(ch != 'y'):
                        break
                case "doctors":
                    try:
                        id = int(input("Enter doctor id: "))
                    except ValueError:
                        print("Error: Please enter a valid number")
                        continue
                    name = input("Enter the doctor's name: ")
                    specialist = input("Enter  the doctor's specialization: ")
                    phone = input("Enter the doctor's phone number: ")
                    try:
                        de_id = int(input("Enter the department's id the doctor is associated with: "))
                    except ValueError:
                        print("Error: Please enter a valid department id")
                        continue
                    try:
                        query = "INSERT INTO doctors(doc_id, doc_name, specialist, phone, department_code) VALUES(%s, %s, %s, %s, %s);"
                        values = (id, name, specialist, phone, de_id)
                        sqlcommand.execute(query, values)
                        mydb.commit()
                        sqlcommand.execute("SELECT * FROM doctors WHERE doc_id = %s;", (id, ))
                        result = sqlcommand.fetchall()
                        print_record(sqlcommand, result)
                        print("System: Record added")
                    except mysql.Error as err:
                        mydb.rollback()
                        print(f"Error: {err}")
                        continue
                    ch = input("Do you want to add more entries(y/n)?: ").strip().lower()
                    if(ch != 'y'):
                        break
                case "patients":
                    try:
                        id = int(input("Enter the patient's id: "))
                    except ValueError:
                        print("Error: Please enter a valid patient id")
                        continue
                    name = input("Enter the patient's name: ")
                    aadhar = input("Enter the patient's aadhar: ")
                    phone = input("Enter the patient's phone number: ")
                    dob = input("Enter the patient's dob(yyyy-mm-dd)): ")
                    gender = input("Enter the patient's gender(Male/Female/Other): ")
                    address = input("Enter the patient's address: ")
                    try:
                        doc_id = int(input("Enter the doctor's id the patient is associated with: "))
                    except ValueError:
                        print("Error: Please enter a valid doctor's id")
                        continue
                    try:
                        query = "INSERT INTO patients(pat_no, name, aadhar, dob, gender, phone, address, doc_id) VALUES(%s, %s, %s, %s, %s, %s, %s, %s);"
                        values  = (id, name, aadhar, dob, gender, phone, address, doc_id)
                        sqlcommand.execute(query, values)
                        mydb.commit()
                        sqlcommand.execute("SELECT * FROM patients WHERE pat_no = %s;", (id, ))
                        result = sqlcommand.fetchall()
                        print_record(sqlcommand, result)
                        print("System: Record added")
                    except mysql.Error as err:
                        mydb.rollback()
                        print(f"Error: {err}")
                        continue
                    ch = input("Do you want to add more entries(y/n)?: ").strip().lower()
                    if(ch != 'y'):
                        break
                case "rooms":
                    try:
                        no = int(input("Enter the room number: "))
                    except ValueError:
                        print("Error: Please enter a valid room number")
                        continue
                    try:
                        capacity = int(input("Enter the room's capacity: "))
                    except ValueError:
                        print("Error: Please enter a valid number")
                        continue
                    type = input("Enter the room type(General Ward/Private/ICU/Maternity): ")
                    status = input("Enter status(occupied/vacant): ")
                    try:
                        pat_no = int(input("Enter patient number: "))
                    except ValueError:
                        print("Error: Please enter a valid patient's number")
                        continue
                    try:
                        query = "INSERT INTO rooms(room_no, room_capacity, room_type, status, pat_no) VALUES(%s, %s, %s, %s, %s);"
                        values = (no, capacity, type, status, pat_no)
                        sqlcommand.execute(query, values)
                        mydb.commit()
                        sqlcommand.execute("SELECT * FROM rooms WHERE  room_no = %s;", (no, ))
                        result = sqlcommand.fetchall()
                        print_record(sqlcommand, result)
                        print("System: Record added")
                    except mysql.Error as err:
                        mydb.rollback()
                        print(f"Error: {err}")
                        continue
                    ch = input("Do you want to add more entries(y/n)?: ").strip().lower()
                    if(ch != 'y'):
                        break
                case "appointments":
                    try:
                        id = int(input("Enter appointment id: "))
                    except ValueError:
                        print("Error: Please enter a valid appointment id")
                        continue
                    try:
                        pat_no = int(input("Enter the patient no: "))
                    except ValueError:
                        print("Error: Please enter valid patient number")
                        continue
                    try:
                        doc_id = int(input("Enter doctor id: "))
                    except ValueError:
                        print("Error: Please enter valid doctor id")
                        continue
                    date = input("Enter date(yyyy-mm-dd): ")
                    time = input("Enter time(hh-mm-ss): ")
                    status = input("Enter status(Completed, Pending, Cancelled): ")
                    try:
                        amount  = int(input("Enter appointment charges: "))
                    except ValueError:
                        print("Error: Please enter valid charges")
                        continue
                    payment_status = input("Enter payment status(Paid/Pending): ")
                    try:
                        query = "INSERT INTO appointments(app_id, pat_no, doc_id, date, time,  status, amount, payment_status) VALUES(%s, %s, %s, %s, %s, %s, %s, %s);"
                        values = (id, pat_no, doc_id, date, time, status, amount, payment_status)
                        sqlcommand.execute(query, values)
                        mydb.commit()
                        sqlcommand.execute("SELECT * FROM appointments WHERE  app_id = %s;", (id, ))
                        result = sqlcommand.fetchall()
                        print_record(sqlcommand, result)
                        print("System: Record added")
                    except mysql.Error as err:
                        mydb.rollback()
                        print(f"Error: {err}")
                        continue
                    ch = input("Do you want to add more entries(y/n)?: ").strip().lower()
                    if(ch != 'y'):
                        break
                case "medical_records":
                    try:
                        id = int(input("Enter the record id: "))
                    except ValueError:
                        print("Error: Please enter a valid record id")
                        continue
                    try:
                        pat_no = int(input("Enter the patient's no: "))
                    except ValueError:
                        print("Error: Please enter a valid patient number")
                        continue
                    try:
                        doc_id = int(input("Enter the doctor id: "))
                    except ValueError:
                        print("Error: Please enter a valid doctor id")
                        continue
                    try:
                        app_id = int(input("Enter the appointment id: "))
                    except  ValueError:
                        print("Error: Please enter a valid appointment id")
                        continue
                    diagnosis  = input("Enter the diagnosis:  ")
                    pres = input("Enter the prescription: ")
                    try:
                        query = "INSERT INTO medical_records(record_id, pat_no, doc_id, app_id, diagnosis, prescription) VALUES(%s, %s, %s, %s, %s, %s);"
                        values = (id, pat_no, doc_id, app_id, diagnosis,  pres)
                        sqlcommand.execute(query, values)
                        mydb.commit()
                        sqlcommand.execute("SELECT * FROM medical_records WHERE  record_id = %s;", (id, ))
                        result = sqlcommand.fetchall()
                        print_record(sqlcommand, result)
                        print("System: Record added")
                    except mysql.Error as err:
                        mydb.rollback()
                        print(f"Error: {err}")
                        continue
                    ch = input("Do you want to add more entries(y/n)?: ").strip().lower()
                    if(ch != 'y'):
                        break
                case "lab_tests":
                    try:
                        id = int(input("Enter test id: "))
                    except ValueError:
                        print("Error: Please enter a valid test id")
                        continue
                    name = input("Enter the test name: ")
                    try:
                        cost = int(input("Enter the test cost: "))
                    except ValueError:
                        print("Error: Please enter a valid cost")
                        continue
                    try:
                        query = "INSERT INTO  lab_tests(test_id, test_name, cost) VALUES(%s, %s, %s);"
                        values = (id, name, cost)
                        sqlcommand.execute(query, values)
                        mydb.commit()
                        sqlcommand.execute("SELECT * FROM lab_tests WHERE  test_id = %s;", (id, ))
                        result = sqlcommand.fetchall()
                        print_record(sqlcommand, result)
                        print("System: Record added")
                    except mysql.Error as err:
                        mydb.rollback()
                        print(f"Error: {err}")
                        continue
                    ch = input("Do you want to add more entries(y/n)?: ").strip().lower()
                    if(ch != 'y'):
                        break
                case "lab_bills":
                    try:
                        id = int(input("Enter bill id: "))
                        pat_no = int(input("Enter patient number: "))
                        test_id = int(input("Enter test id: "))
                    except ValueError:
                        print("Error: Please enter a valid number")
                        continue
                    try:
                        query = "INSERT INTO lab_bills(bill_id, pat_no, test_id, cost) VALUES(%s, %s, %s, %s);"
                        values = (id, pat_no, test_id, 0)
                        sqlcommand.execute(query, values)
                        mydb.commit()
                        sqlcommand.execute("SELECT * FROM lab_bills WHERE  bill_id = %s;", (id, ))
                        result = sqlcommand.fetchall()
                        print_record(sqlcommand, result)
                        print("System: Record added")
                        ch = input("Do you want to add more entries(y/n)?: ").strip().lower()
                    except mysql.Error as err:
                        mydb.rollback()
                        print(f"Error: {err}")
                        continue
                    if(ch != 'y'):
                        break
                case "inventory":
                    try:
                        id = int(input("Enter the medicine id: "))
                        stock = int(input("Enter the stock: "))
                        price = int(input("Enter the price: "))
                    except ValueError:
                        print("Error: Please enter a valid number")
                        continue
                    name = input("Enter the medicine name: ")
                    expiry_date = input("Enter the expiry date(yyyy-mm-dd): ")
                    type = input("Enter the medicine type(Allopathic/Homeopathic/Unani/Ayurvedic): ")
                    try:
                        query = "INSERT INTO inventory(med_id, med_name, stock, price, type, expiry_date) VALUES(%s, %s, %s, %s, %s, %s);"
                        values = (id, name, stock, price, type, expiry_date)
                        sqlcommand.execute(query, values)
                        mydb.commit()
                        sqlcommand.execute("SELECT * FROM inventory WHERE  med_id = %s;", (id, ))
                        result = sqlcommand.fetchall()
                        print_record(sqlcommand, result)
                        print("System: Record added")
                    except mysql.Error as err:
                        mydb.rollback()
                        print(f"Error: {err}")
                        continue
                    ch = input("Do you want to add more entries(y/n)?: ").strip().lower()
                    if(ch != 'y'):
                        break
                case "pharmacy":
                    try:
                        id = int(input("Enter the dispense id: "))
                        pat_no = int(input("Enter the patient number: "))
                        med_id = int(input("Enter the medicine id: "))
                        quantity = int(input("Enter the quantity: "))
                    except ValueError:
                        print("Error: Please enter a valid number")
                        continue
                    dispensed = input("Enter the dispensed date(yyyy-mm-dd): ")
                    try:
                        query = "INSERT INTO pharmacy(dispense_id, pat_no, med_id, quantity, cost, amount, Dispensed) VALUES(%s, %s, %s, %s, %s, %s, %s);"
                        values = (id, pat_no, med_id, quantity, 0, 0, dispensed)
                        sqlcommand.execute(query, values)
                        mydb.commit()
                        sqlcommand.execute("SELECT * FROM pharmacy WHERE  dispense_id = %s;", (id, ))
                        result = sqlcommand.fetchall()
                        print_record(sqlcommand, result)
                        print("System: Record added")
                    except mysql.Error as err:
                        mydb.rollback()
                        print(f"Error: {err}")
                        continue
                    ch = input("Do you want to add more entries(y/n)?: ").strip().lower()
                    if(ch != 'y'):
                        break
                case _:
                    print("Error: Invalid table name")
                    break
    finally:
        if mydb is not None and sqlcommand is not None:
            close_db_connection(mydb,  sqlcommand)
        elif mydb is not None:
            mydb.close()

def search_data(table_name):
    pk_col = PK_MAP.get(table_name)
    if not pk_col:
        print("Error: Invalid table name")
        return
    mydb = None
    sqlcommand = None
    try:
        mydb, sqlcommand = get_db_connection()
        while True:
            try:
                pk_val = int(input(f"Enter {pk_col} to search: "))
            except ValueError:
                print("Error: Please enter a valid numeric ID.")
                continue
            try:
                sqlcommand.execute(f"SELECT * FROM {table_name} WHERE {pk_col} = %s;", (pk_val,))
                result = sqlcommand.fetchall()
            except mysql.Error as err:
                mydb.rollback()
                print(f"Error: {err}")
                continue
            if result:
                print_record(sqlcommand, result)
            else:
                print("System: No matching record found.")

            if input("Do you want to search again(y/n)?: ").strip().lower() != 'y':
                break
    finally:
        if mydb is not None and sqlcommand is not None:
            close_db_connection(mydb, sqlcommand)
        elif mydb is not None:
            mydb.close()

def delete_data(table_name):
    pk_col = PK_MAP.get(table_name)
    if not pk_col:
        print("Error: Invalid table name")
        return
    mydb = None
    sqlcommand = None
    try:
        mydb, sqlcommand = get_db_connection()
        while True:
            try:
                pk_val = int(input(f"Enter {pk_col} to delete: "))
            except ValueError:
                print("Error: Please enter a valid numeric ID.")
                continue
            try:
                sqlcommand.execute(f"DELETE FROM {table_name} WHERE {pk_col} = %s;", (pk_val,))
                mydb.commit()
                if sqlcommand.rowcount > 0:
                    print("System: Record deleted.")
                else:
                    print("System: No matching record found.")
            except mysql.Error as err:
                mydb.rollback()
                print(f"Database Error: {err}")
                continue
            if input("Do you want to delete another record(y/n)?: ").strip().lower() != 'y':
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

def update_data(table_name):
    print("\n*** RECORD UPDATION MENU ***")
    mydb = None
    sqlcommand = None
    try:
        mydb, sqlcommand = get_db_connection()
        while True:
         match table_name:
            case "departments":
                try:
                    dept_code = int(input("Enter the department code: "))
                except ValueError:
                    print("Error: Please enter a valid number.\n")
                    continue
                try:
                    sqlcommand.execute("SELECT * FROM departments WHERE department_code = %s;", (dept_code,))
                    result = sqlcommand.fetchall()
                except mysql.Error as err:
                    mydb.rollback()
                    print(f"Error: {err}")
                    continue
                if not result:
                    print("Error: Record not found.\n")
                    break
                print_record(sqlcommand, result)
                print("\nChoose a field to update:")
                print("a. Department Name")
                print("b. Location")
                print("c. Exit")
                ch = input("Select an option(a-c): ").strip().lower()
                try:
                    if ch == 'a':
                        new_name = input("Enter the new department name: ")
                        sqlcommand.execute("UPDATE departments SET department_name = %s WHERE department_code = %s;", (new_name, dept_code))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'b':
                        new_loc = input("Enter the new location: ")
                        sqlcommand.execute("UPDATE departments SET location = %s WHERE department_code = %s;", (new_loc, dept_code))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'c':
                        return
                    else:
                        print("Error: Invalid value entered\n")
                except mysql.Error as err:
                    mydb.rollback()
                    print(f"Database Error: {err}\n")

            case "doctors":
                try:
                    doc_id = int(input("Enter the doctor id: "))
                except ValueError:
                    print("Error: Please enter a valid number.\n")
                    continue
                try:
                    sqlcommand.execute("SELECT * FROM doctors WHERE doc_id = %s;", (doc_id,))
                    result = sqlcommand.fetchall()
                except mysql.Error as err:
                    mydb.rollback()
                    print(f"Error: {err}")
                    continue
                if not result:
                    print("Error: Record not found.\n")
                    break
                print_record(sqlcommand, result)
                print("\nChoose a field to update:")
                print("a. Doctor Name")
                print("b. Specialist")
                print("c. Phone")
                print("d. Department Code")
                print("e. Exit")
                ch = input("Select an option(a-e): ").strip().lower()
                try:
                    if ch == 'a':
                        new_name = input("Enter the new doctor name: ")
                        sqlcommand.execute("UPDATE doctors SET doc_name = %s WHERE doc_id = %s;", (new_name, doc_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'b':
                        new_spec = input("Enter the new specialization: ")
                        sqlcommand.execute("UPDATE doctors SET specialist = %s WHERE doc_id = %s;", (new_spec, doc_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'c':
                        new_phone = input("Enter the new phone number: ")
                        sqlcommand.execute("UPDATE doctors SET phone = %s WHERE doc_id = %s;", (new_phone, doc_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'd':
                        new_dept = int(input("Enter the new department code: "))
                        sqlcommand.execute("UPDATE doctors SET department_code = %s WHERE doc_id = %s;", (new_dept, doc_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'e':
                       return
                    else:
                        print("Error: Invalid value entered\n")
                except (ValueError, mysql.Error) as err:
                    mydb.rollback()
                    print(f"Error: {err}\n")

            case "patients":
                try:
                    pat_no = int(input("Enter the patient number: "))
                except ValueError:
                    print("Error: Please enter a valid number.\n")
                    continue
                try:
                    sqlcommand.execute("SELECT * FROM patients WHERE pat_no = %s;", (pat_no,))
                    result = sqlcommand.fetchall()
                except mysql.Error as err:
                    mydb.rollback()
                    print(f"Error: {err}")
                    continue
                if not result:
                    print("Error: Record not found.\n")
                    break
                print_record(sqlcommand, result)
                print("\nChoose a field to update:")
                print("a. Name")
                print("b. ID Number")
                print("c. Date of Birth (YYYY-MM-DD)")
                print("d. Gender (Male/Female/Other)")
                print("e. Phone")
                print("f. Address")
                print("g. Doctor ID")
                print("h. Exit")
                ch = input("Select an option(a-h): ").strip().lower()
                try:
                    if ch == 'a':
                        new_name = input("Enter the new patient name: ")
                        sqlcommand.execute("UPDATE patients SET name = %s WHERE pat_no = %s;", (new_name, pat_no))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'b':
                        new_id_no = input("Enter the new ID number: ")
                        sqlcommand.execute("UPDATE patients SET aadhar = %s WHERE pat_no = %s;", (new_id_no, pat_no))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'c':
                        new_dob = input("Enter the new DOB (YYYY-MM-DD): ")
                        sqlcommand.execute("UPDATE patients SET dob = %s WHERE pat_no = %s;", (new_dob, pat_no))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'd':
                        new_gender = input("Enter the new gender (Male/Female/Other): ")
                        sqlcommand.execute("UPDATE patients SET gender = %s WHERE pat_no = %s;", (new_gender, pat_no))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'e':
                        new_phone = input("Enter the new phone number: ")
                        sqlcommand.execute("UPDATE patients SET phone = %s WHERE pat_no = %s;", (new_phone, pat_no))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'f':
                        new_addr = input("Enter the new address: ")
                        sqlcommand.execute("UPDATE patients SET address = %s WHERE pat_no = %s;", (new_addr, pat_no))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'g':
                        new_doc = int(input("Enter the new doctor id: "))
                        sqlcommand.execute("UPDATE patients SET doc_id = %s WHERE pat_no = %s;", (new_doc, pat_no))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'h':
                        return
                    else:
                        print("Error: Invalid value entered\n")
                except (ValueError, mysql.Error) as err:
                    mydb.rollback()
                    print(f"Error: {err}\n")

            case "rooms":
                try:
                    room_no = int(input("Enter the room number: "))
                except ValueError:
                    print("Error: Please enter a valid number.\n")
                    continue
                try:
                    sqlcommand.execute("SELECT * FROM rooms WHERE room_no = %s;", (room_no,))
                    result = sqlcommand.fetchall()
                except mysql.Error as err:
                    mydb.rollback()
                    print(f"Error: {err}")
                    continue
                if not result:
                    print("Error: Record not found.\n")
                    break
                print_record(sqlcommand, result)
                print("\nChoose a field to update:")
                print("a. Room Capacity")
                print("b. Room Type (General Ward/Maternity/ICU/Private)")
                print("c. Status (occupied/vacant)")
                print("d. Patient Number")
                print("e. Exit")
                ch = input("Select an option(a-e): ").strip().lower()
                try:
                    if ch == 'a':
                        new_cap = int(input("Enter the new room capacity: "))
                        sqlcommand.execute("UPDATE rooms SET room_capacity = %s WHERE room_no = %s;", (new_cap, room_no))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'b':
                        new_type = input("Enter the new room type: ")
                        sqlcommand.execute("UPDATE rooms SET room_type = %s WHERE room_no = %s;", (new_type, room_no))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'c':
                        new_status = input("Enter the new status (occupied/vacant): ").strip().lower()
                        if new_status == "vacant":
                            sqlcommand.execute("UPDATE rooms SET status = %s, pat_no = NULL WHERE room_no = %s;", (new_status, room_no))
                        else:
                            sqlcommand.execute("UPDATE rooms SET status = %s WHERE room_no = %s;", (new_status, room_no))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'd':
                        raw_pat = input("Enter the new patient number (or 'none' to clear): ").strip().lower()
                        new_pat = None if raw_pat in ("none", "null", "") else int(raw_pat)
                        sqlcommand.execute("UPDATE rooms SET pat_no = %s WHERE room_no = %s;", (new_pat, room_no))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'e':
                        return
                    else:
                        print("Error: Invalid value entered\n")
                except (ValueError, mysql.Error) as err:
                    mydb.rollback()
                    print(f"Error: {err}\n")

            case "appointments":
                try:
                    app_id = int(input("Enter the appointment id: "))
                except ValueError:
                    print("Error: Please enter a valid number.\n")
                    continue
                try:
                    sqlcommand.execute("SELECT * FROM appointments WHERE app_id = %s;", (app_id,))
                    result = sqlcommand.fetchall()
                except mysql.Error as err:
                    mydb.rollback()
                    print(f"Error: {err}")
                    continue
                if not result:
                    print("Error: Record not found.\n")
                    break
                print_record(sqlcommand, result)
                print("\nChoose a field to update:")
                print("a. Patient Number")
                print("b. Doctor ID")
                print("c. Date (YYYY-MM-DD)")
                print("d. Time (HH:MM:SS)")
                print("e. Status (Completed/Pending/Cancelled)")
                print("f. Amount")
                print("g. Payment Status (Paid/Pending)")
                print("h. Exit")
                ch = input("Select an option(a-h): ").strip().lower()
                try:
                    if ch == 'a':
                        new_pat = int(input("Enter the new patient number: "))
                        sqlcommand.execute("UPDATE appointments SET pat_no = %s WHERE app_id = %s;", (new_pat, app_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'b':
                        new_doc = int(input("Enter the new doctor id: "))
                        sqlcommand.execute("UPDATE appointments SET doc_id = %s WHERE app_id = %s;", (new_doc, app_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'c':
                        new_date = input("Enter the new date (YYYY-MM-DD): ")
                        sqlcommand.execute("UPDATE appointments SET date = %s WHERE app_id = %s;", (new_date, app_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'd':
                        new_time = input("Enter the new time (HH:MM:SS): ")
                        sqlcommand.execute("UPDATE appointments SET time = %s WHERE app_id = %s;", (new_time, app_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'e':
                        new_status = input("Enter the new status (Completed/Pending/Cancelled): ")
                        sqlcommand.execute("UPDATE appointments SET status = %s WHERE app_id = %s;", (new_status, app_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'f':
                        new_amt = int(input("Enter the new amount: "))
                        sqlcommand.execute("UPDATE appointments SET amount = %s WHERE app_id = %s;", (new_amt, app_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'g':
                        new_pay = input("Enter the new payment status (Paid/Pending): ")
                        sqlcommand.execute("UPDATE appointments SET payment_status = %s WHERE app_id = %s;", (new_pay, app_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'h':
                        return
                    else:
                        print("Error: Invalid value entered\n")
                except (ValueError, mysql.Error) as err:
                    mydb.rollback()
                    print(f"Error: {err}\n")

            case "medical_records":
                try:
                    rec_id = int(input("Enter the record id: "))
                except ValueError:
                    print("Error: Please enter a valid number.\n")
                    continue
                try:
                    sqlcommand.execute("SELECT * FROM medical_records WHERE record_id = %s;", (rec_id,))
                    result = sqlcommand.fetchall()
                except mysql.Error as err:
                    mydb.rollback()
                    print(f"Error: {err}")
                    continue
                if not result:
                    print("Error: Record not found.\n")
                    break
                print_record(sqlcommand, result)
                print("\nChoose a field to update:")
                print("a. Patient Number")
                print("b. Doctor ID")
                print("c. Appointment ID")
                print("d. Diagnosis")
                print("e. Prescription")
                print("f. Exit")
                ch = input("Select an option(a-f): ").strip().lower()
                try:
                    if ch == 'a':
                        new_pat = int(input("Enter the new patient number: "))
                        sqlcommand.execute("UPDATE medical_records SET pat_no = %s WHERE record_id = %s;", (new_pat, rec_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'b':
                        new_doc = int(input("Enter the new doctor id: "))
                        sqlcommand.execute("UPDATE medical_records SET doc_id = %s WHERE record_id = %s;", (new_doc, rec_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'c':
                        new_app = int(input("Enter the new appointment id: "))
                        sqlcommand.execute("UPDATE medical_records SET app_id = %s WHERE record_id = %s;", (new_app, rec_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'd':
                        new_diag = input("Enter the new diagnosis: ")
                        sqlcommand.execute("UPDATE medical_records SET diagnosis = %s WHERE record_id = %s;", (new_diag, rec_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'e':
                        new_pres = input("Enter the new prescription: ")
                        sqlcommand.execute("UPDATE medical_records SET prescription = %s WHERE record_id = %s;", (new_pres, rec_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'f':
                        return
                    else:
                        print("Error: Invalid value entered\n")
                except (ValueError, mysql.Error) as err:
                    mydb.rollback()
                    print(f"Error: {err}\n")

            case "lab_tests":
                try:
                    test_id = int(input("Enter the test id: "))
                except ValueError:
                    print("Error: Please enter a valid number.\n")
                    continue
                try:
                    sqlcommand.execute("SELECT * FROM lab_tests WHERE test_id = %s;", (test_id,))
                    result = sqlcommand.fetchall()
                except mysql.Error as err:
                    mydb.rollback()
                    print(f"Error: {err}")
                    continue
                if not result:
                    print("Error: Record not found.\n")
                    break
                print_record(sqlcommand, result)
                print("\nChoose a field to update:")
                print("a. Test Name")
                print("b. Cost")
                print("c. Exit")
                ch = input("Select an option(a-c): ").strip().lower()
                try:
                    if ch == 'a':
                        new_name = input("Enter the new test name: ")
                        sqlcommand.execute("UPDATE lab_tests SET test_name = %s WHERE test_id = %s;", (new_name, test_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'b':
                        new_cost = int(input("Enter the new cost: "))
                        sqlcommand.execute("UPDATE lab_tests SET cost = %s WHERE test_id = %s;", (new_cost, test_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'c':
                        return
                    else:
                        print("Error: Invalid value entered\n")
                except (ValueError, mysql.Error) as err:
                    mydb.rollback()
                    print(f"Error: {err}\n")

            case "lab_bills":
                try:
                    bill_id = int(input("Enter the bill id: "))
                except ValueError:
                    print("Error: Please enter a valid number.\n")
                    continue
                try:
                    sqlcommand.execute("SELECT * FROM lab_bills WHERE bill_id = %s;", (bill_id,))
                    result = sqlcommand.fetchall()
                except mysql.Error as err:
                    mydb.rollback()
                    print(f"Error: {err}")
                    continue
                if not result:
                    print("Error: Record not found.\n")
                    break
                print_record(sqlcommand, result)
                print("\nChoose a field to update:")
                print("a. Patient Number")
                print("b. Test ID (auto-updates cost)")
                print("c. Exit")
                ch = input("Select an option(a-c): ").strip().lower()
                try:
                    if ch == 'a':
                        new_pat = int(input("Enter the new patient number: "))
                        sqlcommand.execute("UPDATE lab_bills SET pat_no = %s WHERE bill_id = %s;", (new_pat, bill_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'b':
                        new_test = int(input("Enter the new test id: "))
                        sqlcommand.execute("UPDATE lab_bills SET test_id = %s WHERE bill_id = %s;", (new_test, bill_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'c':
                       return
                    else:
                        print("Error: Invalid value entered\n")
                except (ValueError, mysql.Error) as err:
                    mydb.rollback()
                    print(f"Error: {err}\n")

            case "inventory":
                try:
                    med_id = int(input("Enter the medicine id: "))
                except ValueError:
                    print("Error: Please enter a valid number.\n")
                    continue
                try:
                    sqlcommand.execute("SELECT * FROM inventory WHERE med_id = %s;", (med_id,))
                    result = sqlcommand.fetchall()
                except mysql.Error as err:
                    mydb.rollback()
                    print(f"Error: {err}")
                    continue
                if not result:
                    print("Error: Record not found.\n")
                    break
                print_record(sqlcommand, result)
                print("\nChoose a field to update:")
                print("a. Medicine Name")
                print("b. Stock")
                print("c. Price")
                print("d. Type")
                print("e. Expiry Date (YYYY-MM-DD)")
                print("f. Exit")
                ch = input("Select an option(a-f): ").strip().lower()
                try:
                    if ch == 'a':
                        new_name = input("Enter the new medicine name: ")
                        sqlcommand.execute("UPDATE inventory SET med_name = %s WHERE med_id = %s;", (new_name, med_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'b':
                        new_stock = int(input("Enter the new stock: "))
                        sqlcommand.execute("UPDATE inventory SET stock = %s WHERE med_id = %s;", (new_stock, med_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'c':
                        new_price = float(input("Enter the new price: "))
                        sqlcommand.execute("UPDATE inventory SET price = %s WHERE med_id = %s;", (new_price, med_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'd':
                        new_type = input("Enter the new medicine type: ")
                        sqlcommand.execute("UPDATE inventory SET type = %s WHERE med_id = %s;", (new_type, med_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'e':
                        new_exp = input("Enter the new expiry date (YYYY-MM-DD): ")
                        sqlcommand.execute("UPDATE inventory SET expiry_date = %s WHERE med_id = %s;", (new_exp, med_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'f':
                        return
                    else:
                        print("Error: Invalid value entered\n")
                except (ValueError, mysql.Error) as err:
                    mydb.rollback()
                    print(f"Error: {err}\n")

            case "pharmacy":
                try:
                    dispense_id = int(input("Enter the dispense id: "))
                except ValueError:
                    print("Error: Please enter a valid number.\n")
                    continue
                try:
                    sqlcommand.execute("SELECT * FROM pharmacy WHERE dispense_id = %s;", (dispense_id,))
                    result = sqlcommand.fetchall()
                except mysql.Error as err:
                    mydb.rollback()
                    print(f"Error: {err}")
                    continue
                if not result:
                    print("Error: Record not found.\n")
                    break
                print_record(sqlcommand, result)
                print("\nChoose a field to update:")
                print("a. Patient Number")
                print("b. Medicine ID")
                print("c. Quantity")
                print("d. Dispensed Date (YYYY-MM-DD)")
                print("e. Exit")
                ch = input("Select an option(a-e): ").strip().lower()
                try:
                    if ch == 'a':
                        new_pat = int(input("Enter the new patient number: "))
                        sqlcommand.execute("UPDATE pharmacy SET pat_no = %s WHERE dispense_id = %s;", (new_pat, dispense_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'b':
                        new_med = int(input("Enter the new medicine id: "))
                        sqlcommand.execute("UPDATE pharmacy SET med_id = %s WHERE dispense_id = %s;", (new_med, dispense_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'c':
                        new_qty = int(input("Enter the new quantity: "))
                        sqlcommand.execute("UPDATE pharmacy SET quantity = %s WHERE dispense_id = %s;", (new_qty, dispense_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'd':
                        new_disp = input("Enter the new dispensed date (YYYY-MM-DD): ")
                        sqlcommand.execute("UPDATE pharmacy SET Dispensed = %s WHERE dispense_id = %s;", (new_disp, dispense_id))
                        mydb.commit()
                        print("System: Record Updated\n")
                    elif ch == 'e':
                        return
                    else:
                        print("Error: Invalid value entered\n")
                except (ValueError, mysql.Error) as err:
                    mydb.rollback()
                    print(f"Error: {err}\n")
            case _:
                print("Error: Invalid table name\n")
                break
         ch2 = input("Do you want to update more entries(y/n)?: ").strip().lower()
         if ch2 != 'y':
          break
   
    finally:
        if mydb is not None and sqlcommand is not None:
            close_db_connection(mydb, sqlcommand)
        elif mydb is not None:
            mydb.close()

if __name__ == "__main__":
    create_database()
    create_tables()
    menu()