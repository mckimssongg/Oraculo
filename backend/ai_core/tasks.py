from celery import shared_task
from .processor import process_receipt
from finance.models import Transaccion, Categoria
import os

@shared_task
def process_receipt_task(transaction_id, image_path):
    """
    Tarea asíncrona que procesa la imagen de una transacción.
    Actualiza la instancia de Transaccion con los resultados.
    """
    print(f"Iniciando procesamiento OCR para Transacción {transaction_id}")
    
    try:
        # Ejecutar el procesador (pesado)
        result = process_receipt(image_path)
        
        if result.get("success"):
            # Buscar la transacción en DB
            tx = Transaccion.objects.get(id=transaction_id)
            
            # Guardar el texto crudo
            tx.texto_ocr_raw = result.get("raw_text", "")
            
            # Actualizar monto si encontramos uno y el actual es 0
            suggestion_amount = result.get("amount_suggestion", 0.0)
            if tx.monto == 0 and suggestion_amount > 0:
                tx.monto = suggestion_amount
            
            # Actualizar categoría si la IA sugiere una (heurística)
            # En un sistema real, mapearíamos el string devuelto a un ID de Categoria
            suggestion_cat_name = result.get("category_suggestion")
            if suggestion_cat_name:
                # Intentamos buscar la categoría por nombre (ej. 'COMIDA')
                # O creamos una temporal si es necesario
                cat, created = Categoria.objects.get_or_create(
                    nombre__icontains=suggestion_cat_name,
                    defaults={'nombre': suggestion_cat_name, 'tipo': 'VARIABLE'}
                )
                tx.categoria = cat
                tx.es_prediccion_ia = True
            
            tx.save()
            print(f"Transacción {transaction_id} actualizada con datos IA.")
            
        else:
            print(f"Fallo en OCR: {result.get('error')}")

    except Transaccion.DoesNotExist:
        print("Transacción no encontrada.")
    except Exception as e:
        print(f"Error crítico en tarea OCR: {e}")