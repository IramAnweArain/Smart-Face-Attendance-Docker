from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import cv2
import numpy as np
import shutil
import os
import sys
from datetime import datetime

# Path setup
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from src.core.face_engine import FaceEngine
from src.core.liveness import LivenessDetector
from src.database.database import SessionLocal, create_log, init_db

app = FastAPI(title="Smart Attendance System")

# Initialize Engines
face_engine = FaceEngine()
liveness_detector = LivenessDetector()

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def load_image_into_numpy(image_file):
    try:
        file_bytes = np.frombuffer(image_file.file.read(), np.uint8)
        img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        return img
    except Exception:
        return None

@app.on_event("startup")
def on_startup():
    init_db()  # Ensure DB is created on startup

@app.get("/")
def home():
    return {"message": "Smart Attendance API with Database is Running!"}

@app.post("/register/")
async def register_user(user_id: str = Form(...), file: UploadFile = File(...)):
    img = load_image_into_numpy(file)
    if img is None:
        raise HTTPException(status_code=400, detail="Invalid image file")

    success = face_engine.register_user(user_id, img)
    if success:
        return {"status": "success", "user_id": user_id}
    else:
        raise HTTPException(status_code=500, detail="Failed to register")

@app.post("/mark_attendance/")
async def mark_attendance(file: UploadFile = File(...), db: Session = Depends(get_db)):
    img = load_image_into_numpy(file)
    if img is None:
        raise HTTPException(status_code=400, detail="Invalid image file")

    # 1. Liveness Check
    is_alive, _, message = liveness_detector.detect_liveness(img)
    
    # 2. Recognize Face
    user, distance = face_engine.recognize_face(img)
    
    if user:
        # 3. Determine "Late" Status (Example: After 9:30 AM is late)
        current_time = datetime.now()
        is_late = current_time.hour > 9 or (current_time.hour == 9 and current_time.minute > 30)
        status = "Late" if is_late else "On Time"

        # 4. SAVE TO DATABASE
        create_log(db, user_id=user, status=status, liveness="Passed" if is_alive else "Failed")

        return {
            "status": "success",
            "user_id": user,
            "attendance_status": status,
            "message": "Attendance Recorded in DB"
        }
    else:
        return {"status": "unknown", "message": "Face not recognized"}