# Python-SQL Playground

#### Developer: Mohammed Fahad Shamsi
#### GitHub: Olive-19
#### Year: 2025

---

Welcome to my personal collection of Python-SQL Projects! This repository houses Tier-2 client-server architecture based 
Python application programs backed by relational database (MySQL) via mysql-connector-python, built to implement CRUD operations, SQL queries, and Python back-end logic that I built in my first-year of college to strengthen my knowledge in Python and relational database management systems.

---

## Project Directory & Overview

### 1) Bank Management System

* **Source File:** BankManagementSystem.py and config.py

A Tier-2 architecture based banking application program implementing account creation, deposits, withdrawals, balance checks, account updates/closure, and simple-interest loan management across two relational tables (account and loan) linked by a foreign key. It automatically creates and connects to the required database and tables.

---

### 2) Inventory Management System

* **Source File:** InventoryManagementSystem.py and config.py

A Tier-2 architecture based inventory application program implementing add, update, search, delete, and formatted table 
display operations across five relational tables (suppliers, products, customers, users, and transactions) with primary 
and foreign key constraints. It automatically creates and connects to the required database and tables.

---

### 3) Hospital Management System

* **Source File:** HospitalManagementSystem.py and config.py

A Tier-2 architecture based hospital management application implementing full CRUD operations (add, update, search, delete, and formatted table display) across ten relational tables (departments, doctors, patients, rooms, appointments, medical_records, lab_tests, lab_bills, inventory, and pharmacy) with primary and foreign key constraints, ENUM/CHECK rules, transaction rollbacks, and MySQL triggers for automated pharmacy stock updates and lab bill pricing.

---

### 4) Library Management System

* **Source File:** LibraryManagementSystem.py and config.py

A Tier-2 architecture based library management application built with Python and MySQL, implementing full CRUD operations across two relational tables (books and transactions) with primary and foreign key constraints, NOT NULL and DEFAULT rules, parameterized queries, transaction rollbacks, safe connection cleanup, and bordered console table formatting(ASCII-formatting).

---

### 5) Student Management System
* **Source File:** StudentManagementSystem.py and config.py

A Tier-2 architecture-based student and hostel management console application built with Python and MySQL, implementing full CRUD operations over the students table in the college database.

---


## Getting Started
To run these projects, you will need 
1) Python 3.x installed on your system
2) A running MySQL Server instance
3) mysql-connector-python package (run pip install mysql-connector-python in your terminal)
4) Defining DB_PASSWORD in config.py

## Usage
1) Configure Your Database Credentials

2) Create a config.py file with your local MySQL root password, username and host:
DB_USER = "your_mysql_username"

3) To Run the Project Script, navigate to the directory and run the desired Python script:
Example: python hello.py or python app.py


Feel free to fork the repository, add your own ridiculous features, or drop a star if you enjoyed the humour.
If you find a bug... Well, it's not a bug Comrade, it's a scheduled feature.

---
