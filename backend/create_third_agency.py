from sqlalchemy.orm import Session

from app.database.connection import engine
from app.models.agency import Agency
from app.models.agency_membership import AgencyMembership
from app.models.user import User

ADMIN_EMAIL = "lakshyarajsingh6880@gmail.com"

with Session(engine) as db:
    admin = db.query(User).filter(User.email == ADMIN_EMAIL).first()

    if admin is None:
        raise ValueError("Admin user not found")

    agency = Agency(name="Fresher Third Agency")
    db.add(agency)
    db.flush()

    db.add(
        AgencyMembership(
            agency_id=agency.id,
            user_id=admin.id,
            role="agency_admin",
        )
    )

    db.commit()
    print("Third agency created.")
    print("Agency ID:", agency.id)
    