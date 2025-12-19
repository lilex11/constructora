from django import forms
from .models import Material, Movimiento, Bodega, Proyecto

class MaterialForm(forms.ModelForm):
    class Meta:
        model = Material
        fields = ['codigo_material', 'nombre', 'unidad_medida', 'stock_minimo', 'estado']
        widgets = {
            'codigo_material': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: MAT-001'
            }),
            'nombre': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Ej: Cemento, Arena, Ladrillos...'
            }),
            'unidad_medida': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: kg, unidades, m³...'
            }),
            'stock_minimo': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0'
            }),
            'estado': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }
        labels = {
            'codigo_material': 'Código del Material',
            'nombre': 'Nombre del Material', 
            'unidad_medida': 'Unidad de Medida',
            'stock_minimo': 'Stock Mínimo',
            'estado': 'Activo'
        }

class MovimientoForm(forms.ModelForm):
    class Meta:
        model = Movimiento
        fields = '__all__'
        widgets = {
            'tipo_movimiento': forms.Select(attrs={
                'class': 'form-select',
                'required': True
            }),
            'id_material': forms.Select(attrs={
                'class': 'form-select', 
                'required': True
            }),
            'id_bodega': forms.Select(attrs={
                'class': 'form-select',
                'required': True
            }),
            'cantidad': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1,
                'required': True
            }),
            'id_proyecto': forms.Select(attrs={
                'class': 'form-select'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ordenar las opciones por nombre
        self.fields['id_material'].queryset = Material.objects.all().order_by('nombre')
        self.fields['id_bodega'].queryset = Bodega.objects.all().order_by('nombre_bodega')
        self.fields['id_proyecto'].queryset = Proyecto.objects.all().order_by('nombre_proyecto')

