"""Entry point for running the FastAPI SQL agent server.

Starts uvicorn with the app.api application on 0.0.0.0:8000 with reload enabled.
Run from project root: python app/run.py
"""

import uvicorn

if __name__ == "__main__":
    uvicorn.run("app.api:app", host="0.0.0.0", port=8000, reload=True)