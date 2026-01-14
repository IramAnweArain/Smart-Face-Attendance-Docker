import cv2
import mediapipe as mp
import math
import time

class LivenessDetector:
    def __init__(self):
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        # Landmark indices for Left and Right eyes
        self.LEFT_EYE = [362, 385, 387, 263, 373, 380]
        self.RIGHT_EYE = [33, 160, 158, 133, 153, 144]
        
        # State variables
        self.blink_count = 0
        self.eye_closed = False

    def _euclidean_dist(self, point1, point2):
        x1, y1 = point1.ravel()
        x2, y2 = point2.ravel()
        return math.sqrt((x2 - x1)**2 + (y2 - y1)**2)

    def _calculate_ear(self, landmarks, indices, img_w, img_h):
        """Calculate Eye Aspect Ratio (EAR)"""
        # Get coordinates of the 6 landmarks for the eye
        coords = []
        for idx in indices:
            lm = landmarks[idx]
            coords.append(pd_point := list(map(int, [lm.x * img_w, lm.y * img_h])))
            
        import numpy as np
        coords = np.array(coords)

        # Vertical distances
        v1 = np.linalg.norm(coords[1] - coords[5])
        v2 = np.linalg.norm(coords[2] - coords[4])
        
        # Horizontal distance
        h = np.linalg.norm(coords[0] - coords[3])
        
        # EAR Formula
        ear = (v1 + v2) / (2.0 * h)
        return ear

    def detect_liveness(self, frame):
        """
        Returns: (is_alive: bool, frame_with_drawings, info_text)
        """
        img_h, img_w, _ = frame.shape
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)
        
        is_blinking = False
        message = "Look at camera"

        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:
                # 1. Calculate EAR for both eyes
                left_ear = self._calculate_ear(face_landmarks.landmark, self.LEFT_EYE, img_w, img_h)
                right_ear = self._calculate_ear(face_landmarks.landmark, self.RIGHT_EYE, img_w, img_h)
                
                avg_ear = (left_ear + right_ear) / 2.0

                # 2. Logic: EAR < 0.25 usually means eyes are closed
                if avg_ear < 0.25:
                    self.eye_closed = True
                    message = "Eyes Closed"
                else:
                    # If eyes were closed and now open -> BLINK!
                    if self.eye_closed:
                        self.blink_count += 1
                        self.eye_closed = False
                    message = "Eyes Open"

                # Visual Feedback
                cv2.putText(frame, f"Blinks: {self.blink_count}", (10, 30), 
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.putText(frame, f"EAR: {avg_ear:.2f}", (10, 60), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

        # Return True only if user has blinked at least once
        return (self.blink_count > 0), frame, message