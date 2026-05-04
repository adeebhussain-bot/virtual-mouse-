# Virtual Mouse - Complete Gesture Manual

## 📖 **Welcome**

This manual explains all available gestures for the Enhanced Virtual Mouse system. Learn how to control your computer using hand gestures!

---

## 🎯 **Quick Start**

1. **Start the program**: Run `python virtual_mouse_advanced.py`
2. **Position yourself**: Sit 2-3 feet from your webcam
3. **Make gestures**: Follow the instructions below
4. **Exit**: Press `ESC` key or move mouse to corner (failsafe)

---

## 🖱️ **Basic Mouse Controls**

### 1. **Move Cursor**
- **Gesture**: Extend only your **index finger** (keep other fingers down)
- **Action**: Moves the mouse cursor smoothly on screen
- **Tips**: 
  - Movement is smoothed for precision
  - Small hand tremors are automatically filtered
  - Point naturally and the cursor follows

```
    ✋ → 👆 (Index finger up only)
```

---

### 2. **Left Click / Click**
- **Gesture**: Bring your **thumb and index finger** together (pinch)
- **Action**: Left mouse click
- **How it works**: 
  - Quick pinch = Single click
  - Hold pinch + move = Drag and drop
- **Tips**:
  - Keep thumb and index finger close (within 35 pixels)
  - Release to complete the action

```
    👌 (Thumb + Index pinched)
```

---

### 3. **Drag and Drop**
- **Gesture**: Pinch thumb + index finger and **keep holding** while moving
- **Action**: Drags objects on screen
- **Steps**:
  1. Pinch thumb + index finger
  2. Keep them together
  3. Move your hand to drag
  4. Release (spread fingers) to drop
- **Tips**:
  - Smooth dragging without smoothing filter
  - Great for moving files, windows, or objects

---

### 4. **Right Click**
- **Gesture**: Extend **index and middle fingers** together (peace sign ✌️)
- **Action**: Right mouse click
- **Tips**:
  - Hold the gesture for 0.5 seconds
  - Cooldown prevents multiple clicks
  - Useful for context menus

```
    ✌️ (Index + Middle fingers up)
```

---

### 5. **Scroll**
- **Gesture**: Extend **all four fingers** (index, middle, ring, pinky) - open palm
- **Action**: Scroll up/down
- **How to use**:
  1. Show open palm (4 fingers up)
  2. Move hand up = Scroll up
  3. Move hand down = Scroll down
- **Tips**:
  - Vertical movement controls scrolling
  - Threshold: 20 pixels to avoid jitter
  - Works in browsers, documents, etc.

```
    ✋ (Open palm - 4 fingers up)
```

---

## 🔊 **Media & Volume Controls**

### 6. **Volume Up**
- **Gesture**: Extend **thumb only** (all other fingers down)
- **Action**: Increase system volume
- **Tips**:
  - Cooldown: 0.5 seconds between actions
  - Hold gesture to increase volume multiple times

```
    👍 (Thumb up only)
```

---

### 7. **Volume Down**
- **Gesture**: Extend **index and pinky finger only** (all other fingers down)
- **Action**: Decrease system volume
- **Tips**:
  - Cooldown: 0.5 seconds between actions
  - Hold gesture to decrease volume multiple times
  - Different from cursor movement (which uses index finger only)

```
    🤟 (Index + Pinky fingers up)
```

---

### 8. **Mute**
- **Gesture**: Make a **fist** (no fingers extended) briefly
- **Action**: Mute/unmute system volume
- **Tips**:
  - Must be brief (< 0.3 seconds)
  - Longer fist (3 seconds) = Lock screen (see below)

```
    ✊ (Fist - no fingers up)
```

---

### 9. **Play/Pause Media**
- **Gesture**: **Peace sign** - extend index + middle fingers (✌️)
- **Action**: Play or pause media playback
- **Tips**:
  - Works with music, videos, etc.
  - Cooldown prevents rapid toggling
  - Same gesture as right click, but media control has priority

```
    ✌️ (Index + Middle - Peace sign)
```

---

