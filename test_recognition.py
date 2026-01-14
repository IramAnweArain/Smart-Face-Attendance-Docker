import os
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
os.environ["TF_USE_LEGACY_KERAS"] = "1"  # <--- THIS IS THE FIX

import cv2
import pandas as pd
from deepface import DeepFace
# ... rest of the code remains the same

import cv2
from src.core.face_engine import FaceEngine

# Initialize the engine
engine = FaceEngine()

print("--- STARTING RECOGNITION TEST ---")
print("Note: First run will download 'ArcFace' weights. This may take a minute.")

# 1. Load the image we just put in the folder (Simulating a camera feed)
# Make sure this path matches the photo you put in data/faces/Test_User/
test_img_path = "data/faces/Test_User/0.jpg" 

img = cv2.imread(test_img_path)

if img is None:
    print(f"Error: Could not read image at {test_img_path}")
    print("Did you remember to put a selfie in 'data/faces/Test_User/'?")
else:
    # 2. Run recognition
    user, distance = engine.recognize_face(img)

    if user:
        print(f"RESULT: Match Found! User: {user} (Distance: {distance:.4f})")
    else:
        print("RESULT: No match found.")

print("--- TEST FINISHED ---")