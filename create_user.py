import argparse
import getpass
import re
from pydantic import TypeAdapter, EmailStr, ValidationError
from sqlalchemy import select
from app.db import Session
from app.models import User
from app.security import hash_pwd

def main():
    ap = argparse.ArgumentParser(description="Create an Approva user")
    ap.add_argument("--username", required=True)
    ap.add_argument("--email", required=True)
    ap.add_argument("--role", choices=["requester", "approver", "admin"], default="requester")
    args = ap.parse_args()
    if not re.fullmatch(r"[a-zA-Z0-9_.-]{3,40}", args.username):
        ap.error("Username must be 3-40 characters: letters, numbers, dot, underscore or hyphen")
    try:
        args.email = str(TypeAdapter(EmailStr).validate_python(args.email))
    except ValidationError:
        ap.error("Enter a valid email address")
    pwd = getpass.getpass("Password (min 12 characters): ")
    if len(pwd) < 12:
        ap.error("Password must be at least 12 characters")
    with Session() as db:
        exists = db.scalar(select(User).where((User.username == args.username) | (User.email == args.email)))
        if exists:
            ap.error("Username or email already exists")
        db.add(User(username=args.username, email=args.email, role=args.role, pwd=hash_pwd(pwd)))
        db.commit()
    print(f"Created {args.role} user: {args.username}")

if __name__ == "__main__":
    main()
