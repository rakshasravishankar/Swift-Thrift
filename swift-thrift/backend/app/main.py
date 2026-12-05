import csv
import hashlib
import hmac
import io
import os
import secrets
import uuid
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Literal

from fastapi import Depends, FastAPI, Header, HTTPException, UploadFile
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy import select

from .db import Base, Item, Sale, Session, User, engine
from .profit import net_profit, summarize

Category = Literal["clothing", "shoes", "electronics", "home", "books", "other"]
MAX_CENTS = 100_000_000
UPLOADS = Path(os.getenv("UPLOAD_DIR", "uploads"))
UPLOADS.mkdir(parents=True, exist_ok=True)
Base.metadata.create_all(engine)
app = FastAPI(title="Thrift Flip Ledger")
app.mount("/api/uploads", StaticFiles(directory=UPLOADS), name="uploads")


def get_db():
    with Session() as db:
        yield db


def sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def hash_password(password: str, salt: str) -> str:
    return salt + "$" + hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 600_000).hex()


def current_user(authorization: str = Header(""), db=Depends(get_db)) -> User:
    token = authorization.removeprefix("Bearer ")
    user = db.scalar(select(User).where(User.token_hash == sha(token))) if token else None
    if not user:
        raise HTTPException(401, "Please log in")
    return user


class Credentials(BaseModel):
    email: str = Field(pattern=r"^\S+@\S+\.\S+$")
    password: str = Field(min_length=8, max_length=200)


