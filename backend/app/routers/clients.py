from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_, select, text
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.models.client import Client, ClientContact
from app.schemas.client import ClientCreate, ClientOut, ClientUpdate

router = APIRouter(prefix="/clients", tags=["clients"])


def _next_client_code(db: Session) -> str:
    period = datetime.now().strftime("%Y%m")
    row = db.execute(
        text(
            "insert into client_code_counters (period, last_number) values (:period, 1) "
            "on conflict (period) do update set last_number = client_code_counters.last_number + 1 "
            "returning last_number"
        ),
        {"period": period},
    ).scalar_one()
    return f"{period}{row:04d}"


def _get_client_or_404(db: Session, client_id: str) -> Client:
    client = db.scalar(
        select(Client).options(selectinload(Client.contacts)).where(Client.id == client_id)
    )
    if not client:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Client not found.")
    return client


@router.post("", response_model=ClientOut, status_code=status.HTTP_201_CREATED)
def create_client(payload: ClientCreate, db: Session = Depends(get_db)):
    if db.scalar(select(Client).where(Client.cnpj == payload.cnpj)):
        raise HTTPException(status.HTTP_409_CONFLICT, "A client with this CNPJ already exists.")

    client = Client(
        code=_next_client_code(db),
        **payload.model_dump(exclude={"contacts"}),
        contacts=[ClientContact(**contact.model_dump()) for contact in payload.contacts],
    )
    db.add(client)
    db.commit()
    db.refresh(client)
    return client


@router.get("", response_model=list[ClientOut])
def list_clients(search: str | None = None, db: Session = Depends(get_db)):
    stmt = select(Client).options(selectinload(Client.contacts))
    if search:
        term = f"%{search.strip()}%"
        stmt = stmt.where(
            or_(Client.legal_name.ilike(term), Client.cnpj.ilike(term), Client.code.ilike(term))
        )
    return db.scalars(stmt.order_by(Client.created_at.desc())).all()


@router.get("/{client_id}", response_model=ClientOut)
def get_client(client_id: str, db: Session = Depends(get_db)):
    return _get_client_or_404(db, client_id)


@router.put("/{client_id}", response_model=ClientOut)
def update_client(client_id: str, payload: ClientUpdate, db: Session = Depends(get_db)):
    client = _get_client_or_404(db, client_id)

    conflict = db.scalar(
        select(Client).where(Client.cnpj == payload.cnpj, Client.id != client.id)
    )
    if conflict:
        raise HTTPException(status.HTTP_409_CONFLICT, "A client with this CNPJ already exists.")

    for field, value in payload.model_dump(exclude={"contacts"}).items():
        setattr(client, field, value)

    client.contacts = [ClientContact(**contact.model_dump()) for contact in payload.contacts]

    db.commit()
    db.refresh(client)
    return client


@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_client(client_id: str, db: Session = Depends(get_db)):
    client = _get_client_or_404(db, client_id)
    db.delete(client)
    db.commit()