# app/ml/classifier.py (реальная версия)
import torch
import torch.nn as nn
from torchvision import transforms, models
from PIL import Image
import json
import os

MODEL_PATH = os.path.join(os.path.dirname(__file__), "best_model.pth")
CLASS_NAMES_PATH = os.path.join(os.path.dirname(__file__), "food101_classes.json")

with open(CLASS_NAMES_PATH, "r") as f:
    CLASS_NAMES = json.load(f)  # список из 101 строки

preprocess = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406],
                         std=[0.229, 0.224, 0.225]),
])

def load_model():
    model = models.efficientnet_b0(pretrained=False)
    num_ftrs = model.classifier[1].in_features
    model.classifier[1] = nn.Linear(num_ftrs, len(CLASS_NAMES))
    model.load_state_dict(torch.load(MODEL_PATH, map_location='cpu'))
    model.eval()
    return model

model = load_model()

def predict(image_path: str, top_k: int = 3):
    img = Image.open(image_path).convert("RGB")
    img_tensor = preprocess(img).unsqueeze(0)

    with torch.no_grad():
        outputs = model(img_tensor)
        probabilities = torch.nn.functional.softmax(outputs[0], dim=0)

    top_probs, top_indices = torch.topk(probabilities, top_k)
    results = []
    for prob, idx in zip(top_probs, top_indices):
        results.append({
            "name": CLASS_NAMES[idx],
            "confidence": round(prob.item() * 100, 2)
        })
    return results