## 🖼️ **Zoom & Screenshot**

### 10. **Zoom In**
- **Gesture**: Start with thumb + index pinched, then **spread them apart**
- **Action**: Zoom in (Ctrl + Plus)
- **How it works**:
  - Pinch thumb + index finger
  - Spread fingers wider = Zoom in
  - Threshold: 15 pixels change
- **Tips**:
  - Works in browsers, image viewers, PDF readers
  - Cooldown: 0.2 seconds between zoom actions
  - Only works when not dragging

```
    👌 → 👉👈 (Spread fingers apart)
```

---

### 11. **Zoom Out**
- **Gesture**: Start with thumb + index spread, then **pinch them together**
- **Action**: Zoom out (Ctrl + Minus)
- **How it works**:
  - Start with fingers apart
  - Bring thumb + index closer = Zoom out
- **Tips**:
  - Reverse of zoom in
  - Smooth zoom control

```
    👉👈 → 👌 (Pinch fingers together)
```

---

### 12. **Screenshot**
- **Gesture**: **Double pinch** quickly (pinch, release, pinch again within 0.5 seconds)
- **Action**: Takes a screenshot, saves as `screenshot.png`
- **Steps**:
  1. Pinch thumb + index
  2. Release quickly
  3. Pinch again immediately (within 0.5 seconds)
- **Tips**:
  - Must be rapid double pinch
  - Visual feedback when screenshot is taken
  - File saved in program directory

```
    👌 → 👆 → 👌 (Double pinch quickly)
```

---

## 🪟 **Window Management**

### 13. **Maximize Window**
- **Gesture**: Extend **ring + pinky fingers**, then **swipe hand upward**
- **Action**: Maximizes current window (Win + Up)
- **Steps**:
  1. Show ring + pinky fingers (keep thumb, index, middle down)
  2. Swipe hand upward (120+ pixels)
- **Tips**:
  - Ring + pinky activates window control mode
  - Cooldown: 0.5 seconds between gestures

```
    🖖 → ⬆️ (Ring + Pinky, then swipe up)
```

---

### 14. **Minimize Window**
- **Gesture**: Extend **ring + pinky fingers**, then **swipe hand downward**
- **Action**: Minimizes current window (Win + Down)

```
    🖖 → ⬇️ (Ring + Pinky, then swipe down)
```

---

### 15. **Snap Window Right**
- **Gesture**: Extend **ring + pinky fingers**, then **swipe hand right**
- **Action**: Snaps window to right half of screen (Win + Right)

```
    🖖 → ➡️ (Ring + Pinky, then swipe right)
```

---

### 16. **Snap Window Left**
- **Gesture**: Extend **ring + pinky fingers**, then **swipe hand left**
- **Action**: Snaps window to left half of screen (Win + Left)

```
    🖖 → ⬅️ (Ring + Pinky, then swipe left)
```

---

## 🔄 **Application Control**

### 17. **Switch to Next App**
- **Gesture**: **Swipe wrist horizontally to the right** (in normal mode)
- **Action**: Alt + Tab (switch to next application)
- **Tips**:
  - Swipe must be 120+ pixels
  - Works when ring + pinky are NOT extended
  - Cooldown prevents rapid switching

```
    ➡️ (Swipe wrist right)
```

---

### 18. **Switch to Previous App**
- **Gesture**: **Swipe wrist horizontally to the left** (in normal mode)
- **Action**: Alt + Shift + Tab (switch to previous application)

```
    ⬅️ (Swipe wrist left)
```

---

## 🔒 **System Controls**

### 19. **Lock Screen**
- **Gesture**: Make a **fist and hold for 3 seconds**
- **Action**: Locks Windows workstation
- **Steps**:
  1. Make a fist (no fingers up)
  2. Hold for 3 seconds
  3. Screen locks automatically
- **Tips**:
  - Must hold for full 3 seconds
  - Visual feedback when locking
  - Safety feature to prevent accidental locks

```
    ✊ (Hold fist for 3 seconds)
```

---

## ⌨️ **Virtual Keypad (QWERTY Layout)**

