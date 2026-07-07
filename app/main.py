from fastapi import FastAPI

from app.routers import auth, todos


app = FastAPI(title="Todo API", version="0.3.0")

app.include_router(auth.router)
app.include_router(todos.router)


@app.get("/")
def read_root() -> dict[str, str]:
    return {"message": "Todo API is running"}
