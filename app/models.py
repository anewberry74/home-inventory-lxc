from sqlmodel import Field, Session, SQLModel
from pydantic import field_validator
import ipaddress
import uuid


class InventoryBase(SQLModel):
    name: str | None = Field(default=None, index=True)
    hostname: str | None = Field(default=None)
    ip: str | None = Field(default=None)

    @field_validator('ip', mode='before')
    @classmethod
    def validate_ip(cls, v):
        if not v:
            return None
        try:
            ipaddress.ip_address(str(v))
        except ValueError:
            raise ValueError(f"'{v}' is not a valid IP address")
        return str(v)
    mac_address: str | None = Field(default=None)
    vlan: str | None = Field(default=None)
    device_type: str | None = Field(default=None, index=True)
    role: str | None = Field(default=None)
    location: str | None = Field(default=None)
    url: str | None = Field(default=None)
    notes: str | None = Field(default=None)


class Inventory(InventoryBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)


class InventoryItems(InventoryBase):
    id: uuid.UUID


class InventoryUpdate(InventoryBase):
    pass


class VlanBase(SQLModel):
    vlan_id: int | None = Field(default=None, index=True)
    name: str | None = Field(default=None)
    subnet: str | None = Field(default=None)
    gateway: str | None = Field(default=None)
    description: str | None = Field(default=None)


class Vlan(VlanBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)


class VlanUpdate(VlanBase):
    pass
