import cv2
import time
from ultralytics import YOLO
from threading import Thread
from collections import defaultdict

class PPEDetector:
    def __init__(self, model_path, classes, email_trigger_time=20):
        self.model = YOLO(model_path)
        self.classes = classes
        self.trigger_time = email_trigger_time
        self.last_detection = {cls: time.time() for cls in classes}
        self.alert_status = defaultdict(bool)
        self.email_queue = []

    def process_frame(self, frame):
        results = self.model(frame, verbose=False, device='cpu')[0]
        current_time = time.time()

        detected_classes = set()
        for box in results.boxes:
            cls_id = int(box.cls)
            cls_name = self.model.names[cls_id]
            if cls_name in self.classes:
                detected_classes.add(cls_name)

        # Actualizamos los tiempos de detección
        for cls in self.classes:
            if cls in detected_classes:
                self.last_detection[cls] = current_time
                self.alert_status[cls] = False
            else:
                elapsed = current_time - self.last_detection[cls]
                if elapsed > self.trigger_time and not self.alert_status[cls]:
                    img_path = f'temp_alert_{cls}_{int(current_time)}.jpg'
                    cv2.imwrite(img_path, frame)
                    self.email_queue.append({
                        "subject": "Alerta de Seguridad",
                        "body": f"Alerta: {cls} no detectado por {self.trigger_time}s",
                        "image": img_path
                    })
                    self.alert_status[cls] = True
        
        return results.plot()