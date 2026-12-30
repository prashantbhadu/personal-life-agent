import json
import httpx

from mcp.server.fastmcp import FastMCP


mcp = FastMCP("Approval MCP Server")

API_BASE_URL = "http://127.0.0.1:8000"

@mcp.tool()
def create_approval(
    user_id: str,
    action_type: str,
    summary: str,
    payload: dict,
    conversation_id: str | None = None,
    idempotency_key: str | None = None,
    expires_at: str | None = None,
) -> str:
    """
    Create an approval request for an action that requires
    human permission.

    Supported execution actions:
    - create_task
    - update_task

    This tool only creates an approval request.
    It does not approve or execute the requested action.
    """

    url = f"{API_BASE_URL}/api/v1/approvals"

    headers = {
        "X-User-ID": user_id
    }

    request_body = {
        "action_type": action_type,
        "summary": summary,
        "payload": payload,
        "conversation_id": conversation_id,
        "idempotency_key": idempotency_key,
        "expires_at": expires_at,
    }

    try:

        response = httpx.post(
            url,
            headers=headers,
            json=request_body,
            timeout=10.0,
        )

        response.raise_for_status()

        return json.dumps(
            response.json(),
            indent=2,
        )

    except httpx.HTTPStatusError as e:

        return (
            f"API Error: {e.response.status_code}\n"
            f"Details: {e.response.text}"
        )

    except httpx.RequestError as e:

        return f"Connection Error: {str(e)}"

@mcp.tool()
def list_approvals(
    user_id: str,
    approval_status: str | None = None,
    skip: int = 0,
    limit: int = 20,
) -> str:
    """
    Retrieve approval requests belonging to a user.

    Optionally filter approvals by status:
    - pending
    - approved
    - rejected
    - executed
    - failed

    Supports pagination using skip and limit.
    This tool does not modify any approval records.
    """

    url = f"{API_BASE_URL}/api/v1/approvals"

    headers = {
        "X-User-ID": user_id
    }

    params = {
        "skip": skip,
        "limit": limit,
    }

    if approval_status is not None:
        params["approval_status"] = approval_status

    try:
        response = httpx.get(
            url,
            headers=headers,
            params=params,
            timeout=10.0,
        )

        response.raise_for_status()

        return json.dumps(
            response.json(),
            indent=2,
        )

    except httpx.HTTPStatusError as e:
        return (
            f"API Error: {e.response.status_code}\n"
            f"Details: {e.response.text}"
        )

    except httpx.RequestError as e:
        return f"Connection Error: {str(e)}"

@mcp.tool()
def get_approval(
    user_id: str,
    approval_id: str,
) -> str:
    """
    Retrieve a specific approval request by its ID.

    Returns the approval status, action type, payload,
    execution result, timestamps and error message.

    Use this tool to check whether an approval is
    pending, approved, rejected, executed or failed.

    This tool does not modify the approval.
    """

    url = (
        f"{API_BASE_URL}/api/v1/approvals/"
        f"{approval_id}"
    )

    headers = {
        "X-User-ID": user_id
    }

    try:
        response = httpx.get(
            url,
            headers=headers,
            timeout=10.0,
        )

        response.raise_for_status()

        return json.dumps(
            response.json(),
            indent=2,
        )

    except httpx.HTTPStatusError as e:
        return (
            f"API Error: {e.response.status_code}\n"
            f"Details: {e.response.text}"
        )

    except httpx.RequestError as e:
        return f"Connection Error: {str(e)}"                

if __name__ == "__main__":
    mcp.run()        