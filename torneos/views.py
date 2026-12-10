from django.shortcuts import render, redirect, get_object_or_404
from .models import Deporte, Ubicacion, Usuario, Equipo, Torneo, Partido
from .forms import (DeporteForm, DeporteBuscarForm,
                    UbicacionForm, UbicacionBuscarForm,
                    UsuarioForm, UsuarioBuscarForm,
                    EquipoForm, EquipoBuscarForm,
                    TorneoForm, TorneoBuscarForm,
                    PartidoForm, PartidoBuscarForm)


def index(request):
    return render(request, 'index.html')


# Vista: muestra todos los torneos con su deporte, su organizador y su sede (ManyToOne),
# los equipos inscritos con su capitán (ManyToMany) y los partidos del torneo
# (relación reversa) con sus equipos local y visitante (ManyToOne)
def lista_torneos(request):
    torneos = (Torneo.objects
               .select_related('deporte', 'organizador', 'sede')
               .prefetch_related('equipos__capitan',
                                 'partido_set__equipo_local',
                                 'partido_set__equipo_visitante')
               .all())
    """
    SELECT *
    FROM torneos_torneo t
    INNER JOIN torneos_deporte d ON t.deporte_id = d.id
    INNER JOIN torneos_usuario u ON t.organizador_id = u.id
    INNER JOIN torneos_ubicacion s ON t.sede_id = s.id;

    -- prefetch_related lanza una consulta extra por cada relación:
    -- 1) equipos de los torneos (tabla intermedia torneos_inscripcion) y su capitán
    -- 2) partidos de los torneos
    -- 3) equipo local y equipo visitante de cada partido
    """
    return render(request, 'torneo/lista.html', {'torneos': torneos})


# Vista: muestra un torneo concreto con su deporte, su organizador y su sede (ManyToOne),
# sus reglas (OneToOne), los equipos inscritos con sus miembros (ManyToMany), las
# inscripciones con sus datos (tabla intermedia) y sus partidos (relación reversa)
def dame_torneo(request, id_torneo):
    torneo = (Torneo.objects
              .select_related('deporte', 'organizador', 'sede', 'reglastorneo')
              .prefetch_related('equipos__miembros',
                                'inscripcion_set__equipo',
                                'partido_set__equipo_local',
                                'partido_set__equipo_visitante')
              .get(id=id_torneo))
    """
    SELECT *
    FROM torneos_torneo t
    INNER JOIN torneos_deporte d ON t.deporte_id = d.id
    INNER JOIN torneos_usuario u ON t.organizador_id = u.id
    INNER JOIN torneos_ubicacion s ON t.sede_id = s.id
    LEFT JOIN torneos_reglastorneo r ON r.torneo_id = t.id
    WHERE t.id = id_torneo;

    -- prefetch_related lanza una consulta extra por cada relación:
    -- 1) equipos del torneo (tabla intermedia torneos_inscripcion)
    -- 2) miembros de cada equipo (tabla intermedia torneos_equipo_miembros)
    -- 3) inscripciones del torneo (tabla intermedia) y su equipo
    -- 4) partidos del torneo
    -- 5) equipo local y equipo visitante de cada partido
    """
    return render(request, 'torneo/detalle.html', {'torneo': torneo})