### 20. **Use Virtual Keypad**
- **Gesture**: **Pinch thumb + index finger** while pointing at a keypad key
- **Action**: Types the key you're pointing at
- **Layout**: Full QWERTY alphabetical keyboard layout
- **Available Keys**:
  - **Letters**: A-Z (all 26 letters in QWERTY format)
  - **Numbers**: 0-9
  - **Special Keys**: 
    - ⌫ (Backspace)
    - ⏎ (Enter)
    - Esc (Escape)
    - Tab
    - Space
    - Shift
    - Ctrl
    - Alt

**QWERTY Keypad Layout:**
```
┌─────┬─────┬─────┬─────┬─────┬─────┬─────┬─────┬─────┬─────┐
│  Q  │  W  │  E  │  R  │  T  │  Y  │  U  │  I  │  O  │  P  │
├─────┼─────┼─────┼─────┼─────┼─────┼─────┼─────┼─────┼─────┤
│  A  │  S  │  D  │  F  │  G  │  H  │  J  │  K  │  L  │ ⌫   │
├─────┼─────┼─────┼─────┼─────┼─────┼─────┼─────┼─────┼─────┤
│  Z  │  X  │  C  │  V  │  B  │  N  │  M  │  ,  │  .  │  /  │
├─────┴─────┴─────┴─────┴─────┴─────┴─────┴─────┴─────┴─────┤
│  Space Bar (Long)                                          │
├─────┬─────┬─────┬─────┬─────┬─────┬─────┬─────┬─────┬─────┤
│  1  │  2  │  3  │  4  │  5  │  6  │  7  │  8  │  9  │  0  │
├─────┴─────┴─────┴─────┴─────┴─────┴─────┴─────┴─────┴─────┤
│  Tab  │  Shift  │  Ctrl  │  Alt  │  Esc  │  ⏎ (Enter)     │
└───────┴─────────┴────────┴───────┴───────┴────────────────┘
```

**How to use:**
1. Look at the QWERTY keypad overlay on the camera feed
2. Point your index finger at the desired letter, number, or key
3. Pinch thumb + index finger while pointing at the key
4. Key is typed!

**Tips:**
- QWERTY layout matches standard keyboard arrangement
- Keypad is visible on camera feed for easy reference
- Cooldown: 0.3 seconds between key presses
- Perfect for typing text, URLs, passwords, or any alphabetical input
- Use Shift key combination for uppercase letters (hold Shift + letter)
- Space bar is large for easy access

---

## 📊 **Gesture Reference Table**

| # | Gesture | Action | Priority |
|---|---------|--------|----------|
| 1 | Index finger up | Move cursor | Normal |
| 2 | Thumb + Index pinch | Left click | High |
| 3 | Thumb + Index pinch + move | Drag & drop | High |
| 4 | Index + Middle up | Right click / Play/Pause | High |
| 5 | Open palm (4 fingers) | Scroll | High |
| 6 | Thumb only | Volume Up | Medium |
| 7 | Index only | Volume Down / Move cursor | Medium |
| 8 | Fist (brief) | Mute | Medium |
| 9 | Fist (3 sec) | Lock screen | High |
| 10 | Thumb + Index spread | Zoom in | Medium |
| 11 | Thumb + Index pinch | Zoom out | Medium |
| 12 | Double pinch | Screenshot | High |
| 13 | Ring + Pinky + Swipe up | Maximize | High |
| 14 | Ring + Pinky + Swipe down | Minimize | High |
| 15 | Ring + Pinky + Swipe right | Snap right | High |
| 16 | Ring + Pinky + Swipe left | Snap left | High |
| 17 | Wrist swipe right | Next app | Medium |
| 18 | Wrist swipe left | Previous app | Medium |
| 19 | Pinch on keypad | Type key | High |

---

## 💡 **Tips for Best Results**

### **Lighting**
- Use good lighting (face the light source)
- Avoid backlighting
- Ensure hand is clearly visible

### **Distance**
- Sit 2-3 feet from camera
- Keep hand in camera view
- Don't get too close or far

