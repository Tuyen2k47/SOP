# src/sop_engine.py
import json
import time
import os
from datetime import datetime
from src.config import (
    REQUIRED_TOUCH_FRAMES, 
    MIN_WORK_DURATION, 
    HAND_OFF_TIMEOUT
)

class SOPEngine:
    def __init__(self, rules_path):
        with open(rules_path, 'r') as f:
            data = json.load(f)
            self.steps = data['steps']
            self.process_name = data['process_name']
            
        self.current_step_index = 0 
        self.is_completed = False
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.report_logs = []
        self.REPORT_FOLDER = "reports"
        # Biến theo dõi hành động
        self.holding_start_time = None 
        self.step_start_clock = time.time() # Để tính tổng thời gian quy trình
        # --- KHỞI TẠO BIẾN TRẠNG THÁI (STATE MACHINE) ---
        self.state = "WAITING_HAND" 
        # Các trạng thái: 
        # 1. WAITING_HAND: Chờ tay chạm vào vật đủ lâu
        # 2. WORKING: Đang thao tác (hoặc vừa rút tay ra tạm thời)
        
        self.consecutive_touch_frames = 0 # Đếm số frame chạm liên tiếp (chống nhiễu)
        self.start_work_time = 0          # Thời điểm bắt đầu công việc
        self.last_touch_time = 0          # Thời điểm cuối cùng tay còn chạm vật

    def update(self, current_interactions):
        """
        Input: current_interactions (List các vật đang bị tay chạm từ interaction.py)
        """
        
        if self.is_completed:
            return {"step_id": "DONE", "description": "HOAN THANH", "status": "COMPLETED", "timer_ratio": 0.0}

        current_step = self.steps[self.current_step_index]
        target_label = current_step['target_object']
        
        # Kiểm tra: Có bàn tay nào đang chạm vật thể mục tiêu không?
        is_being_touched = any(inter['item_label'] == target_label for inter in current_interactions)
        
        status_msg = f"WAITING HAND: {target_label}"
        timer_ratio = 0.0
        now = time.time()

        # --- LOGIC STATE MACHINE ---

        # TRẠNG THÁI 1: CHỜ BẮT ĐẦU
        if self.state == "WAITING_HAND":
            if is_being_touched:
                self.consecutive_touch_frames += 1
                # Chỉ bắt đầu khi chạm liên tục đủ số frames (Lọc nhiễu quệt tay)
                if self.consecutive_touch_frames >= REQUIRED_TOUCH_FRAMES:
                    self.state = "WORKING"
                    self.start_work_time = now - (REQUIRED_TOUCH_FRAMES * 0.03) # Bù trừ thời gian frame
                    self.last_touch_time = now
                    print(f"[SOP] START Step {current_step['step_id']} ({target_label})")
            else:
                self.consecutive_touch_frames = 0 # Reset nếu buông tay quá sớm

        # TRẠNG THÁI 2: ĐANG LÀM VIỆC (WORKING)
        elif self.state == "WORKING":
            # Tính tổng thời gian đã làm việc tới lúc này
            work_duration = self.last_touch_time - self.start_work_time
            
            if is_being_touched:
                # A. Tay đang chạm -> Cập nhật thời gian active
                self.last_touch_time = now
                status_msg = f"WORKING... ({work_duration:.1f}s)"
                timer_ratio = 1.0 # Thanh hiển thị đầy khi đang làm
            else:
                # B. Tay đã rút ra -> Bắt đầu đếm ngược (Cool-down)
                idle_time = now - self.last_touch_time
                
                # Nếu đã rút tay quá thời gian quy định -> CHỐT
                if idle_time > HAND_OFF_TIMEOUT:
                    # Kiểm tra xem đã làm đủ lâu chưa?
                    if work_duration > MIN_WORK_DURATION:
                        self._complete_step(current_step, work_duration)
                        status_msg = "PASSED"
                    else:
                        # Làm quá nhanh (chạm cái rồi bỏ) -> Reset, bắt làm lại
                        print(f"[SOP] Fail: Duration too short ({work_duration:.1f}s). Resetting.")
                        self.state = "WAITING_HAND"
                        self.consecutive_touch_frames = 0
                else:
                    # Đang chờ xem có quay lại không -> Hiển thị đếm ngược trên thanh bar
                    countdown = HAND_OFF_TIMEOUT - idle_time
                    status_msg = f"VERIFYING... (Leave hand: {countdown:.1f}s)"
                    # Thanh bar sẽ tụt dần để báo hiệu người dùng "Đừng chạm vào nữa"
                    timer_ratio = countdown / HAND_OFF_TIMEOUT

        return {
            "step_id": current_step['step_id'],
            "description": current_step['description'],
            "status": status_msg,
            "timer_ratio": timer_ratio
        }

    def _complete_step(self, step_info, duration):
        print(f"[SUCCESS] Step {step_info['step_id']} Done. Work Duration: {duration:.2f}s")
        
        self.report_logs.append({
            "step_id": step_info['step_id'],
            "object": step_info['target_object'],
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "duration": round(duration, 2)
        })
        
        self.current_step_index += 1
        
        # Reset trạng thái về chờ tay cho bước tiếp theo
        self.state = "WAITING_HAND"
        self.consecutive_touch_frames = 0
        
        if self.current_step_index >= len(self.steps):
            self.is_completed = True
            self.save_report()

    def save_report(self):
        os.makedirs(self.REPORT_FOLDER, exist_ok=True)
        filename = f"report_{self.session_id}.json"
        full_path = os.path.join(self.REPORT_FOLDER, filename)
        
        final_data = {
            "session_id": self.session_id,
            "process_name": self.process_name,
            "total_steps": len(self.steps),
            "summary": self.report_logs
        }
        
        with open(full_path, 'w') as f:
            json.dump(final_data, f, indent=4)
        print(f"[SYSTEM] Report saved: {full_path}")

    def save_report(self):
        os.makedirs(self.REPORT_FOLDER, exist_ok=True)
        filename = f"report_{self.session_id}.json"
        full_path = os.path.join(self.REPORT_FOLDER, filename)
        
        final_data = {
            "session_id": self.session_id,
            "process_name": self.process_name,
            "total_steps": len(self.steps),
            "summary": self.report_logs
        }
        
        with open(full_path, 'w') as f:
            json.dump(final_data, f, indent=4)
        print(f"[SYSTEM] Report saved: {full_path}")