# Vista: muestra los partidos jugados entre dos años, ordenados por fecha, con su torneo
# y su deporte, sus equipos local y visitante y su resultado (ManyToOne y OneToOne),
# y los miembros de cada equipo (ManyToMany)
def partidos_jugados(request, anyo_inicio, anyo_fin):
    partidos = (Partido.objects
                .select_related('torneo__deporte', 'equipo_local', 'equipo_visitante',
                                'resultado')
                .prefetch_related('equipo_local__miembros', 'equipo_visitante__miembros')
                .filter(estado='jugado',
                        fecha_hora__year__gte=anyo_inicio,
                        fecha_hora__year__lte=anyo_fin)
                .order_by('fecha_hora'))
    """
    SELECT *
    FROM torneos_partido p
    INNER JOIN torneos_torneo t ON p.torneo_id = t.id
    INNER JOIN torneos_deporte d ON t.deporte_id = d.id
    INNER JOIN torneos_equipo el ON p.equipo_local_id = el.id
    INNER JOIN torneos_equipo ev ON p.equipo_visitante_id = ev.id
    LEFT JOIN torneos_resultado r ON r.partido_id = p.id
    WHERE p.estado = 'jugado'
      AND YEAR(p.fecha_hora) >= anyo_inicio
      AND YEAR(p.fecha_hora) <= anyo_fin
    ORDER BY p.fecha_hora ASC;

    -- prefetch_related lanza una consulta extra por cada relación:
    -- 1) miembros del equipo local (tabla intermedia torneos_equipo_miembros)
    -- 2) miembros del equipo visitante (tabla intermedia torneos_equipo_miembros)
    """
    return render(request, 'partido/jugados.html',
                  {'partidos': partidos, 'anyo_inicio': anyo_inicio,
                   'anyo_fin': anyo_fin})


# Vista: muestra los torneos cuyo nombre o descripción contienen un texto, ordenados
# del más nuevo al más antiguo, con su deporte y su organizador (ManyToOne), los equipos
# inscritos con su capitán (ManyToMany) y las inscripciones (tabla intermedia)
def buscar_torneos(request, texto):
    torneos = (Torneo.objects
               .select_related('deporte', 'organizador')
               .prefetch_related('equipos__capitan', 'inscripcion_set__equipo')
               .filter(Q(nombre__contains=texto) | Q(descripcion__contains=texto))
               .order_by('-fecha_inicio'))
    """
    SELECT *
    FROM torneos_torneo t
    INNER JOIN torneos_deporte d ON t.deporte_id = d.id
    INNER JOIN torneos_usuario u ON t.organizador_id = u.id
    WHERE t.nombre LIKE '%texto%'
       OR t.descripcion LIKE '%texto%'
    ORDER BY t.fecha_inicio DESC;

    -- prefetch_related lanza una consulta extra por cada relación:
    -- 1) equipos del torneo (tabla intermedia torneos_inscripcion) y su capitán
    -- 2) inscripciones del torneo (tabla intermedia) y su equipo
    """
    return render(request, 'torneo/buscar.html', {'torneos': torneos, 'texto': texto})


# Vista: muestra el último resultado registrado en cualquier partido de un torneo,
# con el partido, el torneo y su deporte (ManyToOne), los equipos local y visitante
# y el perfil del capitán de cada uno (OneToOne)
def ultimo_resultado(request, id_torneo):
    resultados = (Resultado.objects
                  .select_related('partido__torneo__deporte',
                                  'partido__equipo_local__capitan__perfilusuario',
                                  'partido__equipo_visitante__capitan__perfilusuario')
                  .filter(partido__torneo=id_torneo)
                  .order_by('-partido__fecha_hora')[:1])
    """
    SELECT *
    FROM torneos_resultado r
    INNER JOIN torneos_partido p ON r.partido_id = p.id
    INNER JOIN torneos_torneo t ON p.torneo_id = t.id
    INNER JOIN torneos_deporte d ON t.deporte_id = d.id
    INNER JOIN torneos_equipo el ON p.equipo_local_id = el.id
    INNER JOIN torneos_usuario cl ON el.capitan_id = cl.id
    LEFT JOIN torneos_perfilusuario pl ON pl.usuario_id = cl.id
    INNER JOIN torneos_equipo ev ON p.equipo_visitante_id = ev.id
    INNER JOIN torneos_usuario cv ON ev.capitan_id = cv.id
    LEFT JOIN torneos_perfilusuario pv ON pv.usuario_id = cv.id
    WHERE p.torneo_id = id_torneo
    ORDER BY p.fecha_hora DESC
    LIMIT 1;
    """
    return render(request, 'resultado/ultimo.html',
                  {'resultados': resultados, 'id_torneo': id_torneo})


