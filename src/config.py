# src/config.py
MODEL_PATH = "best.pt" 
VIDEO_SOURCE = "data/good.mp4" 

# Cấu hình Tracking
TRACKER_CONFIG = "bytetrack.yaml"
CONF_THRESHOLD = 0.5  # Độ tin cậy

# CẤU HÌNH MEDIAPIPE    
MP_CONFIDENCE = 0.5  # Độ tin cậy tối thiểu của MediaPipe
# LOGIC 
GRAB_DISTANCE_THRESHOLD =200      # Khoảng cách pixel giữa ngón tay và tâm vật để coi là "Cầm"
VERIFY_TIME_THRESHOLD = 0.4    # Thời gian phải giữ thao tác để xác nhận hoàn thành bước (giây)
TARGET_CLASSES = [0, 1, 2, 3] # Bottle, Mouse, Phone, Scissors

REQUIRED_TOUCH_FRAMES = 10

MIN_WORK_DURATION = 1.0

HAND_OFF_TIMEOUT = 2.0

CLASS_MAP = {
    0: "step1",
    1: "step2",
    2: "step3",
    3: "step4"
}

# Màu sắc hiển thị (BGR)
COLORS = {
    "step1": (0, 165, 255),
    "step2": (255, 255, 0),
    "step3": (255, 0, 0),
    "step4": (0, 255, 255),
    "HAND_LEFT": (0, 255, 0),
    "HAND_RIGHT": (255, 0, 255) 
}

def get_color(label):
    return COLORS.get(label, (200, 200, 200))