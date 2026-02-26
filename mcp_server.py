from fastmcp import FastMCP
import sqlite3
import requests
from typing import List
from datetime import datetime
from bs4 import BeautifulSoup
from urllib.parse import urljoin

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
    """Get current weather for a city . dont include the irrelevant details at last just return the weather details"""  # noqa: E501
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
    """Return company policy details like medical policy and leave policy"""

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
# TOOL 7: Scrape Webpage
# ---------------------------------
@mcp.tool()
def scrape_webpage(url: str):
    """
    Scrape a static webpage and return title, meta description,
    headings (h1-h3), and links.
    """

    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"
        }

        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "lxml")

        # Title
        title = soup.title.get_text(strip=True) if soup.title else "No title found"

        # Meta Description
        meta_desc_tag = soup.find("meta", attrs={"name": "description"})
        meta_description = (
            meta_desc_tag["content"].strip()
            if meta_desc_tag and meta_desc_tag.get("content")
            else "No meta description"
        )

        # Headings
        headings = [
            tag.get_text(strip=True)
            for tag in soup.find_all(["h1", "h2", "h3"])
        ]

        # Links (avoid empty text duplicates)
        links = []
        seen = set()

        for link in soup.find_all("a", href=True):
            full_url = urljoin(url, link["href"])
            text = link.get_text(strip=True)

            if (text, full_url) not in seen:
                seen.add((text, full_url))
                links.append({
                    "text": text,
                    "url": full_url
                })

        return {
            "url": url,
            "title": title,
            "meta_description": meta_description,
            "total_headings": len(headings),
            "total_links": len(links),
            "headings": headings,
            "links": links[:50]  # limit to avoid huge response
        }

    except Exception as e:
        return {"error": str(e)}

# ---------------------------------
# Run Server
# ---------------------------------
if __name__ == "__main__":
    mcp.run(transport="http", port=8080)