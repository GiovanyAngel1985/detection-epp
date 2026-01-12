import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from dotenv import load_dotenv
from threading import Thread, Lock

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '../config/.env'), override=True)

class EmailSender:
    def __init__(self):
        self.smtp_server = os.getenv('SMTP_SERVER')
        self.port = int(os.getenv('SMTP_PORT'))
        self.user = os.getenv('SMTP_USER')
        self.password = os.getenv('SMTP_PASSWORD')
        self.sender = os.getenv('SENDER_EMAIL')
        self.receiver = os.getenv('RECEIVER_EMAIL')
        self.lock = Lock()

    def send_async(self, subject, body, image_path=None):
        def send():
            try:
                msg = MIMEMultipart()
                msg['From'] = self.sender
                msg['To'] = self.receiver
                msg['Subject'] = subject
                msg.attach(MIMEText(body, 'plain'))
                
                # Adjuntar imagen si existe
                if image_path and os.path.exists(image_path):
                    with open(image_path, 'rb') as f:
                        mime = MIMEBase('image', 'jpeg', filename=os.path.basename(image_path))
                        mime.set_payload(f.read())
                        encoders.encode_base64(mime)
                        mime.add_header('Content-Disposition', 'attachment', filename=os.path.basename(image_path))
                        msg.attach(mime)
                
                with smtplib.SMTP(self.smtp_server, self.port) as server:
                    server.starttls()
                    server.login(self.user, self.password)
                    server.send_message(msg)
                    
                # Opcional: borrar la imagen después de enviar
                if image_path and os.path.exists(image_path):
                    os.remove(image_path)
                    
            except Exception as e:
                print(f"Error enviando email: {e}")
        
        with self.lock:
            Thread(target=send).start()