class ItemIn(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    category: Category
    source: str = Field(min_length=1, max_length=100)
    cost: int = Field(ge=0, le=MAX_CENTS)
    acquired: date


class SaleIn(BaseModel):
    platform: str = Field(min_length=1, max_length=50)
    price: int = Field(ge=0, le=MAX_CENTS)
    fees: int = Field(0, ge=0, le=MAX_CENTS)
    shipping_charged: int = Field(0, ge=0, le=MAX_CENTS)
    shipping_paid: int = Field(0, ge=0, le=MAX_CENTS)
    supplies: int = Field(0, ge=0, le=MAX_CENTS)
    sold: date


def issue_token(user: User, db) -> dict:
    token = secrets.token_urlsafe(32)
    user.token_hash = sha(token)
    db.commit()
    return {"token": token}


@app.post("/api/register")
def register(body: Credentials, db=Depends(get_db)):
    email = body.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(409, "Email already registered")
    user = User(email=email, password_hash=hash_password(body.password, secrets.token_hex(16)))
    db.add(user)
    return issue_token(user, db)


@app.post("/api/login")
def login(body: Credentials, db=Depends(get_db)):
    user = db.scalar(select(User).where(User.email == body.email.lower()))
    if not user or not hmac.compare_digest(
            user.password_hash, hash_password(body.password, user.password_hash.split("$")[0])):
        raise HTTPException(401, "Wrong email or password")
    return issue_token(user, db)


def serialize(item: Item) -> dict:
    sale = item.sale and {k: getattr(item.sale, k) for k in SaleIn.model_fields}
    return {**{k: getattr(item, k) for k in ("id", "name", "category", "source", "cost", "acquired", "status")},
            "photo": item.photo and f"/api/uploads/{item.photo}", "sale": sale, "profit": net_profit(item)}


def all_items(user: User, db) -> list[Item]:
    return list(db.scalars(select(Item).where(Item.user_id == user.id).order_by(Item.id.desc())).unique())


def owned(item_id: int, user=Depends(current_user), db=Depends(get_db)) -> Item:
    item = db.get(Item, item_id)
    if not item or item.user_id != user.id:
        raise HTTPException(404, "Item not found")
    return item


@app.get("/api/items")
def list_items(user=Depends(current_user), db=Depends(get_db)):
    return [serialize(i) for i in all_items(user, db)]


@app.post("/api/items", status_code=201)
def create_item(body: ItemIn, user=Depends(current_user), db=Depends(get_db)):
    item = Item(user_id=user.id, **body.model_dump())
    db.add(item)
    db.commit()
    return serialize(item)


@app.delete("/api/items/{item_id}", status_code=204)
def delete_item(item=Depends(owned), db=Depends(get_db)):
    if item.photo:
        (UPLOADS / item.photo).unlink(missing_ok=True)
    db.delete(item)
    db.commit()


@app.post("/api/items/{item_id}/list")
def mark_listed(item=Depends(owned), db=Depends(get_db)):
    if item.status != "bought":
        raise HTTPException(409, "Only bought items can be listed")
    item.status = "listed"
    db.commit()
    return serialize(item)


@app.post("/api/items/{item_id}/sale")
def record_sale(body: SaleIn, item=Depends(owned), db=Depends(get_db)):
    if item.sale:
        raise HTTPException(409, "Item already has a sale")
    if body.sold < item.acquired:
        raise HTTPException(422, "Sale date is before purchase date")
    item.sale = Sale(**body.model_dump())
    item.status = "sold"
    db.commit()
    return serialize(item)


@app.post("/api/items/{item_id}/return")
def mark_returned(item=Depends(owned), db=Depends(get_db)):
    if item.status != "sold":
        raise HTTPException(409, "Only sold items can be returned")
    item.status = "returned"
    db.commit()
    return serialize(item)


@app.post("/api/items/{item_id}/photo")
def upload_photo(file: UploadFile, item=Depends(owned), db=Depends(get_db)):
    data = file.file.read(5_000_001)
    if len(data) > 5_000_000:
        raise HTTPException(413, "Photo must be under 5 MB")
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        ext = "png"
    elif data.startswith(b"\xff\xd8\xff"):
        ext = "jpg"
    else:
        raise HTTPException(415, "Photo must be PNG or JPEG")
    if item.photo:
        (UPLOADS / item.photo).unlink(missing_ok=True)
    item.photo = f"{uuid.uuid4().hex}.{ext}"
    (UPLOADS / item.photo).write_bytes(data)
    db.commit()
    return serialize(item)


@app.get("/api/dashboard")
def dashboard(user=Depends(current_user), db=Depends(get_db)):
    items = all_items(user, db)
    return {
        "profit": sum(net_profit(i) or 0 for i in items),
        "unsold_cost": sum(i.cost for i in items if i.status != "sold"),
        "items": len(items),
        "category": summarize(items, lambda i: i.category),
        "source": summarize(items, lambda i: i.source),
        # Platform only exists once sold, so sell-through is not meaningful there.
        "platform": summarize(items, lambda i: i.sale.platform if i.sale else None),
    }


COLUMNS = ["name", "category", "source", "cost", "acquired"]


def safe_cell(text: str) -> str:
    """Stop spreadsheets from running a cell as a formula."""
    return "'" + text if text.startswith(("=", "+", "-", "@")) else text


@app.get("/api/export.csv")
def export_csv(user=Depends(current_user), db=Depends(get_db)):
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(COLUMNS + ["status", "profit"])
    for i in all_items(user, db):
        profit = net_profit(i)
        writer.writerow([safe_cell(i.name), i.category, safe_cell(i.source), f"{i.cost / 100:.2f}",
                         i.acquired, i.status, "" if profit is None else f"{profit / 100:.2f}"])
    return Response(out.getvalue(), media_type="text/csv")


@app.post("/api/import")
def import_csv(file: UploadFile, user=Depends(current_user), db=Depends(get_db)):
    """All or nothing: one bad row rejects the whole file. Imports purchases only."""
    raw = file.file.read(1_000_001)
    if len(raw) > 1_000_000:
        raise HTTPException(413, "CSV must be under 1 MB")
    try:
        reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    except UnicodeDecodeError:
        raise HTTPException(422, "CSV must be UTF-8")
    if not set(COLUMNS) <= set(reader.fieldnames or []):
        raise HTTPException(422, f"CSV needs columns: {', '.join(COLUMNS)}")
    count = 0
    for line, row in enumerate(reader, start=2):
        try:
            cents = Decimal(row["cost"]) * 100
            if cents != cents.to_integral_value():
                raise ValueError("too many decimal places")
            body = ItemIn(**{**{k: row[k] for k in COLUMNS}, "cost": int(cents)})
        except (ValueError, TypeError, InvalidOperation, OverflowError):
            raise HTTPException(422, f"Invalid data on line {line}")
        db.add(Item(user_id=user.id, **body.model_dump()))
        count += 1
    db.commit()
    return {"imported": count}
