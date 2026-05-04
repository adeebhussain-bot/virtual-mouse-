"""
Advanced Virtual Mouse using Hand Gestures with AI Model Support
AIML Mini-Project for B.Tech

This program uses OpenCV to capture webcam feed, MediaPipe to detect hand landmarks,
and PyAutoGUI to control the system mouse cursor based on hand gestures.

Features:
- Rule-based gesture detection (always available)
- AI model integration (optional, if model is trained)
- KNeighborsClassifier ML gesture classifier with template-based features
- Auto mode switching via ML classifier & heuristics
- Hand cursor + clicking + scrolling
- Noise reduction + low-light compensation
- Tkinter GUI dashboard
- Velocity tracking for gesture recognition

Gestures:
1. Index finger up only → Move cursor
2. Thumb + Index pinch → Left click (single click)
3. Thumb + Index pinch hold → Drag & Drop
4. Index + Middle fingers up → Right click
5. Open palm (4 fingers up) → Scroll mode
"""

from tokenize import Triple
import cv2
import mediapipe as mp
import numpy as np
import pyautogui
import math
import pickle
import os
import time
import subprocess
from collections import deque
from sklearn.neighbors import KNeighborsClassifier
try:
    from tkinter import Tk, Label, Button, StringVar
    TKINTER_AVAILABLE = True
except ImportError:
    TKINTER_AVAILABLE = False
    print("Warning: Tkinter not available. GUI dashboard will be disabled.")

# Try to load AI model (optional)
AI_ENABLED = False
model = None
try:
    if os.path.exists('gesture_classifier.pkl'):
        with open('gesture_classifier.pkl', 'rb') as f:
            model = pickle.load(f)
        AI_ENABLED = True
        print("[OK] AI Model (RandomForest) loaded successfully!")
except Exception as e:
    print(f"AI Model not available: {e}")
    print("Using rule-based gesture detection instead.")

# KNeighborsClassifier for template-based ML gesture classification
KNN_ENABLED = False
knn_classifier = KNeighborsClassifier(n_neighbors=3)
gesture_data = []   # Feature vectors for training
gesture_labels = [] # Labels for training
knn_trained = False

# --------------- GUI Dashboard (Tkinter) ---------------
gui_root = None
gui_status = None
gui_status_var = None

def init_gui():
    """Initialize Tkinter GUI dashboard"""
    global gui_root, gui_status, gui_status_var
    if TKINTER_AVAILABLE:
        try:
            gui_root = Tk()
            gui_root.title("Gesture Dashboard")
            gui_root.geometry("300x150")
            gui_root.resizable(False, False)
            
            # Status label
            gui_status_var = StringVar()
            gui_status_var.set("Mode: Menu")
            gui_status = Label(gui_root, textvariable=gui_status_var, 
                             font=("Arial", 14), bg="lightgray", 
                             padx=10, pady=10)
            gui_status.pack(fill="both", expand=True, padx=5, pady=5)
            
            # Update GUI in a separate thread to prevent blocking
            gui_root.update_idletasks()
            return True
        except Exception as e:
            print(f"GUI initialization failed: {e}")
            return False
    return False

def update_gui_status(mode_text):
    """Update GUI status display"""
    global gui_root, gui_status_var
    if TKINTER_AVAILABLE and gui_root is not None and gui_status_var is not None:
        try:
            gui_status_var.set(f"Mode: {mode_text}")
            gui_root.update_idletasks()
        except:
            pass

def destroy_gui():
    """Destroy GUI window"""
    global gui_root
    if TKINTER_AVAILABLE and gui_root is not None:
        try:
            gui_root.destroy()
        except:
            pass

# --------------- Setup & Initialization ---------------

# Initialize MediaPipe Hands solution
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=1,              # Only detect one hand
    min_detection_confidence=0.8,  # Minimum confidence for hand detection
    min_tracking_confidence=0.75   # Minimum confidence for hand tracking
)
mp_draw = mp.solutions.drawing_utils

# Get screen dimensions for mouse coordinate mapping
screen_width, screen_height = pyautogui.size()

# Initialize webcam capture
cap = cv2.VideoCapture(0)

# Set PyAutoGUI fail-safe (move mouse to corner to stop)
pyautogui.FAILSAFE = True
# Reduce delay for smoother mouse movement
pyautogui.PAUSE = 0.01

# Mode tracking
current_mode = "cursor"  # Modes: cursor, scroll

