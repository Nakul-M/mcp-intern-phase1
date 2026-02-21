
import pymysql

DB_CONFIG = {
    "host": "10.143.89.228",   # <-- Replace with your VM IP
    "user": "hr_user",
    "password": "Password@123",
    "database": "hr_db",
    "port": 3306,
    "cursorclass": pymysql.cursors.DictCursor
}

def seed_database():
    conn = pymysql.connect(**DB_CONFIG)
    cursor = conn.cursor()

    # ---------------------------------
    # Create Tables
    # ---------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) UNIQUE,
            role VARCHAR(100),
            status VARCHAR(50),
            manager_id INT,
            leave_balance INT,
            FOREIGN KEY (manager_id) REFERENCES employees(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS policies (
            id INT AUTO_INCREMENT PRIMARY KEY,
            policy_name VARCHAR(100) UNIQUE,
            description TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS departments (
            department VARCHAR(100) PRIMARY KEY,
            contact_name VARCHAR(100),
            email VARCHAR(100)
        )
    """)

    conn.commit()

    # ---------------------------------
    # Clear Old Data
    # ---------------------------------
    cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
    cursor.execute("DELETE FROM employees")
    cursor.execute("DELETE FROM policies")
    cursor.execute("DELETE FROM departments")
    cursor.execute("SET FOREIGN_KEY_CHECKS = 1")

    conn.commit()

    # ---------------------------------
    # Insert Employees
    # ---------------------------------
    employees = [
        ("Suresh", "Engineering Manager", "Available", None, 15),
        ("Rahul", "Developer", "Available", 1, 8),
        ("Priya", "HR Manager", "In Meeting", None, 12),
        ("Arjun", "IT Support", "Available", 1, 10),
    ]

    cursor.executemany("""
        INSERT INTO employees (name, role, status, manager_id, leave_balance)
        VALUES (%s, %s, %s, %s, %s)
    """, employees)

    # ---------------------------------
    # Insert Policies
    # ---------------------------------
    policies = [
        ("Leave Policy", "Employees are entitled to 20 paid leaves per year."),
        ("WFH Policy", "Employees can work from home twice a week."),
        ("Medical Policy", "Medical insurance is provided to all full-time employees.")
    ]

    cursor.executemany("""
        INSERT INTO policies (policy_name, description)
        VALUES (%s, %s)
    """, policies)

    # ---------------------------------
    # Insert Departments
    # ---------------------------------
    departments = [
        ("HR", "Priya", "hr@company.com"),
        ("IT", "Arjun", "it@company.com"),
        ("Engineering", "Suresh", "eng@company.com")
    ]

    cursor.executemany("""
        INSERT INTO departments (department, contact_name, email)
        VALUES (%s, %s, %s)
    """, departments)

    conn.commit()
    cursor.close()
    conn.close()

    print("✅ MySQL Database created and seeded successfully!")


if __name__ == "__main__":
    seed_database()