import sqlite3

DB_PATH = "app.db"

def seed_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # ---------------------------------
    # Create Tables First
    # ---------------------------------

    # Employees Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            role TEXT,
            status TEXT,
            manager_id INTEGER,
            leave_balance INTEGER,
            FOREIGN KEY (manager_id) REFERENCES employees(id)
        )
    """)

    # Policies Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS policies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            policy_name TEXT UNIQUE,
            description TEXT
        )
    """)

    # Departments Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS departments (
            department TEXT PRIMARY KEY,
            contact_name TEXT,
            email TEXT
        )
    """)

    conn.commit()

    # ---------------------------------
    # Clear Old Data (Optional but Recommended)
    # ---------------------------------
    cursor.execute("DELETE FROM employees")
    cursor.execute("DELETE FROM policies")
    cursor.execute("DELETE FROM departments")
    conn.commit()

    # ---------------------------------
    # Insert Employees
    # ---------------------------------
    employees = [
        # (name, role, status, manager_id, leave_balance)
        ("Suresh", "Engineering Manager", "Available", None, 15),
        ("Rahul", "Developer", "Available", 1, 8),
        ("Priya", "HR Manager", "In Meeting", None, 12),
        ("Arjun", "IT Support", "Available", 1, 10),
    ]

    cursor.executemany("""
        INSERT INTO employees (name, role, status, manager_id, leave_balance)
        VALUES (?, ?, ?, ?, ?)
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
        VALUES (?, ?)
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
        VALUES (?, ?, ?)
    """, departments)

    conn.commit()
    conn.close()

    print("✅ Database created and seeded successfully!")


if __name__ == "__main__":
    seed_database()