# Velocity tracking for gesture recognition
velocity_history = deque(maxlen=5)
prev_hand_position = None
prev_time = None

# --------------- State Variables for Gesture Control ---------------

right_click_done = False     # Flag to prevent spam right clicks
is_dragging = False          # Flag to track drag & drop state
prev_scroll_y = None         # Previous Y position for scroll reference
pinch_threshold = 35         # Distance threshold for pinch detection (in pixels)

# Lock screen
fist_start_time = None
LOCK_HOLD_TIME = 3.0  # seconds

# App switcher
last_wrist_x = None
last_wrist_y = None
SWIPE_THRESHOLD = 120  # pixels

# Volume/Media control debouncing
last_volume_action_time = 0
last_media_action_time = 0
ACTION_COOLDOWN = 0.5  # seconds between actions

# Keypad
last_keypress_time = 0
KEYPRESS_COOLDOWN = 0.3  # seconds

# Enhanced Keypad (with more keys)
KEYPAD_KEYS = [
    ["1", "2", "3", "F1"],
    ["4", "5", "6", "F2"],
    ["7", "8", "9", "F3"],
    ["⌫", "0", "⏎", "Esc"],
    ["Tab", "Space", "Ctrl", "Alt"]
]
KEYPAD_ORIGIN = (30, 150)
KEY_SIZE = 50
KEY_GAP = 8
KEYPAD_VISIBLE = True

# Smoothing for cursor movement
smooth_cursor_x = None
smooth_cursor_y = None
SMOOTHING_ALPHA = 0.4  # EMA filter coefficient (0-1, higher = less smoothing)
DEAD_ZONE_RADIUS = 5  # pixels - ignore movements smaller than this

# Zoom control
prev_pinch_distance = None
ZOOM_THRESHOLD = 15  # pixels change to trigger zoom
last_zoom_time = 0
ZOOM_COOLDOWN = 0.2

# Screenshot (double pinch)
last_pinch_time = 0
DOUBLE_PINCH_TIMEOUT = 0.5  # seconds
pinch_count = 0

# Window management
window_gesture_active = False
last_gesture_time = 0

# Gesture mapping (for AI model and KNN)
GESTURE_MAP = {
    1: "MOVE_CURSOR",
    2: "LEFT_CLICK_DRAG",
    3: "RIGHT_CLICK",
    4: "SCROLL_MODE",
    6: "COPY",
    7: "PASTE"
}

# Mode mapping for gesture-based mode switching
MODE_MAP = {
    "MOVE_CURSOR": "cursor",
    "LEFT_CLICK_DRAG": "cursor",
    "RIGHT_CLICK": "cursor",
    "SCROLL_MODE": "scroll",
    "COPY": "menu",
    "PASTE": "menu"
}

def switch_mode(predicted_mode):
    """Switch to new mode based on prediction"""
    global current_mode
    if predicted_mode in MODE_MAP:
        current_mode = MODE_MAP[predicted_mode]
        update_gui_status(predicted_mode)
    return current_mode

# --------------- Helper Functions ---------------

def enhance_frame(frame):
    """
    Enhance frame for low-light conditions using histogram equalization.
    Improves visibility in poor lighting conditions.
    """
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    v = cv2.equalizeHist(v)  # Apply histogram equalization to value channel
    hsv = cv2.merge((h, s, v))
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

def extract_knn_features(handLms):
    """
    Extract features for KNN classifier.
    Returns normalized feature vector relative to wrist (landmark 0).
    """
    if not handLms:
        return None
    
    lm = handLms.landmark
    pts = [(lm[i].x, lm[i].y) for i in range(21)]
    base = pts[0]  # Wrist as base point
    
    feat = []
    for p in pts:
        # Normalize relative to wrist
        feat.append(p[0] - base[0])
        feat.append(p[1] - base[1])
    
    return np.array(feat)

def train_knn_if_needed():
    """Train KNN classifier if we have enough data"""
    global knn_trained, KNN_ENABLED
    if not knn_trained and len(gesture_data) > 0:
        unique_labels = len(set(gesture_labels))
        if unique_labels >= 3 and len(gesture_data) >= 10:
            try:
                knn_classifier.fit(gesture_data, gesture_labels)
                knn_trained = True
                KNN_ENABLED = True
                print(f"[OK] KNN Classifier trained with {len(gesture_data)} samples")
            except Exception as e:
                print(f"KNN training error: {e}")

