import os
import cv2
import pandas as pd
from deepface import DeepFace

class FaceEngine:
    def __init__(self, db_path="data/faces", model_name="ArcFace", detector_backend="opencv"):
        """
        Initialize the Face Engine.
        :param db_path: Path to the folder containing user images.
        :param model_name: The recognition model (ArcFace is accurate and fast).
        :param detector_backend: How we find the face (opencv is fast, retinaface is accurate).
        """
        self.db_path = db_path
        self.model_name = model_name
        self.detector_backend = detector_backend
        
        # Ensure database directory exists
        if not os.path.exists(self.db_path):
            os.makedirs(self.db_path)
            print(f"[INFO] Created database directory at {self.db_path}")

    def register_user(self, user_id, image):
        """
        Saves a user's image to the database folder.
        :param user_id: Unique ID or Name of the person (e.g., "John_Doe").
        :param image: The cv2 image object (numpy array).
        :return: Boolean success status.
        """
        try:
            # Create a folder for this specific user
            user_folder = os.path.join(self.db_path, user_id)
            if not os.path.exists(user_folder):
                os.makedirs(user_folder)
            
            # Save the image as 0.jpg (we can add more later)
            file_path = os.path.join(user_folder, "0.jpg")
            cv2.imwrite(file_path, image)
            print(f"[SUCCESS] User {user_id} registered successfully.")
            
            # Delete the DeepFace pickle file to force a refresh of the database
            # (DeepFace creates a .pkl file to speed up searches; we must delete it when adding new users)
            pkl_path = os.path.join(self.db_path, f"representations_{self.model_name}.pkl")
            if os.path.exists(pkl_path):
                os.remove(pkl_path)
                
            return True
        except Exception as e:
            print(f"[ERROR] Failed to register user: {e}")
            return False

    def recognize_face(self, img_path_or_array):
        """
        Scans the database to find a match for the given image.
        :param img_path_or_array: Path to image or cv2 image array.
        :return: (Name of User, Confidence Score) or (None, None) if no match.
        """
        try:
            # DeepFace.find searches the db_path for the input image
            # enforce_detection=False allows it to run even if face is blurry (we handle that later)
            results = DeepFace.find(
                img_path=img_path_or_array,
                db_path=self.db_path,
                model_name=self.model_name,
                detector_backend=self.detector_backend,
                distance_metric="cosine",
                enforce_detection=False,
                silent=True
            )

            # DeepFace returns a list of DataFrames. We take the first one.
            if len(results) > 0:
                df = results[0]
                if not df.empty:
                    # Get the matched file path (e.g., "data/faces/John_Doe/0.jpg")
                    matched_identity = df.iloc[0]["identity"]
                    
                    # Extract the folder name (User ID) from the path
                    # Windows paths use \, Linux/Mac use /
                    user_id = os.path.basename(os.path.dirname(matched_identity))
                    
                    # metric is the distance (lower is better for cosine)
                    distance = df.iloc[0]["distance"] 
                    
                    return user_id, distance
            
            return None, None

        except Exception as e:
            # If any error occurs (e.g., no face detected), return None
            # print(f"[DEBUG] Recognition error: {e}") 
            return None, None