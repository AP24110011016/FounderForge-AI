"""Datasets API endpoint for FounderForge AI 2.0."""
from fastapi import APIRouter, HTTPException
from app.services.dataset_registry import dataset_registry

router = APIRouter(prefix="/api/datasets", tags=["datasets"])


@router.get("")
def list_datasets():
    """Lists all registered datasets with metadata, provenance, and license details."""
    dataset_registry.sync_to_database()
    return {
        "total_datasets": len(dataset_registry.list_datasets()),
        "datasets": dataset_registry.list_datasets(),
    }


@router.get("/{dataset_id}")
def get_dataset(dataset_id: str):
    """Retrieves detailed metadata for a specific dataset."""
    ds = dataset_registry.get_dataset(dataset_id)
    if not ds:
        raise HTTPException(status_code=404, detail=f"Dataset '{dataset_id}' not found.")
    return ds
