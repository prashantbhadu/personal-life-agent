Method	Endpoint	                Responsibility
POST	/api/v1/chat	            Send a message to the agent
GET	    /api/v1/threads	            List conversations
GET	/api/v1/threads/{thread_id}	    Retrieve a conversation
GET	/api/v1/tasks	                Retrieve tasks
POST	/api/v1/tasks	            Create a task
PATCH	/api/v1/tasks/{task_id}	    Update a task
GET	/api/v1/approvals	            Retrieve pending approvals
POST	/api/v1/approvals/{approval_id}/approve	Approve an action
POST	/api/v1/approvals/{approval_id}/reject	Reject an action
GET	/api/v1/integrations	        Get integration status
GET	/api/v1/integrations/google/connect	Start Google OAuth