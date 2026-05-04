# Setup Instructions for Virtual Mouse Project

## Issue: MediaPipe Compatibility

MediaPipe currently supports Python 3.8 through 3.12, but **does NOT support Python 3.13** yet.

## Solution: Install Python 3.11 or 3.12

### Option 1: Install Python 3.11 or 3.12 (Recommended)

1. **Download Python 3.11 or 3.12:**
   - Visit: https://www.python.org/downloads/
   - Download Python 3.11.9 or Python 3.12.7 (latest stable versions)

2. **Install Python:**
   - Run the installer
   - **IMPORTANT:** Check "Add Python to PATH" during installation
   - Choose "Install Now" or "Customize installation"

3. **Verify Installation:**
   ```bash
   py -3.11 --version
   # or
   py -3.12 --version
   ```

4. **Create a Virtual Environment (Recommended):**
   ```bash
   py -3.11 -m venv venv
   # or
   py -3.12 -m venv venv
   ```

5. **Activate Virtual Environment:**
   ```bash
   # Windows PowerShell:
   .\venv\Scripts\Activate.ps1
   
   # Windows Command Prompt:
   venv\Scripts\activate.bat
   ```

6. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

7. **Run the Program:**
   ```bash
   python virtual_mouse_advanced.py
   ```

### Option 2: Use Python Launcher (If you have multiple Python versions)

If you have Python 3.11 or 3.12 installed alongside 3.13:

```bash
# Use Python 3.11
py -3.11 -m pip install -r requirements.txt
py -3.11 virtual_mouse_advanced.py

# Or use Python 3.12
py -3.12 -m pip install -r requirements.txt
py -3.12 virtual_mouse_advanced.py
```

## Quick Test

After installing Python 3.11 or 3.12 and dependencies, test the installation:

```bash
python -c "import cv2; import mediapipe; print('All packages installed successfully!')"
```

## Troubleshooting

- **If MediaPipe still doesn't install:** Make sure you're using Python 3.8-3.12
- **If webcam doesn't work:** Check camera permissions in Windows Settings
- **If mouse control doesn't work:** Run as administrator (may be needed for some systems)

