from fastmcp import FastMCP
import sqlite3
import requests
from typing import List
from datetime import datetime

# ---------------------------------
# Setup
# ---------------------------------
mcp = FastMCP("HR MCP Server")
DB_PATH = "app.db"

# ---------------------------------
# Initialize Database
# ---------------------------------
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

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
    conn.close()

init_db()

# ---------------------------------
# TOOL 1: Get Weather (UNCHANGED)
# ---------------------------------
@mcp.tool()
def get_weather(city: str) -> str:
    """Get current weather for a city"""
    try:
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1"
        geo_response = requests.get(geo_url).json()

        if "results" not in geo_response:
            return f"Could not find location for {city}"

        lat = geo_response["results"][0]["latitude"]
        lon = geo_response["results"][0]["longitude"]

        weather_url = (
            f"https://api.open-meteo.com/v1/forecast"
            f"?latitude={lat}&longitude={lon}&current_weather=true"
        )

        weather_response = requests.get(weather_url).json()
        current = weather_response.get("current_weather", {})

        return (
            f"Weather in {city}:\n"
            f"Temperature: {current.get('temperature')}°C\n"
            f"Wind Speed: {current.get('windspeed')} km/h"
        )

    except Exception as e:
        return f"Error fetching weather: {str(e)}"


# ---------------------------------
# TOOL 2: Get Employee Status
# ---------------------------------
@mcp.tool()
def get_employee_status(name: str):
    """Return employee availability status and return no if in meeting"""

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT status FROM employees WHERE name = ?", (name,))
    result = cursor.fetchone()
    conn.close()

    if result:
        return {
            "name": name,
            "status": result[0]
        }
    return {"error": "Employee not found"}


# ---------------------------------
# TOOL 3: Get Policy
# ---------------------------------
@mcp.tool()
def get_policy(policy_name: str):
    """Return company policy details"""

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT description FROM policies WHERE policy_name = ?",
        (policy_name,)
    )
    result = cursor.fetchone()
    conn.close()

    if result:
        return {
            "policy_name": policy_name,
            "description": result[0]
        }
    return {"error": "Policy not found"}


# ---------------------------------
# TOOL 4: Get Leave Balance
# ---------------------------------
@mcp.tool()
def get_leave_balance(name: str):
    """Return remaining leave balance"""

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT leave_balance FROM employees WHERE name = ?",
        (name,)
    )
    result = cursor.fetchone()
    conn.close()

    if result:
        return {
            "name": name,
            "leave_balance": result[0]
        }
    return {"error": "Employee not found"}


# ---------------------------------
# TOOL 5: Get Approver
# ---------------------------------
@mcp.tool()
def get_approver(name: str):
    """Return reporting manager"""

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT manager_id FROM employees WHERE name = ?",
        (name,)
    )
    emp = cursor.fetchone()

    if not emp:
        conn.close()
        return {"error": "Employee not found"}

    manager_id = emp[0]

    if not manager_id:
        conn.close()
        return {"message": "No manager assigned"}

    cursor.execute(
        "SELECT name FROM employees WHERE id = ?",
        (manager_id,)
    )
    manager = cursor.fetchone()

    conn.close()

    if manager:
        return {
            "employee": name,
            "approver": manager[0]
        }
    return {"error": "Manager not found"}


# ---------------------------------
# TOOL 6: Get Department Contact
# ---------------------------------
@mcp.tool()
def get_department_contact(department: str):
    """Return department contact details by the name of the employee also """

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT contact_name, email FROM departments WHERE department = ?",
        (department,)
    )
    result = cursor.fetchone()

    conn.close()

    if result:
        return {
            "department": department,
            "contact_name": result[0],
            "email": result[1]
        }
    return {"error": "Department not found"}


# ---------------------------------
# Run Server
# ---------------------------------
if __name__ == "__main__":
    mcp.run(transport="http", port=8080)