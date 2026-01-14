from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.orm import sessionmaker, declarative_base
from datetime import datetime

# 1. Setup Database Connection (creates a file named 'attendance.db' in the root)
DATABASE_URL = "sqlite:///./attendance.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 2. Define the Table Schema
class AttendanceLog(Base):
    __tablename__ = "attendance_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True)
    timestamp = Column(DateTime, default=datetime.now)
    status = Column(String)  # "On Time", "Late", "Unknown"
    liveness_score = Column(String) # "Passed" or "Failed"

# 3. Create the Tables
def init_db():
    Base.metadata.create_all(bind=engine)

# 4. Helper Function to Add a Record
def create_log(db, user_id, status, liveness):
    db_log = AttendanceLog(user_id=user_id, status=status, liveness_score=liveness)
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return db_log