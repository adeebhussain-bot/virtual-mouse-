"""
Gesture Data Collection Script
Collects hand landmark data for training an AI gesture classifier.

Usage:
1. Run this script
2. Press 1-7 to select a gesture label
3. Press 'S' to start/stop collecting data
4. Make the gesture while data collection is active
5. Press ESC to exit
"""

import cv2
import mediapipe as mp
import numpy as np
import math
import csv
import os

# --------------- Setup & Initialization ---------------

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

# Define gesture labels
GESTURES = {
    1: "MOVE_CURSOR",      # Index finger up
    2: "LEFT_CLICK",       # Pinch
    3: "RIGHT_CLICK",      # Index + Middle up
    4: "SCROLL",           # Open Palm
    5: "DRAWING",          # Pinky up only
    6: "COPY_CTRL_C",      # Ring + Pinky
    7: "PASTE_CTRL_V"      # Thumb + Ring + Pinky
}

# CSV file setup
CSV_FILE = 'gesture_data.csv'
header = ['label'] + [f'x{i}' for i in range(21)] + [f'y{i}' for i in range(21)]

# Create CSV file and write header (append if exists)
file_exists = os.path.exists(CSV_FILE)
with open(CSV_FILE, 'a', newline='') as f:
    writer = csv.writer(f)
    if not file_exists:
        writer.writerow(header)

print("=" * 60)
print("AI Model Data Collection Mode")
print("=" * 60)
print("Instructions:")
print("  1-7: Select Gesture Label")
print("  S: Start/Stop Data Collection")
print("  R: Reset current label")
print("  ESC: Exit")
print("\nTips:")
print("  - Ensure hand is detected before collecting")
print("  - Collect multiple samples for each gesture")
print("  - Vary hand positions and angles")
print("  - Aim for 50-100 samples per gesture")
print("=" * 60 + "\n")

current_label = 0  # 0 means no label selected
is_collecting = False
data_counter = 0
total_samples = 0

# --- Normalization Function ---

def normalize_landmarks(handLms, w, h):
    """
    Normalizes landmarks relative to the wrist (L0) and scales them.
    This must match the normalization in the main program.
    """
    if not handLms:
        return None
        
    lm = handLms.landmark
    
    # 1. Coordinate Extraction (convert to pixel coordinates)
    lm_list = []
    for landmark in lm:
        lm_list.extend([landmark.x * w, landmark.y * h])
    
    # 2. Translation (Anchor to Wrist - L0)
    wrist_x, wrist_y = lm_list[0], lm_list[1]
    translated_x = [(lm_list[i] - wrist_x) for i in range(0, 42, 2)]
    translated_y = [(lm_list[i+1] - wrist_y) for i in range(0, 42, 2)]
    
    # 3. Scaling (Normalize by distance between Wrist L0 and Middle MCP L9)
    dist = math.hypot(lm_list[18] - wrist_x, lm_list[19] - wrist_y)
    
    # Handle zero division
    if dist == 0:
        return None
        
    scaled_x = [x / dist for x in translated_x]
    scaled_y = [y / dist for y in translated_y]
    
    # Return normalized features: [x0, x1, ..., x20, y0, y1, ..., y20]
    return scaled_x + scaled_y

# --- Main Collection Loop ---

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    frame = cv2.flip(frame, 1)
    h, w, c = frame.shape
    
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb_frame)
    
    # Status text
    status_text = f"Label: {GESTURES.get(current_label, 'NONE')}"
    
    if result.multi_hand_landmarks:
        handLms = result.multi_hand_landmarks[0]
        mp_draw.draw_landmarks(frame, handLms, mp_hands.HAND_CONNECTIONS)
        
        normalized_features = normalize_landmarks(handLms, w, h)
        
        # Collect data if conditions are met
        if normalized_features and is_collecting and current_label != 0:
            # Save data to CSV
            row = [current_label] + normalized_features
            with open(CSV_FILE, 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(row)
            data_counter += 1
            total_samples += 1
            status_text += f" | Collecting: {data_counter} samples"
            # Red collection indicator
            cv2.circle(frame, (w - 50, 50), 20, (0, 0, 255), -1)
        elif not is_collecting:
            status_text += f" | Ready (Total: {total_samples} samples)"
    else:
        status_text += " | No hand detected"
    
    # Display status
    color = (0, 255, 0) if is_collecting else (255, 255, 0)
    cv2.putText(frame, status_text, (10, h - 20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
    
    # Display instructions
    cv2.putText(frame, "1-7: Select Label | S: Start/Stop | ESC: Exit",
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    cv2.imshow("Data Collection", frame)
    
    key = cv2.waitKey(1) & 0xFF
    
    if key == 27:  # ESC
        break
    
    # Label Selection (1-7)
    if ord('1') <= key <= ord('7'):
        current_label = int(chr(key))
        data_counter = 0
        print(f"Selected Gesture: {GESTURES[current_label]} (Label {current_label})")
    
    # Start/Stop Collection
    elif key == ord('s') or key == ord('S'):
        if current_label == 0:
            print("Please select a label (1-7) first!")
        else:
            is_collecting = not is_collecting
            data_counter = 0
            status = "STARTED" if is_collecting else "STOPPED"
            print(f"Collection {status} for {GESTURES[current_label]}")
    
    # Reset label
    elif key == ord('r') or key == ord('R'):
        current_label = 0
        is_collecting = False
        data_counter = 0
        print("Label reset")

# Cleanup
cap.release()
cv2.destroyAllWindows()
print(f"\nData collection finished.")
print(f"Total samples collected: {total_samples}")
print(f"Data saved to: {CSV_FILE}")
print("\nNext step: Run 'train_gesture_model.py' to train the AI model.")

