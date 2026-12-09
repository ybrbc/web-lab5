from typing import Annotated

from starlette.responses import RedirectResponse, HTMLResponse
from starlette.templating import Jinja2Templates
from fastapi import APIRouter, HTTPException, Path, status, Request, Form

from model import Todo, TodoItem


todo_router = APIRouter(prefix="/todos", tags=["Todos"])
todo_list: list[Todo] = []

templates = Jinja2Templates(directory="templates/")

@todo_router.get("/", response_class=HTMLResponse)
async def retrieve_todos(request: Request):
    return templates.TemplateResponse(
        request,
        "todo.html",
        { "todos": todo_list }
    )

@todo_router.get("/{todo_id}", response_class=HTMLResponse)
async def get_todo(request: Request,
    todo_id: Annotated[int, Path(title="The ID of the todo to retrieve.", gt=0)],
):
    todo = next((t for t in todo_list if t.id == todo_id), None)
    if not todo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo with supplied ID doesn't exist.")
    return templates.TemplateResponse(
        request,
        "todo.html",
        { "todo": todo }
    )

@todo_router.post("/",
                  response_class=RedirectResponse,
                  status_code=status.HTTP_303_SEE_OTHER)
async def add_todo(form_data: Annotated[TodoItem, Form()]):
    todo = Todo(id=max((t.id for t in todo_list), default=0) + 1, item=form_data.item)
    todo_list.append(todo)
    return RedirectResponse(url="/todos/", status_code=status.HTTP_303_SEE_OTHER)


@todo_router.put("/{todo_id}")
async def update_todo(
        todo_data: TodoItem,
        todo_id: Annotated[int, Path(title="The ID of the todo to be updated", gt=0)]
                      ) -> dict[str, str]:
    todo = next((t for t in todo_list if t.id == todo_id), None)

    if todo is not None:
        todo.item = todo_data.item
        return { "message": "Todo updated successfully." }
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo with supplied ID doesn't exist." )


@todo_router.delete("/{todo_id}")
async def delete_single_todo(
    todo_id: Annotated[int, Path(title="The ID of the todo to be deleted", gt=0)]
    ) -> dict[str, str]:
    for index, todo in enumerate(todo_list):
        if todo.id == todo_id:
            todo_list.pop(index)
            return { "message": "Todo deleted successfully." }
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo with supplied ID doesn't exist." )

@todo_router.delete("/")
async def delete_all_todo() -> dict[str, str]:
    todo_list.clear()
    return { "message": "Todos deleted successfully." }