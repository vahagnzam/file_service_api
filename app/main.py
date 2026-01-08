from fastapi import FastAPI

app = FastAPI(title="File Service API")

@app.get("/")
def read_root():
    return {"message": "File Service API is running"}
