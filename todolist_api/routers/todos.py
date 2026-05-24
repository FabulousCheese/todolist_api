from fastapi import APIRouter, Depends, HTTPException, Query, Path
from sqlalchemy.orm import Session
from typing import Optional

from todolist_api.database import get_db
from todolist_api.schemas import TodoCreate, TodoUpdate, TodoResponse
import todolist_api.crud as crud

router = APIRouter(prefix="/todos", tags=["todos"])


@router.get("", response_model=list[TodoResponse])
def list_todos(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    completed: Optional[bool] = None,
    priority: Optional[str] = None,
    db: Session = Depends(get_db),
):
    return crud.get_todos(db, skip=skip, limit=limit, completed=completed, priority=priority)


@router.delete("/completed", status_code=204)
def delete_completed_todos(db: Session = Depends(get_db)):
    crud.delete_completed_todos(db)


@router.get("/{todo_id}", response_model=TodoResponse)
def get_todo(todo_id: int = Path(..., ge=1), db: Session = Depends(get_db)):
    todo = crud.get_todo(db, todo_id)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo


@router.post("", response_model=TodoResponse, status_code=201)
def create_todo(todo: TodoCreate, db: Session = Depends(get_db)):
    return crud.create_todo(db, todo)


@router.patch("/{todo_id}", response_model=TodoResponse)
def update_todo(todo_id: int = Path(..., ge=1), todo: TodoUpdate = None, db: Session = Depends(get_db)):
    updated = crud.update_todo(db, todo_id, todo)
    if not updated:
        raise HTTPException(status_code=404, detail="Todo not found")
    return updated


@router.post("/{todo_id}/toggle", response_model=TodoResponse)
def toggle_todo(todo_id: int = Path(..., ge=1), db: Session = Depends(get_db)):
    toggled = crud.toggle_todo(db, todo_id)
    if not toggled:
        raise HTTPException(status_code=404, detail="Todo not found")
    return toggled


@router.delete("/{todo_id}", status_code=204)
def delete_todo(todo_id: int = Path(..., ge=1), db: Session = Depends(get_db)):
    deleted = crud.delete_todo(db, todo_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Todo not found")
