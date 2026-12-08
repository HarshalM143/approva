from contextlib import asynccontextmanager
from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select, text
from sqlalchemy.orm import Session, selectinload
from .auth import current_user, roles
from .config import get_settings
from .db import Base, eng, get_db
from .models import User, Req, Hop, Log
from .schemas import LoginIn, TokenOut, UserOut, NewReq, Decision, ReqOut
from .security import check_pwd, make_token

cfg = get_settings()
cfg.validate_runtime()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Schema changes are applied only through Alembic, never implicitly at startup.
    yield


app = FastAPI(
    title="Approva API",
    version="1.0.0",
    docs_url="/docs" if cfg.docs_enabled else None,
    redoc_url="/redoc" if cfg.docs_enabled else None,
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=cfg.allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


def pack(row: Req) -> dict:
    return {
        "id": row.id, "title": row.title, "kind": row.kind, "amount": row.amount,
        "owner": row.owner.username, "status": row.status, "step": row.step,
        "total_steps": len(row.hops),
    }


def load_req(db: Session, rid: int, lock: bool = False) -> Req:
    stmt = select(Req).where(Req.id == rid).options(
        selectinload(Req.hops).selectinload(Hop.who),
        selectinload(Req.owner),
        selectinload(Req.logs).selectinload(Log.actor),
    )
    if lock and eng.dialect.name == "postgresql":
        stmt = stmt.with_for_update()
    row = db.scalar(stmt)
    if not row:
        raise HTTPException(404, "Request not found")
    return row


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/ready")
def ready(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ready", "database": "ok"}


@app.post("/auth/login", response_model=TokenOut)
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username == data.username))
    if not user or not user.active or not check_pwd(data.password, user.pwd):
        raise HTTPException(401, "Invalid username or password")
    return {"access_token": make_token(user.id)}


@app.get("/auth/me", response_model=UserOut)
def me(user: User = Depends(current_user)):
    return user


@app.get("/requests", response_model=list[ReqOut])
def list_reqs(db: Session = Depends(get_db), user: User = Depends(current_user)):
    stmt = select(Req).options(
        selectinload(Req.owner), selectinload(Req.hops).selectinload(Hop.who)
    ).order_by(Req.id.desc()).limit(200)
    if user.role != "admin":
        stmt = stmt.where((Req.owner_id == user.id) | (Req.id.in_(
            select(Hop.req_id).where(Hop.who_id == user.id)
        )))
    rows = db.scalars(stmt).unique().all()
    return [pack(x) for x in rows]


@app.post("/requests", response_model=ReqOut, status_code=201)
def make_req(data: NewReq, db: Session = Depends(get_db), user: User = Depends(roles("requester", "admin"))):
    if len(set(data.steps)) != len(data.steps):
        raise HTTPException(422, "Approval steps must be unique")
    people = db.scalars(select(User).where(User.username.in_(data.steps), User.active.is_(True))).all()
    by_name = {x.username: x for x in people}
    if len(by_name) != len(data.steps):
        raise HTTPException(422, "One or more approvers do not exist or are inactive")
    if user.username in data.steps:
        raise HTTPException(422, "Requester cannot approve their own request")
    if any(x.role not in ("approver", "admin") for x in people):
        raise HTTPException(422, "Every step must be assigned to an approver or admin")
    row = Req(title=data.title, kind=data.kind, amount=data.amount, owner_id=user.id)
    row.hops = [Hop(pos=i, who_id=by_name[name].id) for i, name in enumerate(data.steps)]
    row.logs = [Log(actor_id=user.id, action="created", note="Request submitted")]
    db.add(row)
    db.commit()
    row = load_req(db, row.id)
    return pack(row)


@app.get("/requests/{rid}", response_model=ReqOut)
def get_req(rid: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    row = load_req(db, rid)
    if user.role != "admin" and row.owner_id != user.id and not any(h.who_id == user.id for h in row.hops):
        raise HTTPException(403, "Not allowed to view this request")
    return pack(row)


@app.post("/requests/{rid}/decision", response_model=ReqOut)
def decide(rid: int, data: Decision, db: Session = Depends(get_db), user: User = Depends(roles("approver", "admin"))):
    try:
        row = load_req(db, rid, lock=True)
        if row.status != "pending":
            raise HTTPException(409, "Request is already closed")
        if row.step >= len(row.hops) or row.hops[row.step].who_id != user.id:
            raise HTTPException(403, "This request is not waiting for your decision")
        row.logs.append(Log(actor_id=user.id, action=data.action, note=data.note))
        if data.action == "reject":
            row.status = "rejected"
        elif row.step == len(row.hops) - 1:
            row.step += 1
            row.status = "approved"
        else:
            row.step += 1
        db.commit()
        return pack(load_req(db, rid))
    except Exception:
        db.rollback()
        raise


@app.get("/requests/{rid}/audit")
def audit(rid: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    row = load_req(db, rid)
    if user.role != "admin" and row.owner_id != user.id and not any(h.who_id == user.id for h in row.hops):
        raise HTTPException(403, "Not allowed to view this audit trail")
    return [
        {"actor": x.actor.username, "action": x.action, "note": x.note, "at": x.at.isoformat()}
        for x in row.logs
    ]
