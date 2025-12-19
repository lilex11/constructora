from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib import messages
from .models import Material, Proyecto, Movimiento, Bodega, Proveedor
from .forms import  MaterialForm

def dashboard(request):
    """Vista principal del dashboard"""
    return render(request, 'gestion/dashboard.html')

def gestionar_materiales(request):
    materiales = Material.objects.all().order_by('nombre')
    
    # Agregar stock actual a cada material
    for material in materiales:
        material.stock_actual_calculado = material.stock_actual
    
    return render(request, 'gestion/gestionar_materiales.html', {
        'materiales': materiales
    })

def bodega(request):
    bodegas = Bodega.objects.all().order_by('nombre_bodega')
    
    # Calcular estadísticas para cada bodega
    for bodega in bodegas:
        bodega.total_materiales = Material.objects.filter(
            movimiento__id_bodega=bodega
        ).distinct().count()
        
        bodega.total_movimientos = Movimiento.objects.filter(
            id_bodega=bodega
        ).count()
    
    return render(request, 'gestion/bodega.html', {
        'bodegas': bodegas
    })


def registrar_movimiento(request):
    if request.method == 'POST':
        try:
            # Obtener datos del formulario
            tipo_movimiento = request.POST.get('tipo_movimiento')
            id_material = request.POST.get('id_material')
            id_bodega = request.POST.get('id_bodega')
            id_proyecto = request.POST.get('id_proyecto')
            cantidad = int(request.POST.get('cantidad', 0))
            observaciones = request.POST.get('observaciones', '')
            
            # Validaciones
            if not tipo_movimiento or not id_material or not id_bodega or cantidad <= 0:
                messages.error(request, "Complete todos los campos obligatorios")
            else:
                # Obtener objetos
                material = Material.objects.get(id_material=id_material)
                bodega = Bodega.objects.get(id_bodega=id_bodega)
                proyecto = None
                if id_proyecto:
                    proyecto = Proyecto.objects.get(id_proyecto=id_proyecto)
                
                # Crear el movimiento
                Movimiento.objects.create(
                    tipo_movimiento=tipo_movimiento,
                    id_material=material,
                    id_bodega=bodega,
                    id_proyecto=proyecto,
                    cantidad=cantidad
                )
                
                messages.success(request, 
                    f"Movimiento de {tipo_movimiento.lower()} registrado correctamente: {cantidad} {material.unidad_medida} de {material.nombre}")
                return redirect('dashboard')
                
        except Material.DoesNotExist:
            messages.error(request, "Material no encontrado")
        except Bodega.DoesNotExist:
            messages.error(request, "Bodega no encontrada")
        except Proyecto.DoesNotExist:
            messages.error(request, "Proyecto no encontrado")
        except Exception as e:
            messages.error(request, f"Error al registrar movimiento: {str(e)}")
    
    # Obtener datos para los selects
    materiales = Material.objects.filter(estado=True)
    bodegas = Bodega.objects.all()
    proyectos_activos = Proyecto.objects.filter(estado='ACTIVO')
    
    return render(request, 'gestion/registrar_movimiento.html', {
        'materiales': materiales,
        'bodegas': bodegas,
        'proyectos_activos': proyectos_activos
    })

def agregar_material(request):
    if request.method == 'POST':
        try:
            # Obtener datos del formulario
            codigo_material = request.POST.get('codigo_material', '').strip().upper()
            nombre = request.POST.get('nombre', '').strip()
            unidad_medida = request.POST.get('unidad_medida', '')
            unidad_personalizada = request.POST.get('unidad_personalizada', '').strip()
            stock_minimo = int(request.POST.get('stock_minimo', 0))
            estado = request.POST.get('estado') == 'on'
            
            # Usar unidad personalizada si se seleccionó
            if not unidad_medida and unidad_personalizada:
                unidad_medida = unidad_personalizada
            
            # Validaciones
            if not codigo_material or not nombre:
                messages.error(request, "Código y nombre son obligatorios")
            elif Material.objects.filter(codigo_material=codigo_material).exists():
                messages.error(request, "Ya existe un material con este código")
            else:
                # Crear el material
                Material.objects.create(
                    codigo_material=codigo_material,
                    nombre=nombre,
                    unidad_medida=unidad_medida,
                    stock_minimo=stock_minimo,
                    estado=estado
                )
                messages.success(request, f"Material '{nombre}' agregado correctamente")
                return redirect('gestion_materiales')
                
        except Exception as e:
            messages.error(request, f"Error al guardar: {str(e)}")
    
    return render(request, 'gestion/agregar_material.html')
