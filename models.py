
from sqlalchemy import Float, ForeignKey, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Ship(Base):
    __tablename__ = "ships"

    id: Mapped[int] = mapped_column(primary_key=True)
    type: Mapped[str] = mapped_column(String)
    name: Mapped[str] = mapped_column(String)
    speed: Mapped[float] = mapped_column(Float)
    year: Mapped[int] = mapped_column(Integer)
    flag: Mapped[str | None] = mapped_column(String, nullable=True)
    port: Mapped["Port | None"] = relationship(back_populates="ships")
    port_id: Mapped[int | None] = mapped_column(
        ForeignKey("ports.id"),
        nullable=True
    )

    cargo: Mapped[str | None] = mapped_column(String, nullable=True)
    passengers: Mapped[int | None] = mapped_column(Integer, nullable=True)

class Port(Base):
    __tablename__ = "ports"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String)
    country: Mapped[str] = mapped_column(String)
    ships: Mapped[list["Ship"]] = relationship(back_populates="port")

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String, unique=True)
    hashed_password: Mapped[str] = mapped_column(String)