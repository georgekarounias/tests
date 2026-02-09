from fastapi import FastAPI, Request
from fastapi.responses import FileResponse
from events_endpoint import events


app = FastAPI()


# Serve the HTML page at root
@app.get("/")
async def read_index():
    return FileResponse("index.html")


app.get("/events")(events)