# Vista: muestra los usuarios que no pertenecen a ningún equipo (tabla intermedia
# automática vacía), con su perfil (OneToOne) y los equipos que capitanean y los
# torneos que organizan (relación reversa)
def usuarios_sin_equipo(request):
    usuarios = (Usuario.objects
                .select_related('perfilusuario')
                .prefetch_related('equipos_capitaneados', 'torneos_organizados')
                .filter(equipos=None))
    """
    SELECT *
    FROM torneos_usuario u
    LEFT JOIN torneos_perfilusuario pu ON pu.usuario_id = u.id
    LEFT JOIN torneos_equipo_miembros em ON em.usuario_id = u.id
    WHERE em.id IS NULL;

    -- prefetch_related lanza una consulta extra por cada relación reversa:
    -- 1) equipos capitaneados por el usuario
    -- 2) torneos organizados por el usuario
    """
    return render(request, 'usuario/sin_equipo.html', {'usuarios': usuarios})


# Vista: muestra la ficha de un usuario con su perfil (OneToOne), los torneos que
# organiza (relación reversa), los equipos que capitanea (relación reversa) y los
# equipos de los que es miembro (ManyToMany)
def ficha_usuario(request, id_usuario):
    usuario = (Usuario.objects
               .select_related('perfilusuario')
               .prefetch_related('equipos_capitaneados',
                                 Prefetch('torneos_organizados',
                                          queryset=Torneo.objects
                                          .select_related('deporte', 'sede')
                                          .order_by('-fecha_inicio')),
                                 Prefetch('equipos',
                                          queryset=Equipo.objects
                                          .select_related('capitan')
                                          .order_by('-fecha_creacion')))
               .get(id=id_usuario))
    """
    SELECT *
    FROM torneos_usuario u
    LEFT JOIN torneos_perfilusuario pu ON pu.usuario_id = u.id
    WHERE u.id = id_usuario;

    -- prefetch_related lanza una consulta extra por cada relación:
    -- 1) equipos capitaneados por el usuario
    -- 2) torneos organizados por el usuario con su deporte y su sede,
    --    ordenados por fecha de inicio descendente:
    SELECT *
    FROM torneos_torneo t
    INNER JOIN torneos_deporte d ON t.deporte_id = d.id
    INNER JOIN torneos_ubicacion s ON t.sede_id = s.id
    WHERE t.organizador_id = id_usuario
    ORDER BY t.fecha_inicio DESC;
    -- 3) equipos de los que es miembro (tabla intermedia torneos_equipo_miembros)
    --    con su capitán, ordenados por fecha de creación descendente:
    SELECT *
    FROM torneos_equipo e
    INNER JOIN torneos_equipo_miembros em ON em.equipo_id = e.id
    INNER JOIN torneos_usuario c ON e.capitan_id = c.id
    WHERE em.usuario_id = id_usuario
    ORDER BY e.fecha_creacion DESC;
    """
    return render(request, 'usuario/ficha.html', {'usuario': usuario})


