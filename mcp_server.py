"""
CareerLens AI - Model Context Protocol (MCP) Server.
Provides standardized MCP tools for AI agents:
  1. search_jobs: Search tech and professional jobs with match criteria
  2. parse_resume_pdf: Extract structured text and metadata from PDF resumes
"""

import sys
import json
import os
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv

load_dotenv()

# Ensure local modules are accessible
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from src.job_api import JobSearchService

def get_job_service() -> JobSearchService:
    return JobSearchService()

def parse_pdf(file_path: str) -> Dict[str, Any]:
    if not os.path.exists(file_path):
        return {"error": f"File not found: {file_path}"}
    if not os.path.isfile(file_path) or not file_path.lower().endswith(".pdf"):
        return {"error": "The path must point to a PDF file."}
    if os.path.getsize(file_path) > 10 * 1024 * 1024:
        return {"error": "PDF exceeds the 10 MB parsing limit."}
    try:
        import pymupdf
        with pymupdf.open(file_path) as doc:
            text = "\n".join(page.get_text("text") for page in doc).strip()
            page_count = len(doc)
        return {
            "success": True,
            "page_count": page_count,
            "word_count": len(text.split()),
            "text": text.strip()
        }
    except Exception as e:
        return {"error": str(e)}

def search_jobs_tool(query: str, location: str = "", skills: List[str] = None, experience: str = "All", remote_only: bool = False) -> List[Dict[str, Any]]:
    service = get_job_service()
    jobs = service.search_jobs(query=query, location=location, experience=experience, skills=skills or [], remote_only=remote_only)
    return [
        {
            "id": j.id,
            "title": j.title,
            "company": j.company,
            "location": j.location,
            "experience_level": j.experience_level,
            "salary_range": j.salary_range,
            "skills": j.skills,
            "match_score": j.match_score,
            "apply_url": j.apply_url
        }
        for j in jobs
    ]

# MCP Tool Definitions
TOOLS = [
    {
        "name": "search_jobs",
        "description": "Search for live and benchmark job postings based on role, location, and candidate skills.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Role or keywords e.g. Python Developer"},
                "location": {"type": "string", "description": "Location or Remote"},
                "skills": {"type": "array", "items": {"type": "string"}, "description": "List of candidate skills to match"},
                "experience": {"type": "string", "enum": ["All", "Entry", "Mid", "Senior", "Lead"]},
                "remote_only": {"type": "boolean", "default": False}
            },
            "required": ["query"]
        }
    },
    {
        "name": "parse_resume_pdf",
        "description": "Extract text, page count, and metadata from a local PDF resume file.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Absolute path to the PDF resume file"}
            },
            "required": ["file_path"]
        }
    }
]

def handle_rpc(message: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    if message.get("jsonrpc") != "2.0":
        return {"jsonrpc": "2.0", "id": message.get("id"), "error": {"code": -32600, "message": "Invalid JSON-RPC request"}}
    msg_id = message.get("id")
    method = message.get("method")
    params = message.get("params", {})

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "careerlens-mcp-server", "version": "1.0.0"}
            }
        }
    elif method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {"tools": TOOLS}
        }
    elif method == "tools/call":
        tool_name = params.get("name")
        args = params.get("arguments", {})
        if not isinstance(args, dict):
            return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": -32602, "message": "Tool arguments must be an object"}}
        if tool_name == "search_jobs":
            result = search_jobs_tool(
                args.get("query", ""), args.get("location", ""), args.get("skills", []),
                args.get("experience", "All"), args.get("remote_only", False)
            )
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {"content": [{"type": "text", "text": json.dumps(result, indent=2)}]}
            }
        elif tool_name == "parse_resume_pdf":
            result = parse_pdf(args.get("file_path", ""))
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {"content": [{"type": "text", "text": json.dumps(result, indent=2)}]}
            }
        else:
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {"content": [{"type": "text", "text": f"Tool not found: {tool_name}"}], "isError": True}
            }
    elif method == "ping":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {}}
    elif method and not method.startswith("notifications/"):
        return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}
    return None

def main():
    """Stdio JSON-RPC loop for MCP clients."""
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
            res = handle_rpc(req)
            if res:
                sys.stdout.write(json.dumps(res) + "\n")
                sys.stdout.flush()
        except json.JSONDecodeError as e:
            err_res = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": f"Parse error: {e.msg}"}}
            sys.stdout.write(json.dumps(err_res) + "\n")
            sys.stdout.flush()
        except Exception as e:
            err_res = {"jsonrpc": "2.0", "id": req.get("id") if isinstance(req, dict) else None, "error": {"code": -32603, "message": str(e)}}
            sys.stdout.write(json.dumps(err_res) + "\n")
            sys.stdout.flush()

if __name__ == "__main__":
    main()
