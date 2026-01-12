from ultralytics import YOLO
import argparse

def train_model(data_path, model_name='detection_ppe.pt', epochs=100, imgsz=640):
    model = YOLO(model_name)

    results = model.train(
        data = data_path,
        epochs = epochs,
        imgsz = imgsz,
        batch = 8,
        device = 'cpu', # Usar 'cuda' si se tiene gpu
        project = 'models/custom_ppe_model',
        name = 'ppe_detection'
    )

    # Exportamos a formato de OpenVINO para optimizar en CPU
    model.export(format='openvino')

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', type=str, required=True, help='Ruta al archivo YAML del dataset')
    parser.add_argument('--epochs', type=int, default=100)
    args = parser.parse_args()

    train_model(args.data, epochs=args.epochs)