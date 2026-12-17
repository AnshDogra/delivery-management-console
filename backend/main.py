from fastapi import FastAPI

app = FastAPI(
    title="Delivery Management Console",
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "message": "Delivery Management Backend is Running"
    }