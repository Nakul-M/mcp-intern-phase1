import json
import ollama
from fastmcp import Client as MCPClient
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import asyncio
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

OLLAMA_MODEL = "llama3.2:3b"
MCP_SERVER_URL = "http://127.0.0.1:8080/mcp"

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

# Allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------
# Load MCP Tools
# -------------------------
async def load_mcp_tools():
    async with MCPClient(MCP_SERVER_URL) as mcp:
        tools_list = await mcp.list_tools()

        ollama_tools = []
        for tool in tools_list:
            ollama_tools.append({
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.inputSchema,
                },
            })
        return ollama_tools

# -------------------------
# Execute Tool
# -------------------------
async def execute_tool(tool_name: str, arguments: dict):
    async with MCPClient(MCP_SERVER_URL) as mcp:
        return await mcp.call_tool(tool_name, arguments)

# -------------------------
# Chat Endpoint
# -------------------------


@app.get("/")
async def serve_index():
    return FileResponse("static/index.html")


@app.post("/chat")
async def chat_endpoint(data: dict):
    user_msg = data.get("message")

    tools = await load_mcp_tools()

    response = ollama.chat(
        model=OLLAMA_MODEL,
        messages=[{"role": "user", "content": user_msg}],
        tools=tools,
        stream=False,
    )

    if not response.get("message", {}).get("tool_calls"):
        return {"reply": response["message"]["content"]}

    messages = [
        {"role": "user", "content": user_msg},
        response["message"]
    ]

    for tool_call in response["message"]["tool_calls"]:
        tool_name = tool_call["function"]["name"]
        args = tool_call["function"]["arguments"]

        if isinstance(args, str):
            args = json.loads(args)

        tool_result = await execute_tool(tool_name, args)

        messages.append({
            "role": "tool",
            "content": json.dumps(tool_result) if isinstance(tool_result, dict) else str(tool_result),
        })

    final = ollama.chat(
        model=OLLAMA_MODEL,
        messages=messages,
    )

    return {"reply": final["message"]["content"]}