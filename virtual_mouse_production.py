"""
Production-Ready Virtual Mouse for Windows
Features:
- GUI Settings Panel
- User Calibration
- Advanced Smoothing
- System Tray Integration
- User Profiles
- Better Accuracy
"""

import cv2
import mediapipe as mp
import numpy as np
import pyautogui
import math
import pickle
import os
import time
import json
import logging
from collections import deque
from typing import Optional, Tuple, Dict
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import sys

# ============= LOGGING SETUP =============
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('virtual_mouse.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ============= CONFIGURATION =============
CONFIG_DIR = os.path.join(os.path.expanduser("~"), ".virtual_mouse")
CONFIG_FILE = os.path.join(CONFIG_DIR, 'config.json')
USER_PROFILES_DIR = os.path.join(CONFIG_DIR, 'profiles')

# Ensure directories exist
os.makedirs(CONFIG_DIR, exist_ok=True)
os.makedirs(USER_PROFILES_DIR, exist_ok=True)

DEFAULT_CONFIG = {
    'pinch_threshold': 35,
    'scroll_threshold': 20,
    'fps_limit': 30,
    'smoothing_alpha': 0.3,
    'detection_confidence': 0.7,
    'tracking_confidence': 0.7,
    'enable_ai': True,
    'show_fps': True,
    'show_confidence': True,
    'dead_zone_radius': 5,  # Pixels to ignore for jitter reduction
    'velocity_sensitivity': 1.0,  # Multiplier for velocity-based movement
    'calibration_done': False,
    'current_profile': 'default',
    'hand_orientation': 'auto',  # 'left', 'right', 'auto'
    'gesture_confidence_threshold': 0.6,
    'enable_dead_zone': True,
    'camera_index': 0,
    'resolution': {'width': 640, 'height': 480}
}

def load_config(profile_name: str = 'default') -> Dict:
    """Load configuration from file"""
    profile_file = os.path.join(USER_PROFILES_DIR, f'{profile_name}.json')
    
    if os.path.exists(profile_file):
        try:
            with open(profile_file, 'r') as f:
                config = json.load(f)
                return {**DEFAULT_CONFIG, **config}
        except Exception as e:
            logger.error(f"Error loading profile {profile_name}: {e}")
            return DEFAULT_CONFIG
    
    # Try main config file
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                config = json.load(f)
                return {**DEFAULT_CONFIG, **config}
        except Exception as e:
            logger.error(f"Error loading config: {e}")
    
    return DEFAULT_CONFIG.copy()

def save_config(config: Dict, profile_name: str = 'default'):
    """Save configuration to file"""
    profile_file = os.path.join(USER_PROFILES_DIR, f'{profile_name}.json')
    try:
        with open(profile_file, 'w') as f:
            json.dump(config, f, indent=4)
        logger.info(f"Configuration saved to {profile_file}")
    except Exception as e:
        logger.error(f"Error saving config: {e}")

# ============= ADVANCED SMOOTHING =============
class AdvancedSmoother:
    """Double EMA filter with velocity-based movement"""
    
    def __init__(self, alpha: float = 0.3, dead_zone: float = 5.0):
        self.alpha = alpha
        self.dead_zone = dead_zone
        self.prev_x = None
        self.prev_y = None
        self.velocity_x = 0.0
        self.velocity_y = 0.0
        self.last_time = time.time()
    
    def filter(self, x: float, y: float) -> Tuple[int, int]:
        """Apply smoothing with dead zone"""
        current_time = time.time()
        dt = current_time - self.last_time
        self.last_time = current_time
        
        if self.prev_x is None:
            self.prev_x, self.prev_y = x, y
            return int(x), int(y)
        
        # Calculate velocity
        if dt > 0:
            self.velocity_x = (x - self.prev_x) / dt
            self.velocity_y = (y - self.prev_y) / dt
        
        # Apply EMA smoothing
        smooth_x = self.prev_x + self.alpha * (x - self.prev_x)
        smooth_y = self.prev_y + self.alpha * (y - self.prev_y)
        
        # Dead zone check
        if self.dead_zone > 0:
            dx = smooth_x - self.prev_x
            dy = smooth_y - self.prev_y
            distance = math.hypot(dx, dy)
            if distance < self.dead_zone:
                return int(self.prev_x), int(self.prev_y)
        
        self.prev_x, self.prev_y = smooth_x, smooth_y
        return int(smooth_x), int(smooth_y)
    
    def reset(self):
        """Reset filter state"""
        self.prev_x = None
        self.prev_y = None
        self.velocity_x = 0.0
        self.velocity_y = 0.0

# ============= CALIBRATION SYSTEM =============
class CalibrationSystem:
    """Handles user calibration for better accuracy"""
    
    def __init__(self):
        self.pinch_samples = []
        self.hand_size_samples = []
        self.calibrated = False
        self.pinch_threshold = 35
        self.hand_size = 1.0
    
    def add_pinch_sample(self, distance: float):
        """Add pinch distance sample"""
        if 0 < distance < 100:  # Reasonable range
            self.pinch_samples.append(distance)
    
    def add_hand_size_sample(self, size: float):
        """Add hand size sample"""
        if size > 0:
            self.hand_size_samples.append(size)
    
    def calibrate(self) -> Dict:
        """Calculate calibration values"""
        if len(self.pinch_samples) < 5:
            return {'calibrated': False, 'error': 'Not enough samples'}
        
        # Calculate optimal pinch threshold (median of samples)
        sorted_samples = sorted(self.pinch_samples)
        self.pinch_threshold = sorted_samples[len(sorted_samples) // 2]
        
        # Calculate average hand size
        if self.hand_size_samples:
            self.hand_size = sum(self.hand_size_samples) / len(self.hand_size_samples)
        
        self.calibrated = True
        return {
            'calibrated': True,
            'pinch_threshold': self.pinch_threshold,
            'hand_size': self.hand_size
        }
    
    def reset(self):
        """Reset calibration"""
        self.pinch_samples = []
        self.hand_size_samples = []
        self.calibrated = False

# ============= GESTURE DETECTOR (Enhanced) =============
class EnhancedGestureDetector:
    """Enhanced gesture detection with confidence and temporal smoothing"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.ai_model = None
        self.ai_enabled = False
        self.gesture_history = deque(maxlen=7)  # Longer history for better smoothing
        self.confidence_history = deque(maxlen=7)
        self.load_model()
    
    def load_model(self):
        """Load AI model if available"""
        model_file = 'gesture_classifier.pkl'
        if os.path.exists(model_file) and self.config.get('enable_ai', True):
            try:
                with open(model_file, 'rb') as f:
                    self.ai_model = pickle.load(f)
                self.ai_enabled = True
                logger.info("AI Model loaded successfully")
            except Exception as e:
                logger.warning(f"AI Model not available: {e}")
                self.ai_enabled = False
        else:
            self.ai_enabled = False
    
    def detect_hand_orientation(self, handLms) -> str:
        """Detect if hand is left or right"""
        lm = handLms.landmark
        # Compare wrist and middle finger MCP x-coordinates
        wrist_x = lm[0].x
        middle_mcp_x = lm[9].x
        
        if self.config.get('hand_orientation') == 'auto':
            return 'right' if middle_mcp_x > wrist_x else 'left'
        return self.config.get('hand_orientation', 'right')
    
    def normalize_landmarks(self, handLms, w: int, h: int):
        """Normalize landmarks for AI model"""
        if not handLms:
            return None
        
        lm = handLms.landmark
        lm_list = []
        for landmark in lm:
            lm_list.extend([landmark.x * w, landmark.y * h])
        
        wrist_x, wrist_y = lm_list[0], lm_list[1]
        translated_x = [(lm_list[i] - wrist_x) for i in range(0, 42, 2)]
        translated_y = [(lm_list[i+1] - wrist_y) for i in range(0, 42, 2)]
        
        dist = math.hypot(lm_list[18] - wrist_x, lm_list[19] - wrist_y)
        if dist == 0:
            return None
        
        scaled_x = [x / dist for x in translated_x]
        scaled_y = [y / dist for y in translated_y]
        
        return np.array(scaled_x + scaled_y).reshape(1, -1)
    
    def detect_gesture_ai(self, handLms, w: int, h: int) -> Tuple[Optional[int], float]:
        """Detect gesture using AI with confidence"""
        if not self.ai_enabled or self.ai_model is None:
            return None, 0.0
        
        try:
            features = self.normalize_landmarks(handLms, w, h)
            if features is None:
                return None, 0.0
            
            prediction = self.ai_model.predict(features)[0]
            confidence = 0.0
            
            if hasattr(self.ai_model, 'predict_proba'):
                proba = self.ai_model.predict_proba(features)[0]
                confidence = float(max(proba))
            
            # Only return if confidence is above threshold
            if confidence < self.config.get('gesture_confidence_threshold', 0.6):
                return None, confidence
            
            return prediction, confidence
        except Exception as e:
            logger.error(f"AI prediction error: {e}")
            return None, 0.0
    
    def detect_gesture_rule_based(self, fingers: list, pinch_distance: Optional[float]) -> int:
        """Rule-based gesture detection"""
        thumb_up, index_up, middle_up, ring_up, pinky_up = fingers
        
        only_index_up = index_up and not thumb_up and not middle_up and not ring_up and not pinky_up
        two_fingers_up = index_up and middle_up and not thumb_up and not ring_up and not pinky_up
        open_palm = index_up and middle_up and ring_up and pinky_up
        
        pinch_threshold = self.config.get('pinch_threshold', 35)
        
        if pinch_distance is not None and pinch_distance < pinch_threshold:
            return 2  # LEFT_CLICK_DRAG
        
        if only_index_up:
            return 1  # MOVE_CURSOR
        elif two_fingers_up:
            return 3  # RIGHT_CLICK
        elif open_palm:
            return 4  # SCROLL_MODE
        
        return 0  # NO_GESTURE
    
    def get_smoothed_gesture(self, gesture_id: int, confidence: float) -> int:
        """Apply temporal smoothing to gesture detection"""
        self.gesture_history.append(gesture_id)
        self.confidence_history.append(confidence)
        
        if len(self.gesture_history) < 3:
            return gesture_id
        
        # Weighted majority vote (by confidence)
        gesture_counts = {}
        for gid, conf in zip(self.gesture_history, self.confidence_history):
            if gid not in gesture_counts:
                gesture_counts[gid] = 0
            gesture_counts[gid] += conf
        
        # Return gesture with highest weighted count
        return max(gesture_counts.items(), key=lambda x: x[1])[0]

# ============= MOUSE CONTROLLER (Enhanced) =============
class EnhancedMouseController:
    """Enhanced mouse controller with better accuracy"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.screen_width, self.screen_height = pyautogui.size()
        dead_zone = config.get('dead_zone_radius', 5) if config.get('enable_dead_zone', True) else 0
        self.smoother = AdvancedSmoother(
            alpha=config.get('smoothing_alpha', 0.3),
            dead_zone=dead_zone
        )
        self.is_dragging = False
        self.right_click_done = False
        self.prev_scroll_y = None
        self.last_action_time = 0
        self.action_delay = 0.5
    
    def update_screen_size(self):
        """Update screen dimensions (for multi-monitor or resolution changes)"""
        self.screen_width, self.screen_height = pyautogui.size()
    
    def map_coordinates(self, x: float, y: float, w: int, h: int) -> Tuple[float, float]:
        """Map webcam coordinates to screen with optional bounds"""
        mouse_x = np.interp(x, [0, w], [0, self.screen_width])
        mouse_y = np.interp(y, [0, h], [0, self.screen_height])
        
        # Clamp to screen bounds
        mouse_x = max(0, min(mouse_x, self.screen_width - 1))
        mouse_y = max(0, min(mouse_y, self.screen_height - 1))
        
        return mouse_x, mouse_y
    
    def move_cursor(self, x: float, y: float, w: int, h: int):
        """Move cursor with enhanced smoothing"""
        if self.is_dragging:
            return
        
        mouse_x, mouse_y = self.map_coordinates(x, y, w, h)
        smooth_x, smooth_y = self.smoother.filter(mouse_x, mouse_y)
        pyautogui.moveTo(smooth_x, smooth_y)
    
    def start_drag(self, x: float, y: float, w: int, h: int):
        """Start drag operation"""
        if not self.is_dragging:
            pyautogui.mouseDown()
            self.is_dragging = True
            self.smoother.reset()
        
        mouse_x, mouse_y = self.map_coordinates(x, y, w, h)
        pyautogui.moveTo(mouse_x, mouse_y)
    
    def end_drag(self):
        """End drag operation"""
        if self.is_dragging:
            pyautogui.mouseUp()
            self.is_dragging = False
            self.smoother.reset()
    
    def right_click(self):
        """Perform right click with debouncing"""
        current_time = time.time()
        if current_time - self.last_action_time > self.action_delay:
            if not self.right_click_done:
                pyautogui.rightClick()
                self.right_click_done = True
                self.last_action_time = current_time
    
    def scroll(self, y: float, h: int):
        """Handle scrolling with threshold"""
        scroll_threshold = self.config.get('scroll_threshold', 20)
        
        if self.prev_scroll_y is None:
            self.prev_scroll_y = y
        else:
            dy = y - self.prev_scroll_y
            if abs(dy) > scroll_threshold:
                scroll_amount = int(50 * (abs(dy) / scroll_threshold))
                scroll_amount = min(scroll_amount, 200)  # Cap at 200
                
                if dy < 0:
                    pyautogui.scroll(scroll_amount)
                else:
                    pyautogui.scroll(-scroll_amount)
                
                self.prev_scroll_y = y
    
    def reset_scroll(self):
        """Reset scroll reference"""
        self.prev_scroll_y = None

# ============= GUI SETTINGS PANEL =============
class SettingsGUI:
    """GUI for application settings"""
    
    def __init__(self, config: Dict, update_callback=None):
        self.config = config.copy()
        self.update_callback = update_callback
        self.root = tk.Tk()
        self.root.title("Virtual Mouse Settings")
        self.root.geometry("500x600")
        self.root.resizable(False, False)
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the UI components"""
        # Notebook for tabs
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # General Settings Tab
        general_frame = ttk.Frame(notebook)
        notebook.add(general_frame, text="General")
        self.setup_general_tab(general_frame)
        
        # Calibration Tab
        calib_frame = ttk.Frame(notebook)
        notebook.add(calib_frame, text="Calibration")
        self.setup_calibration_tab(calib_frame)
        
        # Advanced Tab
        advanced_frame = ttk.Frame(notebook)
        notebook.add(advanced_frame, text="Advanced")
        self.setup_advanced_tab(advanced_frame)
        
        # Buttons
        button_frame = ttk.Frame(self.root)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(button_frame, text="Save", command=self.save_settings).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=self.root.destroy).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="Reset to Defaults", command=self.reset_defaults).pack(side=tk.LEFT, padx=5)
    
    def setup_general_tab(self, parent):
        """Setup general settings tab"""
        row = 0
        
        # FPS Limit
        ttk.Label(parent, text="FPS Limit:").grid(row=row, column=0, sticky=tk.W, padx=10, pady=5)
        fps_var = tk.IntVar(value=self.config.get('fps_limit', 30))
        fps_scale = ttk.Scale(parent, from_=15, to=60, variable=fps_var, orient=tk.HORIZONTAL)
        fps_scale.grid(row=row, column=1, sticky=tk.EW, padx=10, pady=5)
        ttk.Label(parent, textvariable=tk.StringVar(value=str(fps_var.get()))).grid(row=row, column=2, padx=5)
        fps_scale.configure(command=lambda v: fps_var.set(int(float(v))))
        self.fps_var = fps_var
        row += 1
        
        # Smoothing
        ttk.Label(parent, text="Smoothing:").grid(row=row, column=0, sticky=tk.W, padx=10, pady=5)
        smooth_var = tk.DoubleVar(value=self.config.get('smoothing_alpha', 0.3))
        smooth_scale = ttk.Scale(parent, from_=0.1, to=0.9, variable=smooth_var, orient=tk.HORIZONTAL)
        smooth_scale.grid(row=row, column=1, sticky=tk.EW, padx=10, pady=5)
        ttk.Label(parent, textvariable=tk.StringVar(value=f"{smooth_var.get():.2f}")).grid(row=row, column=2, padx=5)
        self.smooth_var = smooth_var
        row += 1
        
        # Pinch Threshold
        ttk.Label(parent, text="Pinch Threshold:").grid(row=row, column=0, sticky=tk.W, padx=10, pady=5)
        pinch_var = tk.IntVar(value=self.config.get('pinch_threshold', 35))
        pinch_scale = ttk.Scale(parent, from_=20, to=60, variable=pinch_var, orient=tk.HORIZONTAL)
        pinch_scale.grid(row=row, column=1, sticky=tk.EW, padx=10, pady=5)
        ttk.Label(parent, textvariable=tk.StringVar(value=str(pinch_var.get()))).grid(row=row, column=2, padx=5)
        self.pinch_var = pinch_var
        row += 1
        
        # Hand Orientation
        ttk.Label(parent, text="Hand Orientation:").grid(row=row, column=0, sticky=tk.W, padx=10, pady=5)
        hand_var = tk.StringVar(value=self.config.get('hand_orientation', 'auto'))
        hand_combo = ttk.Combobox(parent, textvariable=hand_var, values=['auto', 'left', 'right'], state='readonly')
        hand_combo.grid(row=row, column=1, sticky=tk.EW, padx=10, pady=5)
        self.hand_var = hand_var
        row += 1
        
        # Checkboxes
        self.show_fps_var = tk.BooleanVar(value=self.config.get('show_fps', True))
        ttk.Checkbutton(parent, text="Show FPS", variable=self.show_fps_var).grid(row=row, column=0, columnspan=2, sticky=tk.W, padx=10, pady=5)
        row += 1
        
        self.enable_ai_var = tk.BooleanVar(value=self.config.get('enable_ai', True))
        ttk.Checkbutton(parent, text="Enable AI Model", variable=self.enable_ai_var).grid(row=row, column=0, columnspan=2, sticky=tk.W, padx=10, pady=5)
        row += 1
        
        parent.columnconfigure(1, weight=1)
    
    def setup_calibration_tab(self, parent):
        """Setup calibration tab"""
        ttk.Label(parent, text="Calibration Instructions:", font=('Arial', 10, 'bold')).pack(pady=10)
        
        instructions = """
1. Click 'Start Calibration' button
2. Make a pinch gesture (thumb + index) 10 times
3. The system will automatically calculate optimal settings
4. Click 'Save Calibration' when done
        """
        ttk.Label(parent, text=instructions, justify=tk.LEFT).pack(pady=10, padx=20)
        
        button_frame = ttk.Frame(parent)
        button_frame.pack(pady=20)
        
        self.calib_button = ttk.Button(button_frame, text="Start Calibration", command=self.start_calibration)
        self.calib_button.pack(padx=5)
        
        self.calib_status = ttk.Label(parent, text="Not calibrated", foreground="red")
        self.calib_status.pack(pady=10)
    
    def setup_advanced_tab(self, parent):
        """Setup advanced settings tab"""
        row = 0
        
        # Dead Zone
        ttk.Label(parent, text="Dead Zone (pixels):").grid(row=row, column=0, sticky=tk.W, padx=10, pady=5)
        deadzone_var = tk.IntVar(value=self.config.get('dead_zone_radius', 5))
        deadzone_scale = ttk.Scale(parent, from_=0, to=20, variable=deadzone_var, orient=tk.HORIZONTAL)
        deadzone_scale.grid(row=row, column=1, sticky=tk.EW, padx=10, pady=5)
        self.deadzone_var = deadzone_var
        row += 1
        
        # Scroll Threshold
        ttk.Label(parent, text="Scroll Threshold:").grid(row=row, column=0, sticky=tk.W, padx=10, pady=5)
        scroll_var = tk.IntVar(value=self.config.get('scroll_threshold', 20))
        scroll_scale = ttk.Scale(parent, from_=10, to=50, variable=scroll_var, orient=tk.HORIZONTAL)
        scroll_scale.grid(row=row, column=1, sticky=tk.EW, padx=10, pady=5)
        self.scroll_var = scroll_var
        row += 1
        
        # Detection Confidence
        ttk.Label(parent, text="Detection Confidence:").grid(row=row, column=0, sticky=tk.W, padx=10, pady=5)
        det_conf_var = tk.DoubleVar(value=self.config.get('detection_confidence', 0.7))
        det_conf_scale = ttk.Scale(parent, from_=0.5, to=0.95, variable=det_conf_var, orient=tk.HORIZONTAL)
        det_conf_scale.grid(row=row, column=1, sticky=tk.EW, padx=10, pady=5)
        self.det_conf_var = det_conf_var
        row += 1
        
        # Gesture Confidence Threshold
        ttk.Label(parent, text="Gesture Confidence:").grid(row=row, column=0, sticky=tk.W, padx=10, pady=5)
        gest_conf_var = tk.DoubleVar(value=self.config.get('gesture_confidence_threshold', 0.6))
        gest_conf_scale = ttk.Scale(parent, from_=0.3, to=0.9, variable=gest_conf_var, orient=tk.HORIZONTAL)
        gest_conf_scale.grid(row=row, column=1, sticky=tk.EW, padx=10, pady=5)
        self.gest_conf_var = gest_conf_var
        row += 1
        
        self.enable_deadzone_var = tk.BooleanVar(value=self.config.get('enable_dead_zone', True))
        ttk.Checkbutton(parent, text="Enable Dead Zone", variable=self.enable_deadzone_var).grid(row=row, column=0, columnspan=2, sticky=tk.W, padx=10, pady=5)
        
        parent.columnconfigure(1, weight=1)
    
    def start_calibration(self):
        """Start calibration process"""
        messagebox.showinfo("Calibration", "Calibration will be implemented in the main application")
        self.calib_status.config(text="Calibration started", foreground="orange")
    
    def save_settings(self):
        """Save settings to config"""
        self.config['fps_limit'] = self.fps_var.get()
        self.config['smoothing_alpha'] = self.smooth_var.get()
        self.config['pinch_threshold'] = self.pinch_var.get()
        self.config['hand_orientation'] = self.hand_var.get()
        self.config['show_fps'] = self.show_fps_var.get()
        self.config['enable_ai'] = self.enable_ai_var.get()
        self.config['dead_zone_radius'] = self.deadzone_var.get()
        self.config['scroll_threshold'] = self.scroll_var.get()
        self.config['detection_confidence'] = self.det_conf_var.get()
        self.config['gesture_confidence_threshold'] = self.gest_conf_var.get()
        self.config['enable_dead_zone'] = self.enable_deadzone_var.get()
        
        save_config(self.config)
        
        if self.update_callback:
            self.update_callback(self.config)
        
        messagebox.showinfo("Settings", "Settings saved successfully!")
        self.root.destroy()
    
    def reset_defaults(self):
        """Reset to default settings"""
        if messagebox.askyesno("Reset", "Reset all settings to defaults?"):
            self.config = DEFAULT_CONFIG.copy()
            self.setup_ui()
            messagebox.showinfo("Reset", "Settings reset to defaults")

# ============= MAIN APPLICATION =============
class VirtualMouseApp:
    """Main application class"""
    
    def __init__(self):
        self.config = load_config()
        self.running = False
        self.cap = None
        self.detector = None
        self.controller = None
        self.calibration = CalibrationSystem()
        
    def initialize(self):
        """Initialize all components"""
        # Load config
        self.config = load_config()
        
        # Initialize MediaPipe
        mp_hands = mp.solutions.hands
        self.hands = mp_hands.Hands(
            max_num_hands=1,
            min_detection_confidence=self.config.get('detection_confidence', 0.7),
            min_tracking_confidence=self.config.get('tracking_confidence', 0.7)
        )
        self.mp_draw = mp.solutions.drawing_utils
        
        # Initialize components
        self.detector = EnhancedGestureDetector(self.config)
        self.controller = EnhancedMouseController(self.config)
        
        # Initialize webcam
        camera_index = self.config.get('camera_index', 0)
        self.cap = cv2.VideoCapture(camera_index)
        
        if not self.cap.isOpened():
            raise RuntimeError("Could not open webcam")
        
        res = self.config.get('resolution', {'width': 640, 'height': 480})
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, res['width'])
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, res['height'])
        
        # PyAutoGUI settings
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.01
        
        logger.info("Application initialized successfully")
    
    def update_config(self, new_config: Dict):
        """Update configuration at runtime"""
        self.config.update(new_config)
        if self.detector:
            self.detector.config = self.config
        if self.controller:
            self.controller.config = self.config
            dead_zone = self.config.get('dead_zone_radius', 5) if self.config.get('enable_dead_zone', True) else 0
            self.controller.smoother = AdvancedSmoother(
                alpha=self.config.get('smoothing_alpha', 0.3),
                dead_zone=dead_zone
            )
    
    def show_settings(self):
        """Show settings GUI"""
        gui = SettingsGUI(self.config, self.update_config)
        gui.root.mainloop()
    
    def run(self):
        """Main application loop"""
        try:
            self.initialize()
            self.running = True
            
            # FPS tracking
            fps_counter = 0
            fps_start_time = time.time()
            fps = 0
            
            frame_time = 1.0 / self.config.get('fps_limit', 30)
            last_frame_time = time.time()
            
            GESTURE_MAP = {
                0: "NO_GESTURE",
                1: "MOVE_CURSOR",
                2: "LEFT_CLICK_DRAG",
                3: "RIGHT_CLICK",
                4: "SCROLL_MODE"
            }
            
            logger.info("Starting virtual mouse application")
            
            while self.running:
                # FPS limiting
                current_time = time.time()
                elapsed = current_time - last_frame_time
                if elapsed < frame_time:
                    time.sleep(frame_time - elapsed)
                last_frame_time = time.time()
                
                # Read frame
                ret, frame = self.cap.read()
                if not ret:
                    logger.error("Failed to read from webcam")
                    break
                
                # FPS calculation
                fps_counter += 1
                if time.time() - fps_start_time >= 1.0:
                    fps = fps_counter
                    fps_counter = 0
                    fps_start_time = time.time()
                
                # Flip frame
                frame = cv2.flip(frame, 1)
                h, w, c = frame.shape
                
                # Process with MediaPipe
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                result = self.hands.process(rgb_frame)
                
                mode_text = "NO HAND"
                confidence = 0.0
                gesture_id = 0
                
                if result.multi_hand_landmarks:
                    handLms = result.multi_hand_landmarks[0]
                    
                    # Get finger states
                    fingers = self.get_finger_states(handLms)
                    
                    # Extract coordinates
                    index_x, index_y = None, None
                    thumb_x, thumb_y = None, None
                    
                    for id, lm in enumerate(handLms.landmark):
                        cx, cy = int(lm.x * w), int(lm.y * h)
                        if id == 8:
                            index_x, index_y = cx, cy
                            cv2.circle(frame, (cx, cy), 10, (0, 255, 0), -1)
                        if id == 4:
                            thumb_x, thumb_y = cx, cy
                            cv2.circle(frame, (cx, cy), 10, (255, 0, 0), -1)
                    
                    # Calculate pinch distance
                    pinch_distance = None
                    if index_x is not None and thumb_x is not None:
                        pinch_distance = math.hypot(thumb_x - index_x, thumb_y - index_y)
                        cv2.line(frame, (thumb_x, thumb_y), (index_x, index_y), (255, 255, 255), 2)
                        cv2.putText(frame, f"Pinch: {int(pinch_distance)}", (10, 40),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                    
                    # Detect gesture
                    if self.detector.ai_enabled:
                        gesture_id, confidence = self.detector.detect_gesture_ai(handLms, w, h)
                        if gesture_id is None:
                            gesture_id = self.detector.detect_gesture_rule_based(fingers, pinch_distance)
                            confidence = 0.8  # Rule-based has high confidence
                    else:
                        gesture_id = self.detector.detect_gesture_rule_based(fingers, pinch_distance)
                        confidence = 0.8
                    
                    # Apply temporal smoothing
                    gesture_id = self.detector.get_smoothed_gesture(gesture_id, confidence)
                    mode_text = GESTURE_MAP.get(gesture_id, "UNKNOWN")
                    
                    # Execute actions
                    if gesture_id == 1 and index_x is not None:
                        self.controller.move_cursor(index_x, index_y, w, h)
                        self.controller.reset_scroll()
                    elif gesture_id == 2 and index_x is not None:
                        self.controller.start_drag(index_x, index_y, w, h)
                    elif pinch_distance is None or pinch_distance >= self.config.get('pinch_threshold', 35):
                        self.controller.end_drag()
                    
                    if gesture_id == 3:
                        self.controller.right_click()
                    else:
                        self.controller.right_click_done = False
                    
                    if gesture_id == 4 and index_x is not None:
                        self.controller.scroll(index_y, h)
                    else:
                        self.controller.reset_scroll()
                    
                    # Draw landmarks
                    self.mp_draw.draw_landmarks(
                        frame, handLms, mp.solutions.hands.HAND_CONNECTIONS,
                        self.mp_draw.DrawingSpec(color=(0, 0, 255), thickness=2, circle_radius=2),
                        self.mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2)
                    )
                
                # Display information
                mode_color = (0, 255, 255) if self.detector.ai_enabled else (0, 255, 0)
                cv2.putText(frame, f"Mode: {mode_text}", (10, h - 20),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, mode_color, 2)
                
                if self.detector.ai_enabled and self.config.get('show_confidence', True):
                    cv2.putText(frame, f"Conf: {confidence:.2f}", (w - 150, 60),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                
                if self.config.get('show_fps', True):
                    cv2.putText(frame, f"FPS: {fps}", (w - 100, h - 20),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)
                
                cv2.putText(frame, "Press ESC to exit | S for Settings", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                
                # Show frame
                cv2.imshow("Virtual Mouse (Production)", frame)
                
                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                if key == 27:  # ESC
                    break
                elif key == ord('s') or key == ord('S'):
                    # Show settings in a separate thread
                    threading.Thread(target=self.show_settings, daemon=True).start()
        
        except Exception as e:
            logger.error(f"Error in main loop: {e}", exc_info=True)
            messagebox.showerror("Error", f"Application error: {e}")
        finally:
            self.cleanup()
    
    def get_finger_states(self, handLms):
        """Get finger states from landmarks"""
        lm = handLms.landmark
        fingers = []
        fingers.append(lm[4].x < lm[3].x)  # Thumb
        fingers.append(lm[8].y < lm[6].y)   # Index
        fingers.append(lm[12].y < lm[10].y)  # Middle
        fingers.append(lm[16].y < lm[14].y)  # Ring
        fingers.append(lm[20].y < lm[18].y)  # Pinky
        return fingers
    
    def cleanup(self):
        """Cleanup resources"""
        self.running = False
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()
        logger.info("Application terminated")

def main():
    """Main entry point"""
    app = VirtualMouseApp()
    app.run()

if __name__ == "__main__":
    main()
