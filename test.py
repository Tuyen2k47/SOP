from ultralytics import YOLO

# Load model đã train
model = YOLO("D:/SOP-AI/best.pt")   # đổi path theo bạn

# File video input
video_path = "D:/SOP-AI/data/done.mp4"

# Chạy detection
results = model.predict(
    source=video_path,
    conf=0.9,       # độ tự tin
    save=True,      # lưu video output
    show=True       # hiển thị khi chạy
)

