from pydantic import ConfigDict
from pydantic import BaseModel, Field
from typing import Literal


class ShipCreate(BaseModel):
    name: str = Field(min_length=1, pattern=r".*\S.*")
    speed: int = Field(gt=0, le=60)
    year: int = Field(ge=1900, le=2026)
    flag: str | None = Field(default=None, pattern=r".*\S.*")

    ship_type: Literal["ordinary", "cargo", "passenger"] = "ordinary"
    cargo: str | None = Field(default=None, pattern=r".*\S.*")
    passengers: int | None = Field(default=None, gt=0)


class ShipUpdate(BaseModel):
    speed: int | None = Field(default=None, gt=0, le=60)
    flag: str | None = Field(default=None, pattern=r".*\S.*")


class ShipResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    type: str
    speed: float
    year: int
    cargo: str | None = None
    passengers: int | None = None
    flag: str | None = None

class ShipByCountryResponse(ShipResponse):
    port: str
    country: str

class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6)

class UserResponse(BaseModel):
    id: int
    username: str

class UserLogin(BaseModel):
    username: str
    password: str