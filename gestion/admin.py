from django.contrib import admin

# Register your models here.

from .models import Bodega, Material, Proyecto, Movimiento, Proveedor

@admin.register(Proveedor)
class ProveedorAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'ruc', 'telefono', 'email', 'estado']
    list_filter = ['estado']
    search_fields = ['nombre', 'ruc']

@admin.register(Bodega)
class BodegaAdmin(admin.ModelAdmin):
    list_display = ['nombre_bodega', 'tipo', 'ubicacion']
    list_filter = ['tipo']
    search_fields = ['nombre_bodega', 'ubicacion']

@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ['codigo_material', 'nombre', 'unidad_medida', 'stock_minimo', 'estado']
    list_filter = ['estado']
    search_fields = ['codigo_material', 'nombre']

@admin.register(Proyecto)
class ProyectoAdmin(admin.ModelAdmin):
    list_display = ['nombre_proyecto', 'fecha_inicio', 'fecha_termino', 'estado']
    list_filter = ['estado']
    search_fields = ['nombre_proyecto']

@admin.register(Movimiento)
class MovimientoAdmin(admin.ModelAdmin):
    list_display = ['tipo_movimiento', 'fecha_movimiento', 'id_material', 'id_bodega', 'cantidad']
    list_filter = ['tipo_movimiento', 'fecha_movimiento']
    search_fields = ['id_material__nombre']
