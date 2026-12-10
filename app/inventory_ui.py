# This file contains the UI routes for the inventory items
import uuid
from fastapi import APIRouter, Form, HTTPException, Query, Request, Depends
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates
from sqlmodel import Session, select
import models
from db_conn import engine, get_session

SORTABLE = {'name', 'hostname', 'ip', 'device_type', 'role', 'location'}


inventory_ui = APIRouter()

templates = Jinja2Templates(directory="templates")


# Get all inventory for the web page
@inventory_ui.get("/inventory", response_class=HTMLResponse, include_in_schema=False)
async def read_item(
    request: Request,
    session: Session = Depends(get_session),
    search: str = Query(default=""),
    sort: str = Query(default="name"),
    order: str = Query(default="asc"),
):
    inventory = list(session.exec(select(models.Inventory)).all())

    if search:
        s = search.lower()
        inventory = [
            i for i in inventory if any(
                s in (getattr(i, f) or '').lower()
                for f in ['name', 'hostname', 'ip', 'device_type', 'role', 'location', 'notes']
            )
        ]

    if sort in SORTABLE:
        inventory = sorted(
            inventory,
            key=lambda i: (getattr(i, sort) or '').lower(),
            reverse=(order == 'desc'),
        )

    # HTMX partial — return just the rows
    if request.headers.get("HX-Request"):
        return templates.TemplateResponse(
            "rows.html", {"request": request, "inventory": inventory}
        )

    all_items = session.exec(select(models.Inventory)).all()
    stats = {
        "total": len(all_items),
        "device_types": len(set(i.device_type for i in all_items if i.device_type)),
        "vlans": len(set(i.vlan for i in all_items if i.vlan)),
        "locations": len(set(i.location for i in all_items if i.location)),
    }
    return templates.TemplateResponse(
        "inventory.html",
        {"request": request, "inventory": inventory, "stats": stats,
         "search": search, "sort": sort, "order": order},
    )


@inventory_ui.get("/inventory/add", include_in_schema=False)
def get_inventory_ui(request: Request, session: Session = Depends(get_session)):
    inventory = session.exec(select(models.Inventory)).all()
    return templates.TemplateResponse(
        "table_row.html", {"request": request, "inventory": inventory}
    )



@inventory_ui.get("/inventory/{item_id}/edit", include_in_schema=False)
async def edit_inventory_item(
    request: Request, item_id: uuid.UUID, session: Session = Depends(get_session)
):
    inventory_item = session.get(models.Inventory, item_id)
    if not inventory_item:
        raise HTTPException(status_code=404, detail="Item not found")
    return templates.TemplateResponse(
        "edit_inventory_form.html",
        {"request": request, "inventory_item": inventory_item},
    )


@inventory_ui.post("/inventory/add", include_in_schema=False)
async def add_inventory_ui(
    request: Request,
    name: str = Form(...),
    hostname: str = Form(default=None),
    ip: str = Form(default=None),
    mac_address: str = Form(default=None),
    vlan: str = Form(default=None),
    device_type: str = Form(default=None),
    role: str = Form(default=None),
    location: str = Form(default=None),
    url: str = Form(default=None),
    notes: str = Form(default=None),
    session: Session = Depends(get_session),
):
    existing_inventory = session.exec(
        select(models.Inventory).where(models.Inventory.name == name)
    ).first()
    if existing_inventory:
        return Response(content="Name already exists", status_code=400)

    inventory = models.Inventory(
        name=name,
        hostname=hostname,
        ip=ip,
        mac_address=mac_address,
        vlan=vlan,
        device_type=device_type,
        role=role,
        location=location,
        url=url,
        notes=notes,
    )
    session.add(inventory)
    session.commit()
    session.refresh(inventory)

    return Response(status_code=204, headers={"HX-Redirect": "/inventory"})


@inventory_ui.delete("/inventory/{item_id}", include_in_schema=False)
async def delete_inventory_ui(item_id: uuid.UUID):
    with Session(engine) as session:
        inventory_item = session.get(models.Inventory, item_id)
        if not inventory_item:
            raise HTTPException(status_code=404, detail="Item not found")
        session.delete(inventory_item)
        session.commit()
    return Response(status_code=204, headers={"HX-Redirect": "/inventory"})


@inventory_ui.patch("/inventory/{item_id}", response_class=HTMLResponse, include_in_schema=False)
async def update_inventory_item(
    request: Request,
    item_id: uuid.UUID,
    name: str = Form(...),
    hostname: str = Form(default=None),
    ip: str = Form(default=None),
    mac_address: str = Form(default=None),
    vlan: str = Form(default=None),
    device_type: str = Form(default=None),
    role: str = Form(default=None),
    location: str = Form(default=None),
    url: str = Form(default=None),
    notes: str = Form(default=None),
    session: Session = Depends(get_session),
):
    inventory_item = session.get(models.Inventory, item_id)
    if not inventory_item:
        raise HTTPException(status_code=404, detail="Item not found")

    inventory_item.name = name
    inventory_item.hostname = hostname
    inventory_item.ip = ip
    inventory_item.mac_address = mac_address
    inventory_item.vlan = vlan
    inventory_item.device_type = device_type
    inventory_item.role = role
    inventory_item.location = location
    inventory_item.url = url
    inventory_item.notes = notes

    session.add(inventory_item)
    session.commit()
    session.refresh(inventory_item)
    return templates.TemplateResponse("row.html", {"request": request, "item": inventory_item})
