import cv2
from src.core.liveness import LivenessDetector

def main():
    cap = cv2.VideoCapture(0) # 0 is usually the default webcam
    detector = LivenessDetector()

    print("--- STARTING LIVENESS TEST ---")
    print("Instructions: Look at the camera and BLINK.")
    print("Press 'q' to quit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        is_alive, frame, message = detector.detect_liveness(frame)

        # Show status
        if is_alive:
            cv2.putText(frame, "LIVENESS CONFIRMED!", (10, 100), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 3)

        cv2.imshow("Liveness Test", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()