def calculate_velocity(curr_x, curr_y, curr_time):
    """
    Calculate hand velocity for gesture recognition.
    Returns velocity magnitude.
    """
    global prev_hand_position, prev_time, velocity_history
    
    if prev_hand_position is None or prev_time is None:
        prev_hand_position = (curr_x, curr_y)
        prev_time = curr_time
        return 0.0
    
    dt = curr_time - prev_time
    if dt <= 0:
        return 0.0
    
    dx = curr_x - prev_hand_position[0]
    dy = curr_y - prev_hand_position[1]
    velocity = math.sqrt(dx*dx + dy*dy) / dt if dt > 0 else 0.0
    
    velocity_history.append(velocity)
    prev_hand_position = (curr_x, curr_y)
    prev_time = curr_time
    
    # Return average velocity over recent history
    if len(velocity_history) > 0:
        return sum(velocity_history) / len(velocity_history)
    return 0.0

def get_finger_states(handLms):
    """
    Determines which fingers are extended (up) based on landmark positions.
    
    Logic: A finger is considered "up" if its tip (landmark) is above its PIP 
    (Proximal Interphalangeal) joint. For thumb, we compare x-coordinates 
    since it moves horizontally.
    
    Args:
        handLms: MediaPipe hand landmarks object
        
    Returns:
        List of 5 booleans [thumb, index, middle, ring, pinky]
        True = finger up, False = finger down
    """
    lm = handLms.landmark
    fingers = []
    
    # Thumb: Compare tip (4) and IP joint (3) x-coordinates
    # For right hand: thumb extended when tip.x < IP.x
    thumb_tip = lm[4]
    thumb_ip = lm[3]
    fingers.append(thumb_tip.x < thumb_ip.x)
    
    # Index finger: Compare tip (8) and PIP (6) y-coordinates
    index_tip = lm[8]
    index_pip = lm[6]
    fingers.append(index_tip.y < index_pip.y)
    
    # Middle finger: Compare tip (12) and PIP (10) y-coordinates
    middle_tip = lm[12]
    middle_pip = lm[10]
    fingers.append(middle_tip.y < middle_pip.y)
    
    # Ring finger: Compare tip (16) and PIP (14) y-coordinates
    ring_tip = lm[16]
    ring_pip = lm[14]
    fingers.append(ring_tip.y < ring_pip.y)
    
    # Pinky finger: Compare tip (20) and PIP (18) y-coordinates
    pinky_tip = lm[20]
    pinky_pip = lm[18]
    fingers.append(pinky_tip.y < pinky_pip.y)
    
    return fingers


def calculate_distance(point1, point2):
    """
    Calculate Euclidean distance between two points.
    
    Args:
        point1: Tuple (x1, y1)
        point2: Tuple (x2, y2)
        
    Returns:
        Distance as float
    """
    return math.hypot(point2[0] - point1[0], point2[1] - point1[1])


# --------------- Smoothing Functions ---------------
def smooth_cursor(x, y):
    """Apply EMA smoothing to cursor position with dead zone"""
    global smooth_cursor_x, smooth_cursor_y, DEAD_ZONE_RADIUS
    
    if smooth_cursor_x is None or smooth_cursor_y is None:
        smooth_cursor_x, smooth_cursor_y = x, y
        return x, y
    
    # EMA smoothing
    smooth_x = smooth_cursor_x + SMOOTHING_ALPHA * (x - smooth_cursor_x)
    smooth_y = smooth_cursor_y + SMOOTHING_ALPHA * (y - smooth_cursor_y)
    
    # Dead zone - ignore small movements
    dx = smooth_x - smooth_cursor_x
    dy = smooth_y - smooth_cursor_y
    distance = math.hypot(dx, dy)
    
    if distance < DEAD_ZONE_RADIUS:
        return smooth_cursor_x, smooth_cursor_y
    
    smooth_cursor_x, smooth_cursor_y = smooth_x, smooth_y
    return smooth_x, smooth_y

def reset_smoothing():
    """Reset smoothing state"""
    global smooth_cursor_x, smooth_cursor_y
    smooth_cursor_x = None
    smooth_cursor_y = None