# Vista: muestra las estadísticas de un torneo usando aggregate (número de partidos,
# fecha del primero y del último, número de resultados y número de inscripciones con
# la fecha de la primera y la última), junto con los datos del torneo, su deporte,
# su organizador y su sede (ManyToOne) y sus inscripciones con su equipo (tabla intermedia)
def estadisticas_torneo(request, id_torneo):
    torneo = (Torneo.objects
              .select_related('deporte', 'organizador', 'sede')
              .prefetch_related('inscripcion_set__equipo')
              .get(id=id_torneo))
    """
    SELECT *
    FROM torneos_torneo t
    INNER JOIN torneos_deporte d ON t.deporte_id = d.id
    INNER JOIN torneos_usuario u ON t.organizador_id = u.id
    INNER JOIN torneos_ubicacion s ON t.sede_id = s.id
    WHERE t.id = id_torneo;
    -- más una consulta extra por la relación del prefetch_related
    -- (inscripciones de la tabla intermedia y su equipo)
    """

    estadisticas_partidos = (Partido.objects
                             .filter(torneo=id_torneo)
                             .aggregate(total=Count('id'),
                                        primero=Min('fecha_hora'),
                                        ultimo=Max('fecha_hora')))
    """
    SELECT COUNT(id), MIN(fecha_hora), MAX(fecha_hora)
    FROM torneos_partido
    WHERE torneo_id = id_torneo;
    """

    estadisticas_resultados = (Resultado.objects
                               .filter(partido__torneo=id_torneo)
                               .aggregate(total=Count('id')))
    """
    SELECT COUNT(r.id)
    FROM torneos_resultado r
    INNER JOIN torneos_partido p ON r.partido_id = p.id
    WHERE p.torneo_id = id_torneo;
    """

    estadisticas_inscripciones = (Inscripcion.objects
                                  .filter(torneo=id_torneo)
                                  .aggregate(total=Count('id'),
                                             primera=Min('fecha_inscripcion'),
                                             ultima=Max('fecha_inscripcion')))
    """
    SELECT COUNT(id), MIN(fecha_inscripcion), MAX(fecha_inscripcion)
    FROM torneos_inscripcion
    WHERE torneo_id = id_torneo;
    """

    return render(request, 'torneo/estadisticas.html',
                  {'torneo': torneo,
                   'estadisticas_partidos': estadisticas_partidos,
                   'estadisticas_resultados': estadisticas_resultados,
                   'estadisticas_inscripciones': estadisticas_inscripciones})


# Vista: muestra las inscripciones (tabla intermedia) cuyas observaciones contienen un
# texto, de la más reciente a la más antigua, con el equipo y el perfil de su capitán
# (OneToOne), el torneo con su deporte y su organizador (ManyToOne) y los miembros
# del equipo (ManyToMany)
def inscripciones_observaciones(request, texto):
    inscripciones = (Inscripcion.objects
                     .select_related('equipo__capitan__perfilusuario',
                                     'torneo__deporte', 'torneo__organizador')
                     .prefetch_related('equipo__miembros')
                     .filter(observaciones__contains=texto)
                     .order_by('-fecha_inscripcion'))
    """
    SELECT *
    FROM torneos_inscripcion i
    INNER JOIN torneos_equipo e ON i.equipo_id = e.id
    INNER JOIN torneos_usuario c ON e.capitan_id = c.id
    LEFT JOIN torneos_perfilusuario pc ON pc.usuario_id = c.id
    INNER JOIN torneos_torneo t ON i.torneo_id = t.id
    INNER JOIN torneos_deporte d ON t.deporte_id = d.id
    INNER JOIN torneos_usuario o ON t.organizador_id = o.id
    WHERE i.observaciones LIKE '%texto%'
    ORDER BY i.fecha_inscripcion DESC;

    -- prefetch_related lanza una consulta extra para los miembros de los equipos
    -- (tabla intermedia torneos_equipo_miembros)
    """
    return render(request, 'inscripcion/observaciones.html',
                  {'inscripciones': inscripciones, 'texto': texto})


# Vista: muestra los 5 últimos partidos de un equipo (como local o como visitante),
# ordenados del más reciente al más antiguo, con el capitán del equipo y su perfil
# (OneToOne), el torneo con su deporte y su organizador, los dos equipos y el resultado
# (ManyToOne y OneToOne) y los equipos inscritos en el torneo (ManyToMany)
def ultimos_partidos_equipo(request, id_equipo):
    equipo = (Equipo.objects
              .select_related('capitan__perfilusuario')
              .get(id=id_equipo))
    """
    SELECT *
    FROM torneos_equipo e
    INNER JOIN torneos_usuario c ON e.capitan_id = c.id
    LEFT JOIN torneos_perfilusuario pc ON pc.usuario_id = c.id
    WHERE e.id = id_equipo;
    """

    partidos = (Partido.objects
                .select_related('torneo__deporte', 'torneo__organizador',
                                'equipo_local', 'equipo_visitante', 'resultado')
                .prefetch_related('torneo__equipos')
                .filter(Q(equipo_local=id_equipo) | Q(equipo_visitante=id_equipo))
                .order_by('-fecha_hora')[:5])
    """
    SELECT *
    FROM torneos_partido p
    INNER JOIN torneos_torneo t ON p.torneo_id = t.id
    INNER JOIN torneos_deporte d ON t.deporte_id = d.id
    INNER JOIN torneos_usuario o ON t.organizador_id = o.id
    INNER JOIN torneos_equipo el ON p.equipo_local_id = el.id
    INNER JOIN torneos_equipo ev ON p.equipo_visitante_id = ev.id
    LEFT JOIN torneos_resultado r ON r.partido_id = p.id
    WHERE p.equipo_local_id = id_equipo
       OR p.equipo_visitante_id = id_equipo
    ORDER BY p.fecha_hora DESC
    LIMIT 5;

    -- prefetch_related lanza una consulta extra para los equipos inscritos en los
    -- torneos (tabla intermedia torneos_inscripcion)
    """
    return render(request, 'partido/ultimos_equipo.html',
                  {'equipo': equipo, 'partidos': partidos})


