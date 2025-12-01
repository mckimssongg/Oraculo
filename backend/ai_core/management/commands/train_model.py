from django.core.management.base import BaseCommand
from finance.models import Transaccion
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
import joblib
import os
from django.conf import settings

class Command(BaseCommand):
    help = 'Entrena el modelo de clasificación de gastos basado en el historial confirmado'

    def handle(self, *args, **options):
        self.stdout.write("Iniciando entrenamiento del modelo de IA...")

        # 1. Obtener datos de entrenamiento (Ground Truth)
        # Solo usamos transacciones confirmadas por el humano y que tengan descripción
        txs = Transaccion.objects.filter(
            confirmado_por_usuario=True
        ).exclude(descripcion__exact="").exclude(categoria__isnull=True)

        count = txs.count()
        if count < 10:
            self.stdout.write(self.style.WARNING(f"Insuficientes datos para entrenar. Se requieren al menos 10, hay {count}."))
            return

        # 2. Preparar Dataset
        X = [t.descripcion for t in txs]
        y = [t.categoria.nombre for t in txs] # Predecimos el nombre de la categoría

        self.stdout.write(f"Entrenando con {count} muestras...")

        # 3. Pipeline de ML (NLP + Clasificación)
        pipeline = Pipeline([
            ('tfidf', TfidfVectorizer(
                max_features=1000,
                strip_accents='unicode',
                lowercase=True
            )),
            ('clf', RandomForestClassifier(
                n_estimators=100,
                n_jobs=-1, # Usar todos los cores
                random_state=42
            ))
        ])

        # 4. Entrenar
        try:
            pipeline.fit(X, y)
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error durante el entrenamiento: {e}"))
            return

        # 5. Guardar Modelo
        model_dir = os.path.join(settings.BASE_DIR, 'ai_core', 'data')
        os.makedirs(model_dir, exist_ok=True)
        model_path = os.path.join(model_dir, 'expense_classifier.pkl')
        
        joblib.dump(pipeline, model_path)
        
        self.stdout.write(self.style.SUCCESS(f"Modelo entrenado y guardado exitosamente en: {model_path}"))