# -------- Volume Control --------
def volume_control(fingers):
    """Control system volume based on finger gestures"""
    global last_volume_action_time, ACTION_COOLDOWN
    
    thumb, index, middle, ring, pinky = fingers
    current_time = time.time()
    
    # Cooldown to prevent spam
    if current_time - last_volume_action_time < ACTION_COOLDOWN:
        return
    
    # Thumb only = Volume Up
    if thumb and not index and not middle and not ring and not pinky:
        try:
            pyautogui.press("volumeup")
            last_volume_action_time = current_time
            update_gui_status("Volume Up")
        except:
            pass
    # Index + Pinky only = Volume Down
    elif index and pinky and not thumb and not middle and not ring:
        try:
            pyautogui.press("volumedown")
            last_volume_action_time = current_time
            update_gui_status("Volume Down")
        except:
            pass
    # Fist (no fingers) = Mute (only if brief, not for lock screen)
    elif not any(fingers):
        if current_time - last_volume_action_time > 0.3:
            try:
                pyautogui.press("volumemute")
                last_volume_action_time = current_time
                update_gui_status("Mute")
            except:
                pass

# -------- Media Control --------
def media_control(fingers):
    """Control media playback"""
    global last_media_action_time, ACTION_COOLDOWN
    
    thumb, index, middle, ring, pinky = fingers
    current_time = time.time()
    
    # Cooldown to prevent spam
    if current_time - last_media_action_time < ACTION_COOLDOWN:
        return
    
    # Index + Middle (peace sign) = Play/Pause
    if index and middle and not thumb and not ring and not pinky:
        try:
            pyautogui.press("playpause")
            last_media_action_time = current_time
            update_gui_status("Play/Pause")
        except:
            pass

# -------- Zoom Control --------
def zoom_control(pinch_distance, index_x, index_y):
    """Control zoom using pinch/spread gesture"""
    global prev_pinch_distance, last_zoom_time, ZOOM_THRESHOLD, ZOOM_COOLDOWN
    
    if pinch_distance is None or index_x is None:
        prev_pinch_distance = None
        return False
    
    current_time = time.time()
    
    # Cooldown to prevent rapid zoom changes
    if current_time - last_zoom_time < ZOOM_COOLDOWN:
        return False
    
    if prev_pinch_distance is None:
        prev_pinch_distance = pinch_distance
        return False
    
    # Calculate change in pinch distance
    distance_change = pinch_distance - prev_pinch_distance
    
    # Only zoom if change is significant and we're in a pinch state
    if abs(distance_change) > ZOOM_THRESHOLD:
        try:
            if distance_change > 0:  # Spread = zoom in
                pyautogui.hotkey('ctrl', '+')
                update_gui_status("Zoom In")
                last_zoom_time = current_time
            else:  # Pinch = zoom out
                pyautogui.hotkey('ctrl', '-')
                update_gui_status("Zoom Out")
                last_zoom_time = current_time
            prev_pinch_distance = pinch_distance
            return True
        except:
            pass
    
    return False

# -------- Screenshot --------
def handle_screenshot(pinch_distance):
    """Handle screenshot gesture (double pinch)"""
    global last_pinch_time, pinch_count, DOUBLE_PINCH_TIMEOUT, pinch_threshold
    
    current_time = time.time()
    
    # Check for pinch
    if pinch_distance is not None and pinch_distance < pinch_threshold:
        if current_time - last_pinch_time < Triple_pinch_TIMEOUT:
            pinch_count += 1
        else:
            pinch_count = 1
        
        last_pinch_time = current_time
        
        # Triple pinch detected 
        if pinch_count == 3:
            try:
                pyautogui.screenshot('screenshot.png')
                update_gui_status("Screenshot Taken")
                pinch_count = 0
                return True
            except Exception as e:
                print(f"Screenshot failed: {e}")
                pinch_count = 0
                return False
    else:
        # Reset if pinch released
        if current_time - last_pinch_time > DOUBLE_PINCH_TIMEOUT:
            pinch_count = 0
    
    return False

# -------- Lock Screen --------
def lock_screen_if_fist(fingers):
    """Lock screen if fist is held for LOCK_HOLD_TIME seconds"""
    global fist_start_time, LOCK_HOLD_TIME
    
    if not any(fingers):  # Fist = no fingers up
        if fist_start_time is None:
            fist_start_time = time.time()
        elif time.time() - fist_start_time >= LOCK_HOLD_TIME:
            try:
                # Windows lock screen command
                subprocess.run("rundll32.exe user32.dll,LockWorkStation", shell=True, check=False)
                update_gui_status("Screen Locked")
                fist_start_time = None
            except Exception as e:
                print(f"Failed to lock screen: {e}")
                fist_start_time = None
    else:
        fist_start_time = None