# Vista: página personalizada para el error 400 (petición incorrecta)
def mi_error_400(request, exception=None):
    return render(request, 'errores/400.html', status=400)


# Vista: página personalizada para el error 403 (acceso prohibido)
def mi_error_403(request, exception=None):
    return render(request, 'errores/403.html', status=403)


# Vista: página personalizada para el error 404 (página no encontrada)
def mi_error_404(request, exception=None):
    return render(request, 'errores/404.html', status=404)


# Vista: página personalizada para el error 500 (error interno del servidor)
def mi_error_500(request):
    return render(request, 'errores/500.html', status=500)

def deporte_crear(request):
    if request.method == 'POST':
        form = DeporteForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('deporte_crear')
    else:
        form = DeporteForm()
    return render(request, 'deporte/crear.html',
              {'form': form, 'titulo': 'Crear deporte'})

def deporte_lista(request):
    deportes = Deporte.objects.all().order_by('nombre')
    form = DeporteBuscarForm(request.GET or None)

    if form.is_bound and form.is_valid():
        datos = form.cleaned_data
        if datos['nombre']:
            deportes = deportes.filter(nombre__icontains=datos['nombre'])
        if datos['por_equipos']:
            deportes = deportes.filter(por_equipos=(datos['por_equipos'] == 'si'))
        if datos['jugadores_min'] is not None:
            deportes = deportes.filter(
                jugadores_por_equipo__gte=datos['jugadores_min'])
    elif form.is_bound:
        deportes = Deporte.objects.none()

    return render(request, 'deporte/lista.html',
                  {'form': form, 'deportes': deportes})
    
def deporte_editar(request, id_deporte):
    deporte = get_object_or_404(Deporte, id=id_deporte)
    if request.method == 'POST':
        form = DeporteForm(request.POST, instance=deporte)
        if form.is_valid():
            form.save()
            return redirect('deporte_lista')
    else:
        form = DeporteForm(instance=deporte)
    return render(request, 'deporte/crear.html',
                  {'form': form, 'titulo': f'Editar deporte: {deporte.nombre}'})
        
def deporte_eliminar(request, id_deporte):
    deporte = get_object_or_404(Deporte, id=id_deporte)
    if request.method == 'POST':
        deporte.delete()
        return redirect('deporte_lista')
    return render(request, 'deporte/eliminar.html', {'deporte': deporte})

def ubicacion_lista(request):
    ubicaciones = Ubicacion.objects.prefetch_related('deportes').order_by('nombre')
    form = UbicacionBuscarForm(request.GET or None)

    if form.is_bound and form.is_valid():
        datos = form.cleaned_data
        if datos['nombre']:
            ubicaciones = ubicaciones.filter(nombre__icontains=datos['nombre'])
        if datos['capacidad_min'] is not None:
            ubicaciones = ubicaciones.filter(capacidad__gte=datos['capacidad_min'])
        if datos['deporte']:
            ubicaciones = ubicaciones.filter(deportes=datos['deporte'])
    elif form.is_bound:
        ubicaciones = Ubicacion.objects.none()

    return render(request, 'ubicacion/lista.html',
                  {'form': form, 'ubicaciones': ubicaciones})


