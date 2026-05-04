# Advanced Virtual Mouse with AI Gesture Recognition

An intelligent virtual mouse system that uses hand gestures to control your computer, with optional AI model support for improved gesture recognition.

## Features

- **Rule-Based Gesture Detection**: Works immediately without training
- **AI Model Support**: Train a custom model for improved accuracy
- **Multiple Gestures**: 7 different gesture modes
- **Smooth Control**: Real-time hand tracking with MediaPipe
- **Drawing Mode**: Draw on webcam feed
- **Copy/Paste Support**: Keyboard shortcuts via gestures

## Gesture Controls

1. **Move Cursor**: Index finger up only
2. **Left Click / Drag**: Thumb + Index pinch (hold for drag)
3. **Right Click**: Index + Middle fingers up
4. **Scroll**: Open palm (4 fingers up), move hand up/down
5. **Drawing**: Pinky finger up only
6. **Copy**: Ring + Pinky up
7. **Paste**: Thumb + Ring + Pinky up

## Installation

### Prerequisites

- Python 3.8 - 3.12 (MediaPipe doesn't support Python 3.13 yet)
- Webcam
- Windows/Linux/Mac

### Step 1: Install Python 3.11 or 3.12

If you have Python 3.13, install Python 3.11:
```bash
winget install Python.Python.3.11
```

### Step 2: Install Dependencies

```bash
py -3.11 -m pip install -r requirements.txt
```

Or manually:
```bash
py -3.11 -m pip install opencv-python mediapipe numpy pyautogui pandas scikit-learn
```

**Important**: Make sure protobuf version is compatible:
```bash
py -3.11 -m pip install "protobuf<5,>=4.25.3"
```

## Usage

### Quick Start (Rule-Based Mode)

Simply run the main program - it works immediately without training:

```bash
py -3.11 virtual_mouse_advanced.py
```

### AI Model Training (Optional)

For improved gesture recognition, you can train a custom AI model:

#### Step 1: Collect Training Data

```bash
py -3.11 collect_gesture_data.py
```

**Instructions:**
- Press **1-7** to select a gesture label
- Press **S** to start/stop collecting data
- Make the gesture while collection is active
- Collect 50-100 samples per gesture for best results
- Press **ESC** to exit

#### Step 2: Train the Model

```bash
py -3.11 train_gesture_model.py
```

This will:
- Load collected data
- Train a Random Forest classifier
- Save the model as `gesture_classifier.pkl`
- Display accuracy metrics

#### Step 3: Use AI Mode

Run the main program again - it will automatically detect and use the trained model:

```bash
py -3.11 virtual_mouse_advanced.py
```

The program will show "AI Mode" if the model is loaded successfully.

## File Structure

```
miniproject01/
├── virtual_mouse_advanced.py    # Main program (rule-based + AI)
├── collect_gesture_data.py      # Data collection script
├── train_gesture_model.py        # Model training script
├── requirements.txt              # Python dependencies
├── gesture_data.csv              # Collected training data (generated)
└── gesture_classifier.pkl        # Trained model (generated)
```

## Troubleshooting

### MediaPipe Import Error

If you get `AttributeError: 'SymbolDatabase' object has no attribute 'GetPrototype'`:

1. Check protobuf version:
   ```bash
   py -3.11 -m pip list | findstr protobuf
   ```

2. Downgrade protobuf if needed:
   ```bash
   py -3.11 -m pip install "protobuf<5,>=4.25.3"
   ```

3. If TensorFlow is installed, uninstall it (not needed for MediaPipe Hands):
   ```bash
   py -3.11 -m pip uninstall tensorflow -y
   ```

### Webcam Not Working

- Check camera permissions in Windows Settings
- Ensure no other application is using the camera
- Try changing camera index: `cap = cv2.VideoCapture(1)` instead of `0`

### Mouse Control Not Working

- Run as administrator (may be needed on some systems)
- Check PyAutoGUI fail-safe (move mouse to corner to disable)
- Ensure hand is clearly visible to camera

### Low AI Model Accuracy

- Collect more training data (aim for 100+ samples per gesture)
- Vary hand positions and angles during collection
- Ensure good lighting conditions
- Check that gestures are distinct from each other

## Tips for Best Results

1. **Lighting**: Ensure good, even lighting on your hand
2. **Background**: Use a plain background for better detection
3. **Distance**: Keep hand 30-60cm from camera
4. **Stability**: Keep hand steady when making gestures
5. **Training**: Collect diverse samples (different angles, positions)

## Keyboard Shortcuts

- **ESC**: Exit program
- **C**: Clear drawing overlay

## Technical Details

- **Hand Detection**: MediaPipe Hands (21 landmarks)
- **AI Model**: Random Forest Classifier (100 trees)
- **Normalization**: Wrist-anchored, distance-scaled landmarks
- **Features**: 42 features (21 x-coordinates + 21 y-coordinates)

## License

This project is for educational purposes (B.Tech AIML Mini-Project).

## Credits

- MediaPipe by Google
- OpenCV
- PyAutoGUI
- scikit-learn

