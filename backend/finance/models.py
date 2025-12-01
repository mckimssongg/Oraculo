from django.db import models

class Categoria(models.Model):
    TIPO_CHOICES = [
        ('FIJO', 'Costo Fijo (Renta, Internet)'),
        ('VARIABLE', 'Gasto Variable (Comida, Ocio)')
    ]
    nombre = models.CharField(max_length=50, unique=True)
    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES)
    # Parametros para simulación
    media_diaria_estimada = models.FloatField(default=0.0)
    std_diaria_estimada = models.FloatField(default=0.0)
    
    def __str__(self): return self.nombre

class Transaccion(models.Model):
    fecha = models.DateField()
    monto = models.DecimalField(max_digits=10, decimal_places=2)
    descripcion = models.CharField(max_length=255, blank=True)
    categoria = models.ForeignKey(Categoria, on_delete=models.SET_NULL, null=True)
    
    # Auditoría de IA
    imagen_factura = models.ImageField(upload_to='facturas/', null=True, blank=True)
    texto_ocr_raw = models.TextField(blank=True)
    es_prediccion_ia = models.BooleanField(default=False)
    confirmado_por_usuario = models.BooleanField(default=False)

    class Meta:
        ordering = ['-fecha']

class ConfiguracionUsuario(models.Model):
    saldo_actual = models.DecimalField(max_digits=12, decimal_places=2)
    umbral_alerta_ruina = models.IntegerField(default=20) # Porcentaje %
    telegram_chat_id = models.CharField(max_length=50, blank=True)
    dias_a_simular = models.IntegerField(default=30)
