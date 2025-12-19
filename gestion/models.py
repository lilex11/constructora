# gestion/models.py

from django.db import models
from django.db.models import Sum

class Bodega(models.Model):
    id_bodega = models.AutoField(primary_key=True)
    nombre_bodega = models.CharField(max_length=100)
    tipo = models.CharField(max_length=10, choices=[('CENTRAL', 'Central'), ('LOCAL', 'Local')])
    ubicacion = models.CharField(max_length=200)
    
    def __str__(self):
        return self.nombre_bodega

class Material(models.Model):
    id_material = models.AutoField(primary_key=True)
    codigo_material = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=100)
    unidad_medida = models.CharField(max_length=10, blank=True, default='')
    stock_minimo = models.IntegerField(default=0)
    estado = models.BooleanField(default=True)
    
    def __str__(self):
        return self.nombre
    
    @property
    def stock_actual(self):
        """Calcula el stock actual sumando entradas y restando salidas"""
        entradas = Movimiento.objects.filter(
            id_material=self, 
            tipo_movimiento='ENTRADA'
        ).aggregate(total=Sum('cantidad'))['total'] or 0
        
        salidas = Movimiento.objects.filter(
            id_material=self, 
            tipo_movimiento='SALIDA'
        ).aggregate(total=Sum('cantidad'))['total'] or 0
        
        return entradas - salidas
    
    def estado_stock(self):
        """Devuelve el estado del stock"""
        stock_actual = self.stock_actual
        if stock_actual <= 0:
            return "SIN_STOCK"
        elif stock_actual <= self.stock_minimo:
            return "STOCK_BAJO" 
        else:
            return "STOCK_NORMAL"
    def __str__(self):
        return self.nombre

class Proyecto(models.Model):
    id_proyecto = models.AutoField(primary_key=True)
    nombre_proyecto = models.CharField(max_length=100)
    fecha_inicio = models.DateField()
    fecha_termino = models.DateField(null=True, blank=True)
    estado = models.CharField(max_length=20, choices=[
        ('ACTIVO', 'Activo'), 
        ('INACTIVO', 'Inactivo'), 
        ('COMPLETADO', 'Completado')
    ], default='ACTIVO')
    
    def __str__(self):
        return self.nombre_proyecto

class Movimiento(models.Model):
    id_movimiento = models.AutoField(primary_key=True)
    tipo_movimiento = models.CharField(max_length=10, choices=[
        ('ENTRADA', 'Entrada'),
        ('SALIDA', 'Salida'), 
        ('AJUSTE', 'Ajuste')
    ])
    fecha_movimiento = models.DateTimeField(auto_now_add=True)
    cantidad = models.IntegerField()
    id_material = models.ForeignKey(Material, on_delete=models.RESTRICT)
    id_bodega = models.ForeignKey(Bodega, on_delete=models.RESTRICT)
    id_proyecto = models.ForeignKey(Proyecto, on_delete=models.RESTRICT, null=True, blank=True)
    
    def __str__(self):
        return f"{self.tipo_movimiento} - {self.id_material.nombre}"
    
class Proveedor(models.Model):
    id_proveedor = models.AutoField(primary_key=True)
    ruc = models.CharField(max_length=11, unique=True)
    nombre = models.CharField(max_length=200)
    telefono = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    direccion = models.TextField(blank=True)
    estado = models.BooleanField(default=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.nombre} (RUC: {self.ruc})"
    
