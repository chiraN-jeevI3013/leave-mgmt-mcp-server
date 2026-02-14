from mcp.server.fastmcp import FastMCP
from datetime import datetime
import uuid

# create MCP server
mcp = FastMCP("LeaveManagement", json_response=True)

# in memory storage
leave_requests = {}
leave_balances = {
    "emp001": 20,
    "emp002": 15,
}

# -------------------------------
# TOOL 1: Apply for Leave
# -------------------------------
@mcp.tool()
def apply_leave(employee_id: str, start_date: str, end_date: str, reason: str) -> dict:
  """
  Apply for leave
  """

  if employee_id not in leave_balances:
    return {
      "error": "Employee Not Found"
    }
  
  start = datetime.strptime(start_date, "%Y-%m-%d")
  end = datetime.strptime(end_date, "%Y-%m-%d")
  days = (end - start).days + 1

  if leave_balances[employee_id] < days:
    return {
      "error": "Insufficient Leave Balances"
    }
  
  leave_id = str(uuid.uuid4())

  leave_requests[leave_id] = {
    "employee_id": employee_id,
    "start_date": start_date,
    "end_date": end_date,
    "days": days,
    "reason": reason,
    "status": "Pending"
  }

  return {
    "message": "Leave request submitted",
    "leave_id": leave_id,
    "days_requested": days
  }

# -------------------------------
# TOOL 2: Get Leave Balance
# -------------------------------
@mcp.tool()
def get_leave_balance(employee_id: str) -> dict:
  """
  Get remaining leave balances
  """
  balance = leave_balances.get(employee_id)
  if balance is None:
    return {
      "error": "Employee not found"
    }
  else:
    return {
      "employee_id": employee_id,
      "leave_balances": balance
    }
  

# -------------------------------
# TOOL 3: Approve Leave
# -------------------------------
@mcp.tool()
def approve_leave(leave_id: str) -> dict:
  """
  Approve leave request
  """
  leave = leave_requests.get(leave_id)

  if not leave:
    return {"error": "Leave request not found"}
  
  if leave["status"] != "Pending":
    return {"error": "Leave already processed"}
  
  employee_id = leave["employee_id"]
  leave_balances[employee_id] -= leave["days"]
  leave["status"] = "Approved"

  return {
    "message": "Leave Approved",
    "remaining_balance": leave_balances[employee_id]
  }

# -------------------------------
# RESOURCE: Fetch Leave Details
# -------------------------------
@mcp.resource("leave://{leave_id}")
def get_leave_details(leave_id: str) -> dict:
  """
  Get leave details by ID
  """
  leave = leave_requests(leave_id)
  if not leave:
    return {"error": "Leave not found"}
  else:
    return leave
  

# -------------------------------
# PROMPT: Generate Leave Request Message
# -------------------------------
@mcp.prompt()
def generate_leave_email(employee_name: str, start_date: str, end_date: str) -> str:
  """
  Generate a leave request email prompt
  """
  return {
    f"Write a professional leave request email for {employee_name} "
    f"requesting leave from {start_date} to {end_date}."
  }


# Run server
if __name__ == "__main__":
  mcp.run(transport="streamable-http")