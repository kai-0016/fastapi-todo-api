from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlmodel import Session, select

from app.database import get_session
from app.models import Todo
from app.schemas import TodoCreate, TodoRead, TodoUpdate
from app.security import CurrentUserDep


router = APIRouter(prefix="/todos", tags=["todos"])
SessionDep = Annotated[Session, Depends(get_session)]


def get_todo_or_404(todo_id: int, owner_id: int, session: Session) -> Todo:
    todo = session.exec(
        select(Todo).where(Todo.id == todo_id, Todo.owner_id == owner_id)
    ).first()
    if todo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found",
        )
    return todo


@router.get("", response_model=list[TodoRead])
def list_todos(
    session: SessionDep,
    current_user: CurrentUserDep,
    completed: Annotated[bool | None, Query()] = None,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> list[Todo]:
    statement = select(Todo).where(Todo.owner_id == current_user.id)
    if completed is not None:
        statement = statement.where(Todo.completed == completed)
    statement = statement.order_by(Todo.id).offset(offset).limit(limit)
    return list(session.exec(statement).all())


@router.get("/{todo_id}", response_model=TodoRead)
def get_todo(todo_id: int, session: SessionDep, current_user: CurrentUserDep) -> Todo:
    return get_todo_or_404(todo_id, current_user.id, session)


@router.post("", response_model=TodoRead, status_code=status.HTTP_201_CREATED)
def create_todo(
    todo: TodoCreate,
    session: SessionDep,
    current_user: CurrentUserDep,
) -> Todo:
    db_todo = Todo(owner_id=current_user.id, **todo.model_dump())
    session.add(db_todo)
    session.commit()
    session.refresh(db_todo)
    return db_todo


@router.patch("/{todo_id}", response_model=TodoRead)
def update_todo(
    todo_id: int,
    todo_update: TodoUpdate,
    session: SessionDep,
    current_user: CurrentUserDep,
) -> Todo:
    db_todo = get_todo_or_404(todo_id, current_user.id, session)
    changes = todo_update.model_dump(exclude_unset=True)
    for key, value in changes.items():
        setattr(db_todo, key, value)
    db_todo.updated_at = datetime.now(UTC)

    session.add(db_todo)
    session.commit()
    session.refresh(db_todo)
    return db_todo


@router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_todo(
    todo_id: int,
    session: SessionDep,
    current_user: CurrentUserDep,
) -> Response:
    db_todo = get_todo_or_404(todo_id, current_user.id, session)
    session.delete(db_todo)
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
