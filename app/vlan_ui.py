import uuid
from fastapi import APIRouter, Form, HTTPException, Request, Depends
from fastapi.responses import HTMLResponse, Response
from fastapi.templating import Jinja2Templates
from sqlmodel import Session, select
import models
from db_conn import get_session

vlan_ui = APIRouter()
templates = Jinja2Templates(directory="templates")


@vlan_ui.get("/vlans", response_class=HTMLResponse, include_in_schema=False)
async def read_vlans(request: Request, session: Session = Depends(get_session)):
    vlans = sorted(
        session.exec(select(models.Vlan)).all(),
        key=lambda v: v.vlan_id or 0,
    )
    return templates.TemplateResponse(request, "vlans.html", {"vlans": vlans, "total": len(vlans)})


@vlan_ui.get("/vlans/add", include_in_schema=False)
def get_add_vlan(request: Request):
    return templates.TemplateResponse(request, "add_vlan_row.html", {})


@vlan_ui.post("/vlans/add", include_in_schema=False)
async def add_vlan(
    request: Request,
    vlan_id: int = Form(...),
    name: str = Form(default=None),
    subnet: str = Form(default=None),
    gateway: str = Form(default=None),
    description: str = Form(default=None),
    session: Session = Depends(get_session),
):
    vlan = models.Vlan(
        vlan_id=vlan_id,
        name=name,
        subnet=subnet,
        gateway=gateway,
        description=description,
    )
    session.add(vlan)
    session.commit()
    session.refresh(vlan)
    return Response(status_code=204, headers={"HX-Redirect": "/vlans"})


@vlan_ui.get("/vlans/{vlan_uuid}/edit", include_in_schema=False)
async def edit_vlan(request: Request, vlan_uuid: uuid.UUID, session: Session = Depends(get_session)):
    vlan = session.get(models.Vlan, vlan_uuid)
    if not vlan:
        raise HTTPException(status_code=404, detail="VLAN not found")
    return templates.TemplateResponse(request, "edit_vlan_form.html", {"vlan": vlan})


@vlan_ui.patch("/vlans/{vlan_uuid}", response_class=HTMLResponse, include_in_schema=False)
async def update_vlan(
    request: Request,
    vlan_uuid: uuid.UUID,
    vlan_id: int = Form(...),
    name: str = Form(default=None),
    subnet: str = Form(default=None),
    gateway: str = Form(default=None),
    description: str = Form(default=None),
    session: Session = Depends(get_session),
):
    vlan = session.get(models.Vlan, vlan_uuid)
    if not vlan:
        raise HTTPException(status_code=404, detail="VLAN not found")
    vlan.vlan_id = vlan_id
    vlan.name = name
    vlan.subnet = subnet
    vlan.gateway = gateway
    vlan.description = description
    session.add(vlan)
    session.commit()
    session.refresh(vlan)
    return templates.TemplateResponse(request, "vlan_row.html", {"vlan": vlan})


@vlan_ui.delete("/vlans/{vlan_uuid}", include_in_schema=False)
async def delete_vlan(vlan_uuid: uuid.UUID, session: Session = Depends(get_session)):
    vlan = session.get(models.Vlan, vlan_uuid)
    if not vlan:
        raise HTTPException(status_code=404, detail="VLAN not found")
    session.delete(vlan)
    session.commit()
    return Response(status_code=204, headers={"HX-Redirect": "/vlans"})
