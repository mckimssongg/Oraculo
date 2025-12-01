import easyocr
import re
import joblib
import os
import numpy as np
from django.conf import settings

# Inicializamos el lector de EasyOCR globalmente para no recargarlo (consume RAM)
# Usamos 'es' (español) y 'en' (inglés) y activamos GPU si está disponible
try:
    reader = easyocr.Reader(['es', 'en'], gpu=False) # GPU False para asegurar compatibilidad en Docker básico
except Exception as e:
    print(f"Error inicializando EasyOCR: {e}")
    reader = None

MODEL_PATH = os.path.join(settings.BASE_DIR, 'ai_core', 'data', 'expense_classifier.pkl')

def clean_text(text_list):
    """Limpia y une la lista de textos detectados"""
    full_text = " ".join(text_list).lower()
    # Eliminar caracteres especiales pero dejar números y letras
    full_text = re.sub(r'[^a-z0-9\s\.\,]', '', full_text)
    return full_text

def predict_category(text):
    """Predice la categoría usando un modelo ML o heurística básica"""
    if os.path.exists(MODEL_PATH):
        try:
            pipeline = joblib.load(MODEL_PATH)
            # El modelo espera una lista o iterable
            prediction = pipeline.predict([text])[0]
            return prediction
        except Exception as e:
            print(f"Error en modelo ML: {e}")
            return None
    
    # Heurística de respaldo (Fallback) si no hay modelo entrenado
    if 'uber' in text or 'gasolinera' in text or 'shell' in text:
        return 'TRANSPORTE'
    if 'supermercado' in text or 'torre' in text or 'walmart' in text:
        return 'SUPERMERCADO'
    if 'restaurante' in text or 'mcdonalds' in text or 'starbucks' in text:
        return 'COMIDA'
    
    return None

def extract_amount(text_list):
    """Intenta encontrar el total en la factura usando Regex"""
    # Buscamos patrones de dinero: Q. 123.45, 123.45, Total: ...
    # Esta es una regex simplificada, se puede mejorar mucho
    full_text = " ".join(text_list)
    matches = re.findall(r'(?:total|tot|pagar)[\s\:\.]*?[Qq]?\.?\s*([0-9]+[\.,][0-9]{2})', full_text, re.IGNORECASE)
    
    if matches:
        # Tomamos el último match que suele ser el total final
        amount_str = matches[-1].replace(',', '.') # Normalizar decimal
        try:
            return float(amount_str)
        except:
            return 0.0
    return 0.0

def process_receipt(image_path):
    """Función principal llamada por Celery"""
    if not reader:
        return {"error": "OCR engine not initialized"}
        
    try:
        # 1. OCR Lectura
        # detail=0 devuelve solo el texto, no las coordenadas
        result = reader.readtext(image_path, detail=0)
        
        # 2. Procesamiento
        cleaned_text = clean_text(result)
        category_id = predict_category(cleaned_text) # Devuelve ID o None
        amount = extract_amount(result)
        
        return {
            "raw_text": cleaned_text,
            "category_suggestion": category_id,
            "amount_suggestion": amount,
            "success": True
        }
    except Exception as e:
        return {"success": False, "error": str(e)}