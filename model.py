from pydantic import BaseModel, Field

class Todo(BaseModel):
    id: int = Field(gt=0)
    item: str = Field(min_length=1)

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": 1,
                    "item": "Finish FastAPI lab"
                }
            ]
        }
    }

class TodoItem(BaseModel):
    item: str = Field(
        min_length=1,
        examples=[ "Finish task 1!" ]
                      )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "item": "Read the next chapter of the book"
                }
            ]
        }
    }

class TodoItems(BaseModel):
    todos: list[TodoItem]

    model_config = {
        "json_schema_extra" : {
            "examples": [
                {
                    "todos": [
                        {
                            "item": "Finish task 1!"
                        },
                        {
                            "item": "Finish task 2!"
                        }
                    ]
                }
            ]
        }
    }