# -------- App Switcher & Window Management --------
def app_switcher(wrist_x, wrist_y, fingers):
    """Switch between applications and manage windows using wrist movement"""
    global last_wrist_x, last_wrist_y, SWIPE_THRESHOLD, window_gesture_active, last_gesture_time
    
    thumb, index, middle, ring, pinky = fingers
    
    # Check for window management gesture (Ring + Pinky = window control mode)
    window_control_mode = ring and pinky and not thumb and not index and not middle
    
    if last_wrist_x is None or last_wrist_y is None:
        last_wrist_x, last_wrist_y = wrist_x, wrist_y
        return
    
    dx = wrist_x - last_wrist_x
    dy = wrist_y - last_wrist_y
    
    current_time = time.time()
    
    # Window Management (Ring + Pinky gestures)
    if window_control_mode:
        if abs(dy) > SWIPE_THRESHOLD and current_time - last_gesture_time > 0.5:
            if dy < -SWIPE_THRESHOLD:  # Swipe up = Maximize
                try:
                    pyautogui.hotkey('win', 'up')
                    update_gui_status("Maximize Window")
                    last_gesture_time = current_time
                except:
                    pass
            elif dy > SWIPE_THRESHOLD:  # Swipe down = Minimize
                try:
                    pyautogui.hotkey('win', 'down')
                    update_gui_status("Minimize Window")
                    last_gesture_time = current_time
                except:
                    pass
        
        if abs(dx) > SWIPE_THRESHOLD and current_time - last_gesture_time > 0.5:
            if dx > SWIPE_THRESHOLD:  # Swipe right = Snap right
                try:
                    pyautogui.hotkey('win', 'right')
                    update_gui_status("Snap Right")
                    last_gesture_time = current_time
                except:
                    pass
            elif dx < -SWIPE_THRESHOLD:  # Swipe left = Snap left
                try:
                    pyautogui.hotkey('win', 'left')
                    update_gui_status("Snap Left")
                    last_gesture_time = current_time
                except:
                    pass
    
    # App Switcher (normal mode - horizontal swipe)
    elif not window_control_mode and abs(dx) > SWIPE_THRESHOLD and current_time - last_gesture_time > 0.5:
        if dx > SWIPE_THRESHOLD:
            # Swipe right = Alt+Tab (next app)
            try:
                pyautogui.keyDown("alt")
                pyautogui.press("tab")
                pyautogui.keyUp("alt")
                update_gui_status("App Switch →")
                last_wrist_x = wrist_x
                last_gesture_time = current_time
            except:
                pass
        elif dx < -SWIPE_THRESHOLD:
            # Swipe left = Alt+Shift+Tab (previous app)
            try:
                pyautogui.keyDown("alt")
                pyautogui.keyDown("shift")
                pyautogui.press("tab")
                pyautogui.keyUp("shift")
                pyautogui.keyUp("alt")
                update_gui_status("App Switch ←")
                last_wrist_x = wrist_x
                last_gesture_time = current_time
            except:
                pass
    
    last_wrist_x, last_wrist_y = wrist_x, wrist_y