def ubicacion_crear(request):
    if request.method == 'POST':
        form = UbicacionForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('ubicacion_lista')
    else:
        form = UbicacionForm()
    return render(request, 'ubicacion/crear.html',
                  {'form': form, 'titulo': 'Crear ubicación'})


def ubicacion_editar(request, id_ubicacion):
    ubicacion = get_object_or_404(Ubicacion, id=id_ubicacion)
    if request.method == 'POST':
        form = UbicacionForm(request.POST, instance=ubicacion)
        if form.is_valid():
            form.save()
            return redirect('ubicacion_lista')
    else:
        form = UbicacionForm(instance=ubicacion)
    return render(request, 'ubicacion/crear.html',
                  {'form': form, 'titulo': f'Editar ubicación: {ubicacion.nombre}'})


def ubicacion_eliminar(request, id_ubicacion):
    ubicacion = get_object_or_404(Ubicacion, id=id_ubicacion)
    if request.method == 'POST':
        ubicacion.delete()
        return redirect('ubicacion_lista')
    return render(request, 'ubicacion/eliminar.html', {'ubicacion': ubicacion})

def usuario_lista(request):
    usuarios = Usuario.objects.all().order_by('nombre')
    form = UsuarioBuscarForm(request.GET or None)

    if form.is_bound and form.is_valid():
        datos = form.cleaned_data
        if datos['nombre']:
            usuarios = usuarios.filter(nombre__icontains=datos['nombre'])
        if datos['email']:
            usuarios = usuarios.filter(email__icontains=datos['email'])
        if datos['activo']:
            usuarios = usuarios.filter(activo=(datos['activo'] == 'si'))
    elif form.is_bound:
        usuarios = Usuario.objects.none()

    return render(request, 'usuario/lista.html',
                  {'form': form, 'usuarios': usuarios})


def usuario_crear(request):
    if request.method == 'POST':
        form = UsuarioForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('usuario_lista')
    else:
        form = UsuarioForm()
    return render(request, 'usuario/crear.html',
                  {'form': form, 'titulo': 'Crear usuario'})


def usuario_editar(request, id_usuario):
    usuario = get_object_or_404(Usuario, id=id_usuario)
    if request.method == 'POST':
        form = UsuarioForm(request.POST, instance=usuario)
        if form.is_valid():
            form.save()
            return redirect('usuario_lista')
    else:
        form = UsuarioForm(instance=usuario)
    return render(request, 'usuario/crear.html',
                  {'form': form, 'titulo': f'Editar usuario: {usuario.nombre}'})


def usuario_eliminar(request, id_usuario):
    usuario = get_object_or_404(Usuario, id=id_usuario)
    if request.method == 'POST':
        usuario.delete()
        return redirect('usuario_lista')
    return render(request, 'usuario/eliminar.html', {'usuario': usuario})

def equipo_lista(request):
    equipos = Equipo.objects.select_related('capitan').order_by('nombre')
    form = EquipoBuscarForm(request.GET or None)

    if form.is_bound and form.is_valid():
        datos = form.cleaned_data
        if datos['nombre']:
            equipos = equipos.filter(nombre__icontains=datos['nombre'])
        if datos['color']:
            equipos = equipos.filter(color__icontains=datos['color'])
        if datos['activo']:
            equipos = equipos.filter(activo=(datos['activo'] == 'si'))
    elif form.is_bound:
        equipos = Equipo.objects.none()

    return render(request, 'equipo/lista.html',
                  {'form': form, 'equipos': equipos})


def equipo_crear(request):
    if request.method == 'POST':
        form = EquipoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('equipo_lista')
    else:
        form = EquipoForm()
    return render(request, 'equipo/crear.html',
                  {'form': form, 'titulo': 'Crear equipo'})


