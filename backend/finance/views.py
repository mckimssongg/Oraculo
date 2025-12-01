from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.shortcuts import get_object_or_404
import datetime

from .models import Transaccion, Categoria, ConfiguracionUsuario
from .serializers import TransaccionSerializer, CategoriaSerializer, ConfiguracionUsuarioSerializer
from .engine import simular_futuro
from ai_core.tasks import process_receipt_task

class TransaccionViewSet(viewsets.ModelViewSet):
    queryset = Transaccion.objects.all()
    serializer_class = TransaccionSerializer
    parser_classes = (MultiPartParser, FormParser) # Para subir imágenes

    def perform_create(self, serializer):
        # Guardamos la transacción primero
        instance = serializer.save()
        
        # Si tiene imagen, lanzamos la tarea asíncrona
        if instance.imagen_factura:
            # Importante: Pasar la ruta del archivo, no el objeto archivo
            image_path = instance.imagen_factura.path
            process_receipt_task.delay(instance.id, image_path)

class CategoriaViewSet(viewsets.ModelViewSet):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer

class DashboardViewSet(viewsets.ViewSet):
    """
    ViewSet especial para manejar la simulación y datos del dashboard
    """
    
    @action(detail=False, methods=['get'])
    def simulation(self, request):
        # 1. Obtener configuración del usuario (o crear default)
        config, _ = ConfiguracionUsuario.objects.get_or_create(
            id=1, defaults={'saldo_actual': 0.0}
        )
        
        # 2. Correr Monte Carlo
        resultado = simular_futuro(
            saldo_inicial=config.saldo_actual,
            dias=config.dias_a_simular
        )
        
        # 3. Empaquetar respuesta
        return Response({
            "config": ConfiguracionUsuarioSerializer(config).data,
            "simulation": resultado
        })

    @action(detail=False, methods=['post'])
    def update_balance(self, request):
        config, _ = ConfiguracionUsuario.objects.get_or_create(id=1)
        new_balance = request.data.get('saldo_actual')
        if new_balance is not None:
            config.saldo_actual = new_balance
            config.save()
            return Response({'status': 'updated'})
        return Response({'error': 'saldo_actual required'}, status=400)