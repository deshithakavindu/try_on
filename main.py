import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "app.app:app",
        host="0.0.0.0",
        port=8080,
        reload=True,
        timeout_keep_alive=300,  # ✅ add this
        h11_max_incomplete_event_size=None,
    )