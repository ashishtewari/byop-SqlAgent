# Multi Database SQL Agent

## Features
- Multi database routing
- SQL guardrails
- Memory support
- Streaming responses
- Chart generation
- FastAPI deployment

## Setup

1. Create virtual environment
2. Install requirements
3. Add .env file
4. Generate sample data
5. Run server

## Run

**API server:**
```bash
python app/run.py
```

**Interactive chat (from project root):**
```bash
python app/chat.py
```
Type your question, press Enter. Use `quit`, `exit`, or `q` to end the session.

## Endpoint

POST /query
{
"query": "Your question"
}

## Supported Databases
- Sales
- HR
- Finance

## Guardrails
Only SELECT queries allowed.

## Extending
Add new database in database.py
Add tool in tools.py