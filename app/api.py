"""REST API for the multi-database SQL agent.

Exposes a single streaming endpoint: POST /query with a JSON body {"query": "..."}
that runs the agent and streams the final answer as text/plain.
"""

from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.responses import StreamingResponse
from agent import agent_executor

app = FastAPI()


class QueryRequest(BaseModel):
    """Request body for the /query endpoint."""

    query: str


@app.post("/query")
async def query(request: QueryRequest):
    """Run the SQL agent on the given natural-language query and stream the answer.

    Args:
        request: Body with a single field "query" (e.g. "How many customers?").

    Returns:
        A streaming text/plain response with the agent's final output.
    """

    def generate():
        response = agent_executor.invoke({"input": request.query})
        yield response['output']

    return StreamingResponse(generate(), media_type="text/plain")