from sqlalchemy import select, func
from .models import Application
from .schemas import ApplicationInput, Status

def get_one(db, application_id):
    return db.get(Application, application_id)

def list_all(db, status=None, company=None):
    query = select(Application)
    if status is not None:
        query = query.where(Application.status == status.value)
    if company:
        query = query.where(Application.company.icontains(company, autoescape=True))
    return db.scalars(query.order_by(Application.date_applied.desc(), Application.id.desc())).all()

def values(data: ApplicationInput):
    # Pydantic serializes HttpUrl and Enum for SQLAlchemy.
    v = data.model_dump()
    v["status"] = data.status.value
    v["job_link"] = str(data.job_link) if data.job_link else None
    return v

def create(db, data):
    item = Application(**values(data))
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

def update(db, item, data):
    for key, value in values(data).items():
        setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return item

def counts(db):
    result = {s.value: 0 for s in Status}
    for status, count in db.execute(select(Application.status, func.count()).group_by(Application.status)):
        result[status] = count
    return {"total": sum(result.values()), **result}