# Vistas adicionales para los 11 botones

def reportes(request):
    # Filtros por fecha
    fecha_inicio = request.GET.get('fecha_inicio')
    fecha_fin = request.GET.get('fecha_fin')
    
    # Movimientos con filtros
    movimientos = Movimiento.objects.all().order_by('-fecha_movimiento')
    
    if fecha_inicio:
        movimientos = movimientos.filter(fecha_movimiento__gte=fecha_inicio)
    if fecha_fin:
        movimientos = movimientos.filter(fecha_movimiento__lte=fecha_fin)
    
    # Estadísticas generales
    total_entradas = movimientos.filter(tipo_movimiento='ENTRADA').count()
    total_salidas = movimientos.filter(tipo_movimiento='SALIDA').count()
    total_ajustes = movimientos.filter(tipo_movimiento='AJUSTE').count()
    
    # Materiales con stock bajo
    materiales_stock_bajo = []
    for material in Material.objects.filter(estado=True):
        if material.stock_actual <= material.stock_minimo and material.stock_actual > 0:
            materiales_stock_bajo.append(material)
        elif material.stock_actual <= 0:
            materiales_stock_bajo.append(material)
    
    # Proyectos activos con movimientos
    proyectos_con_movimientos = Proyecto.objects.filter(
        estado='ACTIVO',
        movimiento__isnull=False
    ).distinct()
    
    # Top materiales más movidos
    from django.db.models import Count
    materiales_mas_movidos = Material.objects.annotate(
        total_movimientos=Count('movimiento')
    ).order_by('-total_movimientos')[:10]
    
    return render(request, 'gestion/reportes.html', {
        'movimientos': movimientos[:50],  # Últimos 50 movimientos
        'total_entradas': total_entradas,
        'total_salidas': total_salidas,
        'total_ajustes': total_ajustes,
        'materiales_stock_bajo': materiales_stock_bajo,
        'proyectos_con_movimientos': proyectos_con_movimientos,
        'materiales_mas_movidos': materiales_mas_movidos,
        'fecha_inicio': fecha_inicio,
        'fecha_fin': fecha_fin
    })


def proveedores(request):
    proveedores_list = Proveedor.objects.all().order_by('nombre')
    
    return render(request, 'gestion/proveedores.html', {
        'proveedores': proveedores_list
    })


def configuracion(request):
    # Estadísticas simples del sistema
    total_materiales = Material.objects.count()
    total_bodegas = Bodega.objects.count()
    total_proyectos = Proyecto.objects.count()
    total_movimientos = Movimiento.objects.count()
    
    # Proyectos por estado
    proyectos_activos = Proyecto.objects.filter(estado='ACTIVO').count()
    proyectos_completados = Proyecto.objects.filter(estado='COMPLETADO').count()
    
    return render(request, 'gestion/configuracion.html', {
        'total_materiales': total_materiales,
        'total_bodegas': total_bodegas,
        'total_proyectos': total_proyectos,
        'total_movimientos': total_movimientos,
        'proyectos_activos': proyectos_activos,
        'proyectos_completados': proyectos_completados,
    })

def editar_material(request, pk):
    # Usamos 'pk' en la URL, pero buscamos por el campo id_material
    material = get_object_or_404(Material, id_material=pk)

    if request.method == 'POST':
        form = MaterialForm(request.POST, instance=material)
        if form.is_valid():
            form.save()
            # Opcional: Agregar mensaje de éxito
            return redirect('gestionar_materiales')
    else:
        # Carga el formulario con los datos del material existente
        form = MaterialForm(instance=material)

    context = {
        'form': form,
        'material': material,
        'es_edicion': True # Para modificar el título en la plantilla
    }
    # Reutilizamos el template de agregar_material
    return render(request, 'gestion/agregar_material.html', context)


# --- NUEVA VISTA: Eliminar Material ---
def eliminar_material(request, pk):
    # Usamos 'pk' en la URL, pero buscamos por el campo id_material
    material = get_object_or_404(Material, id_material=pk)

    if request.method == 'POST':
        # La lógica de la vista solo necesita eliminar el objeto
        material.delete()
        # Opcional: Agregar mensaje de éxito
        return redirect('gestionar_materiales')
    
    # Redirige a la gestión de materiales si se intenta acceder por GET (o puedes mostrar una confirmación)
    return redirect('gestionar_materiales')

