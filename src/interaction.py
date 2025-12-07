# src/interaction.py
import math
from src.config import GRAB_DISTANCE_THRESHOLD

class InteractionEngine:
    def __init__(self):
        pass # Không cần lưu vị trí cũ nữa

    def calculate_distance(self, p1, p2):
        return math.sqrt((p1[0]-p2[0])**2 + (p1[1]-p2[1])**2)

    def process(self, objects, hands):
        current_interactions = []
        if not hands or not objects:
            return current_interactions

        for hand in hands:
            # 1. Lấy tọa độ tay (ưu tiên dùng điểm giữa ngón trỏ và cái)
            index_tip = hand['index_tip']
            thumb_tip = hand['thumb_tip']
            
            # Pinch Point: Điểm thao tác
            px = int((index_tip[0] + thumb_tip[0]) / 2)
            py = int((index_tip[1] + thumb_tip[1]) / 2)

            for obj in objects:
                # Lấy tọa độ hộp bao của vật thể
                x1, y1, x2, y2 = obj['bbox']
                
                # --- [FIX 2] LOGIC POINT-IN-BOX ---
                # Kiểm tra xem điểm Pinch Point có nằm lọt thỏm trong hộp của vật không
                # Mở rộng hộp ra một chút (padding) để dễ bắt hơn (ví dụ: +/- 20 pixel)
                padding = 20
                is_inside_x = (x1 - padding) < px < (x2 + padding)
                is_inside_y = (y1 - padding) < py < (y2 + padding)
                
                if is_inside_x and is_inside_y:
                    # Nếu muốn chắc chắn hơn: Kiểm tra thêm khoảng cách 2 đầu ngón tay (Pinch)
                    # pinch_dist = self.calculate_distance(index_tip, thumb_tip)
                    # if pinch_dist < 50: # Chỉ nhận khi 2 ngón chụm lại
                    
                    current_interactions.append({
                        "hand_id": hand['id'],
                        "item_label": obj['label'],
                        "status": "HOLDING",
                        "distance": 0 # Không quan trọng nữa
                    })
                    
        return current_interactions