from datetime import date
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session
from .ai import analyze_complaint
from .database import Base, engine, get_db
from .models import Complaint
from .schemas import AIAnalysis, ComplaintCreate, ComplaintOut, ComplaintUpdate

app = FastAPI(title="AIVOA Complaint Intelligence API")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_methods=["*"], allow_headers=["*"])

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    db = next(get_db())
    try:
        if not db.scalar(select(Complaint.id).limit(1)):
            db.add_all([
                Complaint(complaint_no="CC-2026-001", product_name="Paracetamol 500 mg Tablets", batch_no="PCM-24A91", customer_name="MediCare Distributors", country="India", received_date=str(date.today()), source="Email", status="Under Triage", severity="High", category="Packaging defect", description="Several blister pockets are open and tablets are exposed in a carton received by our pharmacy."),
                Complaint(complaint_no="CC-2026-002", product_name="Amoxicillin 250 mg Capsules", batch_no="AMX-7710", customer_name="NorthStar Pharmacy", country="United Kingdom", received_date=str(date.today()), source="Portal", status="Investigation", severity="Medium", category="Product appearance", description="Customer reports a few capsules have darker spots than the rest of the strip."),
            ])
            db.commit()
    finally: db.close()

def item_or_404(complaint_id: int, db: Session):
    item = db.get(Complaint, complaint_id)
    if not item: raise HTTPException(404, "Complaint not found")
    return item

@app.get("/health")
def health(): return {"status": "ok"}

@app.get("/complaints", response_model=list[ComplaintOut])
def list_complaints(db: Session = Depends(get_db)):
    return db.scalars(select(Complaint).order_by(Complaint.created_at.desc())).all()

@app.post("/complaints", response_model=ComplaintOut, status_code=201)
def create_complaint(payload: ComplaintCreate, db: Session = Depends(get_db)):
    item = Complaint(complaint_no=f"CC-{date.today().year}-{db.query(Complaint).count()+1:03d}", **payload.model_dump())
    db.add(item); db.commit(); db.refresh(item); return item

@app.patch("/complaints/{complaint_id}", response_model=ComplaintOut)
def update_complaint(complaint_id: int, payload: ComplaintUpdate, db: Session = Depends(get_db)):
    item = item_or_404(complaint_id, db)
    for key, value in payload.model_dump(exclude_none=True).items(): setattr(item, key, value)
    db.commit(); db.refresh(item); return item

@app.post("/complaints/{complaint_id}/analyze", response_model=AIAnalysis)
def analyze(complaint_id: int, db: Session = Depends(get_db)):
    item = item_or_404(complaint_id, db)
    result = analyze_complaint({"product_name": item.product_name, "batch_no": item.batch_no, "description": item.description})
    item.severity, item.category, item.status = result["severity"], result["category"], "Under Triage"
    item.ai_summary, item.ai_reasoning = result["summary"], result["reasoning"]
    db.commit(); return result
