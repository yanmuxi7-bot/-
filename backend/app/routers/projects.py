from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.project import (
    ProjectCreate,
    ProjectListResponse,
    ProjectProcessRequest,
    ProjectProcessResponse,
    ProjectProcessSelectedRequest,
    ProjectResponse,
    ProjectStatsResponse,
    ProjectUpdate,
)
from app.services import project_service


router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(payload: ProjectCreate, db: Session = Depends(get_db)) -> ProjectResponse:
    return project_service.create_project(db, payload)


@router.get("", response_model=ProjectListResponse)
def list_projects(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
) -> ProjectListResponse:
    items, total = project_service.list_projects(db, skip=skip, limit=limit)
    return ProjectListResponse(items=items, total=total)


@router.get("/{project_id}/stats", response_model=ProjectStatsResponse)
def get_project_stats(project_id: UUID, db: Session = Depends(get_db)) -> ProjectStatsResponse:
    return project_service.get_project_stats(db, project_id)


@router.post("/{project_id}/process", response_model=ProjectProcessResponse)
def process_project_images(
    project_id: UUID,
    payload: ProjectProcessRequest,
    db: Session = Depends(get_db),
) -> ProjectProcessResponse:
    return project_service.process_project_images(db, project_id, payload)


@router.post("/{project_id}/process-selected", response_model=ProjectProcessResponse)
def process_selected_project_images(
    project_id: UUID,
    payload: ProjectProcessSelectedRequest,
    db: Session = Depends(get_db),
) -> ProjectProcessResponse:
    return project_service.process_selected_project_images(db, project_id, payload)


@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(project_id: UUID, db: Session = Depends(get_db)) -> ProjectResponse:
    return project_service.get_project(db, project_id)


@router.patch("/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: UUID,
    payload: ProjectUpdate,
    db: Session = Depends(get_db),
) -> ProjectResponse:
    return project_service.update_project(db, project_id, payload)
