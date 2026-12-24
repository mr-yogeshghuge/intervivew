import os
from typing import Generator
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, ForeignKey, Integer, String, Text, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship, sessionmaker

url = os.getenv("DATABASE_URL", "sqlite:///./intervivew.db")
if url.startswith("postgres://"): url = url.replace("postgres://", "postgresql+psycopg://", 1)
elif url.startswith("postgresql://"): url = url.replace("postgresql://", "postgresql+psycopg://", 1)
engine = create_engine(url, connect_args={"check_same_thread": False} if url.startswith("sqlite") else {}, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
class Base(DeclarativeBase): pass
class Interview(Base):
    __tablename__ = "interviews"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(160))
    role: Mapped[str] = mapped_column(String(120))
    level: Mapped[str] = mapped_column(String(40), default="Intermediate")
    questions: Mapped[list["Question"]] = relationship(back_populates="interview", cascade="all, delete-orphan")
class Question(Base):
    __tablename__ = "questions"
    id: Mapped[int] = mapped_column(primary_key=True)
    interview_id: Mapped[int] = mapped_column(ForeignKey("interviews.id", ondelete="CASCADE"))
    prompt: Mapped[str] = mapped_column(Text)
    interview: Mapped[Interview] = relationship(back_populates="questions")
class Submission(Base):
    __tablename__ = "submissions"
    id: Mapped[int] = mapped_column(primary_key=True)
    interview_id: Mapped[int] = mapped_column(ForeignKey("interviews.id"))
    candidate_name: Mapped[str] = mapped_column(String(120))
    answer: Mapped[str] = mapped_column(Text)
Base.metadata.create_all(engine)
app = FastAPI(title="Intervivew API", version="0.1.0")
origins = [x.strip() for x in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",") if x.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
def db() -> Generator[Session, None, None]:
    session = SessionLocal()
    try: yield session
    finally: session.close()
class InterviewIn(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    role: str = Field(min_length=2, max_length=120)
    level: str = "Intermediate"
    questions: list[str] = []
class SubmissionIn(BaseModel):
    candidate_name: str = Field(min_length=2, max_length=120)
    answer: str = Field(min_length=1, max_length=12000)
@app.get("/health")
def health(): return {"status": "ok", "service": "intervivew-api"}
@app.get("/api/interviews")
def list_interviews(s: Session = Depends(db)):
    rows = s.scalars(select(Interview).order_by(Interview.id.desc())).all()
    return [{"id": i.id, "title": i.title, "role": i.role, "level": i.level, "questions": [{"id": q.id, "prompt": q.prompt} for q in i.questions]} for i in rows]
@app.post("/api/interviews", status_code=201)
def create_interview(data: InterviewIn, s: Session = Depends(db)):
    item = Interview(title=data.title, role=data.role, level=data.level)
    item.questions = [Question(prompt=q.strip()) for q in data.questions if q.strip()]
    s.add(item); s.commit(); s.refresh(item)
    return {"id": item.id, "title": item.title, "role": item.role, "level": item.level, "questions": [{"id": q.id, "prompt": q.prompt} for q in item.questions]}
@app.post("/api/interviews/{interview_id}/submissions", status_code=201)
def submit(interview_id: int, data: SubmissionIn, s: Session = Depends(db)):
    if not s.get(Interview, interview_id): raise HTTPException(404, "Interview not found")
    item = Submission(interview_id=interview_id, candidate_name=data.candidate_name, answer=data.answer)
    s.add(item); s.commit(); s.refresh(item)
    return {"id": item.id, "status": "received", "notice": "Human review required; no AI score is generated."}
@app.get("/api/interviews/{interview_id}/submissions")
def submissions(interview_id: int, s: Session = Depends(db)):
    if not s.get(Interview, interview_id): raise HTTPException(404, "Interview not found")
    rows = s.scalars(select(Submission).where(Submission.interview_id == interview_id)).all()
    return [{"id": x.id, "candidate_name": x.candidate_name, "answer": x.answer} for x in rows]