### **Hand Position**
- Keep hand steady when possible
- Make clear, deliberate gestures
- Avoid rapid, jerky movements

### **Gesture Clarity**
- Extend fingers fully when needed
- Keep unwanted fingers down
- Practice makes perfect!

### **Common Issues**

**Problem**: Gestures not recognized
- **Solution**: Ensure good lighting and clear hand visibility

**Problem**: Cursor movement is jumpy
- **Solution**: Smoothing is enabled, but reduce hand tremor

**Problem**: Multiple actions triggering
- **Solution**: Cooldowns prevent this, but make clearer gestures

**Problem**: Keypad not working
- **Solution**: Pinch must be on the key area, check camera feed

---

## ⚙️ **Advanced Configuration**

You can adjust these settings in the code if needed:

```python
# Smoothing (cursor movement)
SMOOTHING_ALPHA = 0.4      # 0-1, higher = less smoothing
DEAD_ZONE_RADIUS = 5       # pixels, higher = more stability

# Gesture thresholds
pinch_threshold = 35       # pixels for pinch detection
ZOOM_THRESHOLD = 15        # pixels change for zoom
SWIPE_THRESHOLD = 120      # pixels for swipe detection

# Cooldowns (seconds)
ACTION_COOLDOWN = 0.5      # Volume/media actions
ZOOM_COOLDOWN = 0.2        # Zoom actions
KEYPRESS_COOLDOWN = 0.3    # Keypad presses
```

---

## 🎓 **Learning Path**

### **Beginner** (Start here!)
1. Move cursor (index finger)
2. Left click (pinch)
3. Right click (peace sign)
4. Scroll (open palm)

### **Intermediate**
5. Drag and drop
6. Volume controls
7. Media play/pause
8. Virtual keypad

### **Advanced**
9. Zoom in/out
10. Screenshot
11. Window management
12. App switching
13. Lock screen

---

## 🆘 **Troubleshooting**

### **Program won't start**
- Check webcam is connected
- Ensure Python dependencies are installed
- Try running as administrator

### **Webcam not detected**
- Check camera permissions
- Close other apps using camera
- Try camera index 1 or 2 in code

### **Gestures too sensitive/not sensitive enough**
- Adjust thresholds in code
- Modify `pinch_threshold` for click sensitivity
- Change `SMOOTHING_ALPHA` for cursor smoothness

### **Performance issues**
- Close unnecessary programs
- Reduce camera resolution in code
- Check system resources

---

## 📞 **Quick Reference Card**

**Copy and print this for easy reference:**

```
BASIC CONTROLS
👆 Index finger          → Move cursor
👌 Pinch                 → Click / Drag
✌️  Peace sign            → Right click
✋ Open palm              → Scroll

MEDIA & VOLUME
👍 Thumb only            → Volume Up
👆 Index only            → Volume Down
✊ Fist (brief)          → Mute
✌️  Peace sign            → Play/Pause

ZOOM & SCREENSHOT
👉👈 Spread fingers      → Zoom In
👌 Pinch tighter         → Zoom Out
👌👌 Double pinch        → Screenshot

WINDOW CONTROL
🖖 Ring+Pinky + Swipe    → Window actions
➡️⬅️ Wrist swipe         → Switch apps

SYSTEM
✊ Fist (3 sec)          → Lock screen
⌨️  Pinch on keypad      → Type keys
```

---

## 📚 **Additional Resources**

- **Full Documentation**: See `IMPLEMENTATION_SUMMARY.md`
- **Feature Suggestions**: See `FEATURE_SUGGESTIONS.md`
- **Code Improvements**: See `IMPROVEMENTS_SUGGESTIONS.md`

---

## 🎉 **You're Ready!**

You now know all the gestures! Start with the basics and gradually learn the advanced features. Practice makes perfect!

**Happy Gesturing!** 🎊

---

*Last Updated: Enhanced Virtual Mouse v2.0*
*Total Gestures: 20+*
*Features: Smoothing, Dead Zone, Enhanced Keypad, Window Management, Zoom, Screenshot*
