from rest_framework import serializers
from .models import Transaccion, Categoria, ConfiguracionUsuario

class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = '__all__'

class TransaccionSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.ReadOnlyField(source='categoria.nombre')
    
    class Meta:
        model = Transaccion
        fields = '__all__'
        read_only_fields = ('texto_ocr_raw', 'es_prediccion_ia')

class ConfiguracionUsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConfiguracionUsuario
        fields = '__all__'