def equipo_editar(request, id_equipo):
    equipo = get_object_or_404(Equipo, id=id_equipo)
    if request.method == 'POST':
        form = EquipoForm(request.POST, request.FILES, instance=equipo)
        if form.is_valid():
            form.save()
            return redirect('equipo_lista')
    else:
        form = EquipoForm(instance=equipo)
    return render(request, 'equipo/crear.html',
                  {'form': form, 'titulo': f'Editar equipo: {equipo.nombre}'})


def equipo_eliminar(request, id_equipo):
    equipo = get_object_or_404(Equipo, id=id_equipo)
    if request.method == 'POST':
        equipo.delete()
        return redirect('equipo_lista')
    return render(request, 'equipo/eliminar.html', {'equipo': equipo})

def torneo_listado(request):
    torneos = Torneo.objects.select_related('deporte', 'sede').order_by('nombre')
    form = TorneoBuscarForm(request.GET or None)

    if form.is_bound and form.is_valid():
        datos = form.cleaned_data
        if datos['nombre']:
            torneos = torneos.filter(nombre__icontains=datos['nombre'])
        if datos['deporte']:
            torneos = torneos.filter(deporte=datos['deporte'])
        if datos['formato']:
            torneos = torneos.filter(formato=datos['formato'])
    elif form.is_bound:
        torneos = Torneo.objects.none()

    return render(request, 'torneo/crud_lista.html',
                  {'form': form, 'torneos': torneos})


def torneo_crear(request):
    if request.method == 'POST':
        form = TorneoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('torneo_listado')
    else:
        form = TorneoForm()
    return render(request, 'torneo/crear.html',
                  {'form': form, 'titulo': 'Crear torneo'})


def torneo_editar(request, id_torneo):
    torneo = get_object_or_404(Torneo, id=id_torneo)
    if request.method == 'POST':
        form = TorneoForm(request.POST, request.FILES, instance=torneo)
        if form.is_valid():
            form.save()
            return redirect('torneo_listado')
    else:
        form = TorneoForm(instance=torneo)
    return render(request, 'torneo/crear.html',
                  {'form': form, 'titulo': f'Editar torneo: {torneo.nombre}'})


def torneo_eliminar(request, id_torneo):
    torneo = get_object_or_404(Torneo, id=id_torneo)
    if request.method == 'POST':
        torneo.delete()
        return redirect('torneo_listado')
    return render(request, 'torneo/eliminar.html', {'torneo': torneo})

def partido_listado(request):
    partidos = (Partido.objects
                .select_related('torneo', 'equipo_local', 'equipo_visitante')
                .order_by('-fecha_hora'))
    form = PartidoBuscarForm(request.GET or None)

    if form.is_bound and form.is_valid():
        datos = form.cleaned_data
        if datos['torneo']:
            partidos = partidos.filter(torneo=datos['torneo'])
        if datos['estado']:
            partidos = partidos.filter(estado=datos['estado'])
        if datos['jornada'] is not None:
            partidos = partidos.filter(jornada=datos['jornada'])
    elif form.is_bound:
        partidos = Partido.objects.none()

    return render(request, 'partido/crud_lista.html',
                  {'form': form, 'partidos': partidos})


def partido_crear(request):
    if request.method == 'POST':
        form = PartidoForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('partido_listado')
    else:
        form = PartidoForm()
    return render(request, 'partido/crear.html',
                  {'form': form, 'titulo': 'Crear partido'})


def partido_editar(request, id_partido):
    partido = get_object_or_404(Partido, id=id_partido)
    if request.method == 'POST':
        form = PartidoForm(request.POST, instance=partido)
        if form.is_valid():
            form.save()
            return redirect('partido_listado')
    else:
        form = PartidoForm(instance=partido)
    return render(request, 'partido/crear.html',
                  {'form': form, 'titulo': f'Editar partido: {partido}'})


def partido_eliminar(request, id_partido):
    partido = get_object_or_404(Partido, id=id_partido)
    if request.method == 'POST':
        partido.delete()
        return redirect('partido_listado')
    return render(request, 'partido/eliminar.html', {'partido': partido})