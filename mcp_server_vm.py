from fastmcp import FastMCP
import pymysql
import requests
from typing import List
from datetime import datetime

# ---------------------------------
# Setup
# ---------------------------------
mcp = FastMCP("HR MCP Server")

# 🔥 MySQL Config (VM IP)
DB_CONFIG = {
    "host": "10.143.89.228",   # <-- Your VM IP
    "user": "hr_user",
    "password": "Password@123",
    "database": "hr_db",
    "port": 3306,
    "cursorclass": pymysql.cursors.DictCursor
}

def get_connection():
    return pymysql.connect(**DB_CONFIG)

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

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT status FROM employees WHERE name = %s",
        (name,)
    )

    result = cursor.fetchone()
    cursor.close()
    conn.close()

    if result:
        return {
            "name": name,
            "status": result["status"]
        }
    return {"error": "Employee not found"}


# ---------------------------------
# TOOL 3: Get Policy
# ---------------------------------
@mcp.tool()
def get_policy(policy_name: str):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT description FROM policies WHERE policy_name = %s",
        (policy_name,)
    )

    result = cursor.fetchone()
    cursor.close()
    conn.close()

    if result:
        return {
            "policy_name": policy_name,
            "description": result["description"]
        }
    return {"error": "Policy not found"}


# ---------------------------------
# TOOL 4: Get Leave Balance
# ---------------------------------
@mcp.tool()
def get_leave_balance(name: str):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT leave_balance FROM employees WHERE name = %s",
        (name,)
    )

    result = cursor.fetchone()
    cursor.close()
    conn.close()

    if result:
        return {
            "name": name,
            "leave_balance": result["leave_balance"]
        }
    return {"error": "Employee not found"}


# ---------------------------------
# TOOL 5: Get Approver
# ---------------------------------
@mcp.tool()
def get_approver(name: str):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT manager_id FROM employees WHERE name = %s",
        (name,)
    )

    emp = cursor.fetchone()

    if not emp:
        cursor.close()
        conn.close()
        return {"error": "Employee not found"}

    manager_id = emp["manager_id"]

    if not manager_id:
        cursor.close()
        conn.close()
        return {"message": "No manager assigned"}

    cursor.execute(
        "SELECT name FROM employees WHERE id = %s",
        (manager_id,)
    )

    manager = cursor.fetchone()

    cursor.close()
    conn.close()

    if manager:
        return {
            "employee": name,
            "approver": manager["name"]
        }

    return {"error": "Manager not found"}


# ---------------------------------
# TOOL 6: Get Department Contact
# ---------------------------------
@mcp.tool()
def get_department_contact(department: str):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT contact_name, email FROM departments WHERE department = %s",
        (department,)
    )

    result = cursor.fetchone()
    cursor.close()
    conn.close()

    if result:
        return {
            "department": department,
            "contact_name": result["contact_name"],
            "email": result["email"]
        }

    return {"error": "Department not found"}


# ---------------------------------
# Run Server
# ---------------------------------
if __name__ == "__main__":
    mcp.run(transport="http", port=8080)