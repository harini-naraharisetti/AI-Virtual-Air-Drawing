import os
import urllib.request
import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

class HandTracker:
    # Defining the connections between landmarks (representing the bones of the hand)
    HAND_CONNECTIONS = [
        (0, 1), (1, 2), (2, 3), (3, 4),        # Thumb
        (0, 5), (5, 6), (6, 7), (7, 8),        # Index
        (9, 10), (10, 11), (11, 12),           # Middle
        (13, 14), (14, 15), (15, 16),          # Ring
        (0, 17), (17, 18), (18, 19), (19, 20), # Pinky
        (5, 9), (9, 13), (13, 17)              # Palm base connections
    ]

    def __init__(self):
        # We need a hand landmarker model file
        self.model_path = os.path.join(os.path.dirname(__file__), "hand_landmarker.task")
        
        if not os.path.exists(self.model_path):
            print("Downloading Hand Landmarker model file (approx. 15MB)...")
            url = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
            urllib.request.urlretrieve(url, self.model_path)
            print("Model downloaded successfully!")

        base_options = python.BaseOptions(model_asset_path=self.model_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.IMAGE,
            num_hands=1,
            min_hand_detection_confidence=0.7,
            min_hand_presence_confidence=0.7
        )
        self.detector = vision.HandLandmarker.create_from_options(options)

    def find_hands(self, img):
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
        results = self.detector.detect(mp_image)
        return results

    def draw_hands(self, img, hand_landmarks):
        h, w, _ = img.shape
        
        # Draw lines connecting the landmarks
        for start_idx, end_idx in self.HAND_CONNECTIONS:
            pt1 = hand_landmarks[start_idx]
            pt2 = hand_landmarks[end_idx]
            x1, y1 = int(pt1.x * w), int(pt1.y * h)
            x2, y2 = int(pt2.x * w), int(pt2.y * h)
            cv2.line(img, (x1, y1), (x2, y2), (0, 255, 0), 2)

        # Draw red circles at each landmark
        for lm in hand_landmarks:
            cx, cy = int(lm.x * w), int(lm.y * h)
            cv2.circle(img, (cx, cy), 5, (0, 0, 255), cv2.FILLED)