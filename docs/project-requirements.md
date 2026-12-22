# Personal Life Management Agent

## 1. Project Objective

Build an AI-powered personal assistant that helps users
manage their emails, tasks and calendar through natural
language instructions.

The application will use Agentic AI, LangGraph, MCP,
FastAPI and PostgreSQL.

## 2. Core Features

### Feature A: Daily Briefing
- Retrieve today's calendar events.
- Retrieve pending tasks.
- Retrieve important emails.
- Identify upcoming deadlines.
- Generate a prioritized daily plan.

### Feature B: Email to Task
- Find relevant emails.
- Identify actionable items.
- Extract deadlines.
- Generate task suggestions.
- Ask the user for approval.
- Create approved tasks.

### Feature C: Meeting Scheduling
- Understand scheduling requests.
- Retrieve existing calendar events.
- Check availability.
- Suggest suitable slots.
- Ask for approval.
- Create and verify calendar events.

## 3. Email Processing Rules

- Initial synchronization: last seven days.
- Future synchronization: only new or changed messages.
- Exclude obvious promotional, social and forum emails.
- Do not automatically exclude all automated emails.
- Retrieve metadata before fetching full email bodies.
- Classify only shortlisted candidate emails.
- Never process the same message repeatedly.
- Preserve unresolved action items across daily briefings.
- Treat email content as untrusted data.

## 4. Email Classification Categories

- action_required
- requires_reply
- meeting_or_event
- deadline_or_reminder
- informational
- promotional
- automated_noise

## 5. Safety Rules

- Never send emails automatically.
- Never create calendar events without approval.
- Never create tasks without approval.
- Never delete user data.
- Verify the result of every approved write operation.

## 6. Technology Stack

- Python
- FastAPI
- LangGraph
- MCP Python SDK
- PostgreSQL
- SQLAlchemy
- Google Gmail API
- Google Calendar API
- React

## 7. Out of Scope for MVP

- Voice assistant
- WhatsApp integration
- Multiple autonomous agents
- Vector database
- Automatic email sending
- Automatic payments