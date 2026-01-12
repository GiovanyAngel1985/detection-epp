from detection_module import PPEDetector
from email_handler import EmailSender
import cv2
import time

# Configuración
MODEL_PATH = r'D:\emprendimiento\Emprendimiento\Detection_PPE\models\custom_ppe_model\ppe.pt'
CLASSES = ['casco', 'chaleco', 'mascarilla']
EMAIL_TRIGGER = 20 # segundos

def main():
    detector = PPEDetector(MODEL_PATH, CLASSES, EMAIL_TRIGGER)
    email_sender = EmailSender()

    cap = cv2.VideoCapture(0)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        processed_frame = detector.process_frame(frame)
        cv2.imshow('PPE Detection', processed_frame)

        # Procesamiento de cola de alertas
        while detector.email_queue:
            alert = detector.email_queue.pop(0)
            email_sender.send_async("Alerta de Seguridad", alert)

        key = cv2.waitKey(1)
        if key == ord('q'): # Salir al presionar q
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()