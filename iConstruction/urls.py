from django.contrib import admin
from django.urls import path
from gestion import views  # ← Importa las vistas desde tu app

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.dashboard, name='dashboard'),
    path('gestionar-materiales/', views.gestionar_materiales, name='gestionar_materiales'),
    path('bodega/', views.bodega, name='bodega'),
    path('registrar-movimiento/', views.registrar_movimiento, name='registrar_movimiento'),
    path('agregar-material/', views.agregar_material, name='agregar_material'),
    path('reportes/', views.reportes, name='reportes'),
    path('proveedores/', views.proveedores, name='proveedores'),
    path('configuracion/', views.configuracion, name='configuracion'),
    path('materiales/', views.agregar_material, name='gestion_materiales'),  # ← Asegúrate que coincida con tu redirect
    path('gestionar-materiales/editar/<int:pk>/', views.editar_material, name='editar_material'),
    path('gestionar-materiales/eliminar/<int:pk>/', views.eliminar_material, name='eliminar_material'),
]