def normalize_landmarks(handLms, w, h):
    """
    Normalizes landmarks relative to the wrist (L0) and scales them.
    This function is used for AI model prediction.
    
    Args:
        handLms: MediaPipe hand landmarks object
        w: Frame width
        h: Frame height
        
    Returns:
        Normalized feature array (42 features: x0-x20, y0-y20) or None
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
    # L9 is landmark index 9 (middle finger MCP)
    dist = math.hypot(lm_list[18] - wrist_x, lm_list[19] - wrist_y)
    
    # Handle zero division
    if dist == 0:
        return None
        
    scaled_x = [x / dist for x in translated_x]
    scaled_y = [y / dist for y in translated_y]
    
    # Return normalized features: [x0, x1, ..., x20, y0, y1, ..., y20]
    return np.array(scaled_x + scaled_y).reshape(1, -1)


# --------------- Main Processing Loop ---------------

print("=" * 75)
print("Advanced Virtual Mouse (Enhanced with Smooth Controls)")
print("=" * 75)
print(f"AI Model: {'Enabled' if AI_ENABLED else 'Disabled'}")
print(f"KNN Classifier: {'Available' if KNN_ENABLED else 'Not trained'}")
print(f"Screen Resolution: {screen_width}x{screen_height}")
print(f"Smoothing: EMA (alpha={SMOOTHING_ALPHA}), Dead Zone: {DEAD_ZONE_RADIUS}px")
print("\nGesture Controls:")
print("  - Index finger up: Move cursor (SMOOTHED)")
print("  - Thumb + Index pinch: Left click / Drag")
print("  - Thumb + Index spread/pinch: Zoom in/out")
print("  - Double pinch quickly: Screenshot")
print("  - Index + Middle up: Right click")
print("  - Open palm (4 fingers): Scroll mode")
print("  - Thumb only: Volume Up")
print("  - Index only: Volume Down")
print("  - Fist (3 sec): Lock screen")
print("  - Index + Middle (peace): Play/Pause media")
print("  - Wrist swipe left/right: Switch apps")
print("  - Ring + Pinky + swipe: Window management (maximize/minimize/snap)")
print("  - Pinch on keypad: Type (enhanced keypad with F1-F3, Tab, Space, Ctrl, Alt)")
print("  - Press ESC to exit")
print("=" * 75 + "\n")

# Initialize GUI
gui_initialized = init_gui()
if gui_initialized:
    print("[OK] GUI Dashboard initialized")

current_gesture_id = 0  # For AI mode
frame_count = 0

while True:
    # Read frame from webcam
    ret, frame = cap.read()
    if not ret:
        print("Failed to read from webcam")
        break
    
    # Flip frame horizontally for mirror-like view (more intuitive)
    frame = cv2.flip(frame, 1)
    
    # Apply low-light enhancement
    frame = enhance_frame(frame)
    
    h, w, c = frame.shape
    
    # Convert BGR to RGB (MediaPipe requires RGB)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    frame_count += 1
    current_time = time.time()
    
    # Process frame with MediaPipe Hands
    result = hands.process(rgb_frame)
    
    # Default mode text
    mode_text = "NO HAND"
    
    # Check if hand is detected
    if result.multi_hand_landmarks:
        handLms = result.multi_hand_landmarks[0]
        
        # Get finger states: [thumb, index, middle, ring, pinky]
        fingers = get_finger_states(handLms)
        thumb_up, index_up, middle_up, ring_up, pinky_up = fingers
        
        # Extract KNN features for ML classification
        knn_features = extract_knn_features(handLms)
        
        # Try KNN classification if trained
        if knn_trained and knn_features is not None:
            try:
                knn_pred = knn_classifier.predict([knn_features])[0]
                if knn_pred in GESTURE_MAP:
                    predicted_gesture = GESTURE_MAP[knn_pred]
                    switch_mode(predicted_gesture)
                    current_gesture_id = knn_pred
            except Exception as e:
                pass  # Fallback to rule-based if KNN fails
        
        # Initialize coordinate variables
        index_x, index_y = None, None
        thumb_x, thumb_y = None, None
        wrist_x, wrist_y = None, None
        
        # Extract landmark coordinates and draw key points
        for id, lm in enumerate(handLms.landmark):
            # Convert normalized coordinates to pixel coordinates
            cx, cy = int(lm.x * w), int(lm.y * h)
            
            # Wrist (landmark 0) for velocity tracking and window management
            if id == 0:
                wrist_x, wrist_y = cx, cy
                velocity = calculate_velocity(cx, cy, current_time)
            
            # Index finger tip (landmark 8) - Green circle
            if id == 8:
                index_x, index_y = cx, cy
                cv2.circle(frame, (cx, cy), 10, (0, 255, 0), -1)
            
            # Thumb tip (landmark 4) - Blue circle
            if id == 4:
                thumb_x, thumb_y = cx, cy
                cv2.circle(frame, (cx, cy), 10, (255, 0, 0), -1)
        
        # ---------- Gesture Detection (AI or Rule-Based) ----------
        
        # AI Model Prediction
        ml_prediction_made = False
        if AI_ENABLED and model is not None:
            normalized_features = normalize_landmarks(handLms, w, h)
            if normalized_features is not None:
                try:
                    current_gesture_id = model.predict(normalized_features)[0]
                    if current_gesture_id in GESTURE_MAP:
                        predicted_gesture = GESTURE_MAP[current_gesture_id]
                        switch_mode(predicted_gesture)
                        mode_text = f"AI: {predicted_gesture}"
                        ml_prediction_made = True
                except Exception as e:
                    print(f"AI prediction error: {e}")
                    AI_ENABLED = False  # Fallback to rule-based
        
        # Rule-Based Gesture Detection (fallback or primary if ML didn't predict)
        # Define gesture patterns
        only_index_up = index_up and not thumb_up and not middle_up and not ring_up and not pinky_up
        two_fingers_up = index_up and middle_up and not thumb_up and not ring_up and not pinky_up
        open_palm = index_up and middle_up and ring_up and pinky_up
        
        # Rule-based mode switching (if ML didn't predict)
        if not ml_prediction_made and not knn_trained:
            if only_index_up:
                current_mode = "cursor"
                current_gesture_id = 1
                mode_text = "MOVE"
            elif open_palm:
                current_mode = "scroll"
                current_gesture_id = 4
                mode_text = "SCROLL"
            elif two_fingers_up:
                current_mode = "cursor"
                current_gesture_id = 3
                mode_text = "RIGHT_CLICK"
            else:
                if not is_dragging:
                    current_gesture_id = 0
        
        # Calculate distance between thumb and index finger tips (for pinch detection)
        pinch_distance = None
        if index_x is not None and thumb_x is not None:
            pinch_distance = calculate_distance((thumb_x, thumb_y), (index_x, index_y))
            # Draw line between thumb and index finger
            cv2.line(frame, (thumb_x, thumb_y), (index_x, index_y), (255, 255, 255), 2)
            # Display distance on frame
            cv2.putText(frame, f"Distance: {int(pinch_distance)}", (10, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # ----- Advanced Features (check these first) -----
        
        # Volume Control (priority: thumb/index only gestures)
        volume_control(fingers)
        
        # Media Control (peace sign)
        media_control(fingers)
        
        # Lock Screen (fist hold)
        lock_screen_if_fist(fingers)
        
        # Screenshot (double pinch) - check early to avoid interference
        if pinch_distance is not None:
            handle_screenshot(pinch_distance)
        
        # App Switcher & Window Management (wrist movement)
        if wrist_x is not None and wrist_y is not None:
            app_switcher(wrist_x, wrist_y, fingers)
        
        # ---------- Mouse Control Actions ----------
        
        # LEFT CLICK & DRAG & DROP (Thumb + Index pinch) - Check before cursor movement
        # Also handle zoom control (only when not dragging)
        if pinch_distance is not None and current_mode != "scroll":
            # Pinch detected (distance below threshold)
            if pinch_distance < pinch_threshold:
                # Try zoom control first (if not dragging)
                if not is_dragging:
                    zoom_handled = zoom_control(pinch_distance, index_x, index_y)
                    if not zoom_handled:  # Only start drag if zoom didn't trigger
                        # Start drag: Press mouse button down when pinch is first detected
                        if not is_dragging:
                            pyautogui.mouseDown()
                            is_dragging = True
                            reset_smoothing()  # Reset smoothing when starting drag
                            if not ml_prediction_made:
                                mode_text = "DRAG"
                
                # Continue dragging: Move mouse while pinched (no smoothing during drag)
                if is_dragging and index_x is not None and index_y is not None:
                    mouse_x = np.interp(index_x, [0, w], [0, screen_width])
                    mouse_y = np.interp(index_y, [0, h], [0, screen_height])
                    pyautogui.moveTo(mouse_x, mouse_y)
                    if not ml_prediction_made:
                        mode_text = "DRAG"
            else:
                # Pinch released (distance above threshold)
                # Update previous pinch distance for zoom
                if pinch_distance is not None:
                    prev_pinch_distance = pinch_distance
                
                # Release mouse button if dragging
                if is_dragging:
                    pyautogui.mouseUp()
                    is_dragging = False
                    reset_smoothing()  # Reset smoothing when ending drag
                    # If we were dragging, the release completes the action
                    # If it was a quick pinch, the press+release = click
                    if not ml_prediction_made:
                        mode_text = "MOVE"
        
        # RIGHT CLICK (Index + Middle fingers up) - Priority over cursor movement
        elif two_fingers_up and not is_dragging:
            if not ml_prediction_made:
                mode_text = "RIGHT CLICK"
            if not right_click_done:
                pyautogui.rightClick()
                right_click_done = True
        else:
            # Reset right click flag when gesture changes
            if not two_fingers_up:
                right_click_done = False
        
        # SCROLL MODE (Open palm) - Priority over cursor movement
        if (open_palm or current_mode == "scroll") and index_x is not None and index_y is not None and not is_dragging:
            if not ml_prediction_made:
                mode_text = "SCROLL"
            
            # Initialize scroll reference point
            if prev_scroll_y is None:
                prev_scroll_y = index_y
            else:
                # Calculate vertical movement
                dy = index_y - prev_scroll_y
                
                # Scroll threshold to avoid jitter
                if abs(dy) > 20:
                    # Negative dy → hand moved up → scroll up
                    if dy < 0:
                        pyautogui.scroll(50)   # Scroll up
                    else:
                        pyautogui.scroll(-50)  # Scroll down
                    
                    # Update reference point
                    prev_scroll_y = index_y
        else:
            # Reset scroll reference when not in scroll mode
            if current_mode != "scroll":
                prev_scroll_y = None
        
        # CURSOR MOVEMENT (Index finger up only) - Default action if no special mode
        if (current_mode == "cursor" or only_index_up) and index_x is not None and index_y is not None:
            # Only move cursor if not dragging and not in scroll mode
            if not is_dragging and current_mode != "scroll":
                # Only move cursor if not currently pinching
                if pinch_distance is None or pinch_distance >= pinch_threshold:
                    if not ml_prediction_made:
                        mode_text = "MOVE"
                    
                    # Map webcam coordinates to screen coordinates
                    mouse_x = np.interp(index_x, [0, w], [0, screen_width])
                    mouse_y = np.interp(index_y, [0, h], [0, screen_height])
                    
                    # Apply smoothing and move cursor
                    smooth_x, smooth_y = smooth_cursor(mouse_x, mouse_y)
                    pyautogui.moveTo(smooth_x, smooth_y)
        
        # Virtual Keypad input (Implementation Missing)
        # pressed_key = detect_key_press(index_x, index_y, 
        #                               pinch_distance and pinch_distance < pinch_threshold)
        # if pressed_key:
        #     if not ml_prediction_made:
        #         mode_text = f"KEYPAD: {pressed_key}"
        #     try:
        #         if pressed_key == "⌫":
        #             pyautogui.press("backspace")
        #         elif pressed_key == "⏎":
        #             pyautogui.press("enter")
        #         elif pressed_key == "Esc":
        #             pyautogui.press("escape")
        #         elif pressed_key == "Tab":
        #             pyautogui.press("tab")
        #         elif pressed_key == "Space":
        #             pyautogui.press("space")
        #         elif pressed_key == "Ctrl":
        #             pyautogui.press("ctrl")
        #         elif pressed_key == "Alt":
        #             pyautogui.press("alt")
        #         elif pressed_key.startswith("F"):
        #             # Function keys F1-F3
        #             pyautogui.press(pressed_key.lower())
        #         else:
        #             pyautogui.write(pressed_key)
        #     except:
        #         pass
        
        # Draw hand landmarks and connections on frame
        mp_draw.draw_landmarks(
            frame, 
            handLms, 
            mp_hands.HAND_CONNECTIONS,
            mp_draw.DrawingSpec(color=(0, 0, 255), thickness=2, circle_radius=2),
            mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2)
        )
    
    # Draw virtual keypad (Implementation Missing)
    # draw_keypad(frame)
    
    # Display current mode on video feed
    mode_color = (0, 255, 255) if (AI_ENABLED or knn_trained) else (0, 255, 0)
    mode_display = current_mode.upper() if mode_text == "NO HAND" else mode_text
    cv2.putText(frame, f"Mode: {mode_display}", (10, h - 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, mode_color, 2)
    
    # Display AI/KNN status
    if AI_ENABLED:
        cv2.putText(frame, "AI Mode", (w - 150, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    elif knn_trained:
        cv2.putText(frame, "KNN Mode", (w - 150, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
    
    # Display instructions
    cv2.putText(frame, "Press ESC to exit", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    # Show the frame
    cv2.imshow("Advanced Virtual Mouse", frame)
    
    # Update GUI status
    if gui_initialized:
        update_gui_status(mode_display)
    
    # Exit on ESC key press (ASCII code 27)
    if cv2.waitKey(1) & 0xFF == 27:
        print("\nExiting...")
        break

# --------------- Cleanup ---------------

# Release webcam and close all windows
cap.release()
cv2.destroyAllWindows()

# Destroy GUI if initialized
destroy_gui()

print("Program terminated successfully!")
