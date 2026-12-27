import  json
import httpx
from mcp.server.fastmcp import FastMCP

# ceate a mCP server

mcp = FastMCP("Task MCP Server")

# FastAPI backend url

API_BASE_URL = "http://127.0.0.1:8000"

@mcp.tool()
def list_tasks(
    user_id: str,
    skip: int = 0,
    limit: int = 20
) -> str:
    """ Retrieve tasks belonging to a user.
    Args: 
    user_id: UUID of the user.
    skip: Number of tasks to skip.
    limit: Maximum number of tasks to retrieve. """
    url = f"{API_BASE_URL}/api/v1/tasks"
    headers = {
        "X-User_ID": user_id
    }

    params = {
        "skip": skip,
        "limit": limit
    }

    try:
        response = httpx.get(
            url,
            headers = headers,
            params = params,
            timeout = 10.0
        )
        response.raise_for_status()
        tasks = response.json()
        return json.dumps(tasks, indent=2)
    except httpx.HTTPStatusError as e:
        return (
            f"API Error: {e.response.status_code}\n"
            f"Details: {e.response.text}"
        )

    except httpx.RequestError as e:
        return f"Connection Error: {str(e)}"


@mcp.tool()
def create_task(
    user_id: str,
    title: str,
    description: str | None = None,
    due_at: str | None = None,
    priority: str = "MEDIUM",
) -> str:
    """
    Create a new task for a user.

    Args:
        user_id: UUID of the user creating the task.
        title: Title of the task.
        description: Optional task description.
        due_at: Optional timezone-aware ISO 8601 datetime.
        priority: Task priority. Defaults to MEDIUM.
    """

    url = f"{API_BASE_URL}/api/v1/tasks"

    headers = {
        "X-User_ID": user_id
    }

    payload = {
        "title": title,
        "description": description,
        "due_at": due_at,
        "priority": priority,
    }

    try:
        response = httpx.post(
            url,
            headers=headers,
            json=payload,
            timeout=10.0,
        )

        response.raise_for_status()

        task = response.json()

        return json.dumps(task, indent=2)

    except httpx.HTTPStatusError as e:
        return (
            f"API Error: {e.response.status_code}\n"
            f"Details: {e.response.text}"
        )

    except httpx.RequestError as e:
        return f"Connection Error: {str(e)}"


@mcp.tool()
def complete_task(
    user_id: str,
    task_id: str,
) -> str:
    """
    Mark an existing task as completed.

    Args:
        user_id: UUID of the user who owns the task.
        task_id: UUID of the task to complete.
    """

    url = f"{API_BASE_URL}/api/v1/tasks/{task_id}/complete"

    headers = {
        "X-User_ID": user_id
    }

    try:
        response = httpx.patch(
            url,
            headers=headers,
            timeout=10.0,
        )

        response.raise_for_status()

        task = response.json()

        return json.dumps(task, indent=2)

    except httpx.HTTPStatusError as e:
        return (
            f"API Error: {e.response.status_code}\n"
            f"Details: {e.response.text}"
        )

    except httpx.RequestError as e:
        return f"Connection Error: {str(e)}"



@mcp.tool()
def update_task(
    user_id: str,
    task_id: str,
    title: str | None = None,
    due_at: str | None = None,
    priority: str | None = None,
    status: str | None = None,
) -> str:
    """
    Update selected fields of an existing task.

    Args:
        user_id: UUID of the user who owns the task.
        task_id: UUID of the task to update.
        title: New task title (optional).
        due_at: New timezone-aware ISO 8601 due date (optional).
        priority: New priority: low, medium, or high (optional).
        status: New status: pending, completed, or dismissed (optional).
    """

    url = f"{API_BASE_URL}/api/v1/tasks/{task_id}"

    headers = {
        "X-User_ID": user_id
    }

    payload = {}

    if title is not None:
        payload["title"] = title

    if due_at is not None:
        payload["due_at"] = due_at

    if priority is not None:
        payload["priority"] = priority

    if status is not None:
        payload["status"] = status

    if not payload:
        return "No update fields provided. Please specify at least one field."

    try:
        response = httpx.patch(
            url,
            headers=headers,
            json=payload,
            timeout=10.0,
        )

        response.raise_for_status()

        task = response.json()

        return json.dumps(task, indent=2)

    except httpx.HTTPStatusError as e:
        return (
            f"API Error: {e.response.status_code}\n"
            f"Details: {e.response.text}"
        )

    except httpx.RequestError as e:
        return f"Connection Error: {str(e)}"



@mcp.tool()
def delete_task(
    user_id: str,
    task_id: str,
) -> str:
    """
    Delete an existing task.

    Args:
        user_id: UUID of the user who owns the task.
        task_id: UUID of the task to delete.
    """

    url = f"{API_BASE_URL}/api/v1/tasks/{task_id}"

    headers = {
        "X-User_ID": user_id
    }

    try:
        response = httpx.delete(
            url,
            headers=headers,
            timeout=10.0,
        )

        response.raise_for_status()

        if response.status_code == 204:
            return f"Task {task_id} deleted successfully."

        return f"Task deletion completed. Status: {response.status_code}"

    except httpx.HTTPStatusError as e:
        return (
            f"API Error: {e.response.status_code}\n"
            f"Details: {e.response.text}"
        )

    except httpx.RequestError as e:
        return f"Connection Error: {str(e)}"



if __name__ == "__main__":
    mcp.run()        
