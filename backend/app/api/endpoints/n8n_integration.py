"""
n8n Integration Endpoints

Endpoints specifically designed for n8n workflow automation.
Protected by API key authentication.
"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import List

from app.core.api_key_auth import verify_api_key

router = APIRouter()


class WorkflowData(BaseModel):
    """Data from n8n workflow"""
    workflow_id: str
    execution_id: str
    data: dict


class WorkflowResponse(BaseModel):
    """Response to n8n workflow"""
    success: bool
    message: str
    result: dict | None = None


@router.post("/webhook", response_model=WorkflowResponse)
async def n8n_webhook(
    payload: WorkflowData,
    api_key: str = Depends(verify_api_key)
):
    """
    Receive data from n8n workflows.

    This endpoint is protected by API key authentication.
    n8n sends the API key in the X-API-Key header.
    """
    # Process the workflow data
    print(f"Received workflow: {payload.workflow_id}")
    print(f"Execution ID: {payload.execution_id}")
    print(f"Data: {payload.data}")

    # Your business logic here
    # Example: Save to database, trigger processing, etc.

    return WorkflowResponse(
        success=True,
        message="Webhook received successfully",
        result={"processed": True, "items_count": len(payload.data)}
    )


@router.get("/status", response_model=dict)
async def get_status(api_key: str = Depends(verify_api_key)):
    """
    Get system status - protected endpoint for n8n monitoring.
    """
    return {
        "status": "operational",
        "services": {
            "database": "healthy",
            "api": "healthy"
        }
    }


@router.get("/data/items", response_model=List[dict])
async def get_items_for_n8n(
    limit: int = 10,
    api_key: str = Depends(verify_api_key)
):
    """
    Get items for n8n workflows to process.

    n8n can call this endpoint to fetch data for automation.
    """
    # Mock data - replace with actual database query
    items = [
        {"id": i, "name": f"Item {i}", "status": "pending"}
        for i in range(1, limit + 1)
    ]

    return items
