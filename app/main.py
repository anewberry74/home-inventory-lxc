from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import db_conn
from inventory_api import inventory_api
from inventory_ui import inventory_ui
from vlan_ui import vlan_ui


templates = Jinja2Templates(directory="templates")


@asynccontextmanager
async def lifespan(app: FastAPI):
    db_conn.create_db_and_tables()
    yield


app = FastAPI(lifespan=lifespan)
app.mount("/static", StaticFiles(directory="static"), name="static")
app.include_router(inventory_api)
app.include_router(inventory_ui)
app.include_router(vlan_ui)


@app.get("/", include_in_schema=False)
def home():
    return RedirectResponse(url="/inventory")
