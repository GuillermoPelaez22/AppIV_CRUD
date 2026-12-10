from django.urls import path, re_path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('torneos/', views.lista_torneos, name='lista_torneos'),
    path('torneo/<int:id_torneo>/', views.dame_torneo, name='dame_torneo'),
    path('partidos/jugados/<int:anyo_inicio>/<int:anyo_fin>/', views.partidos_jugados, name='partidos_jugados'),
    path('torneos/buscar/<str:texto>/', views.buscar_torneos, name='buscar_torneos'),
    path('torneo/<int:id_torneo>/ultimo-resultado/', views.ultimo_resultado, name='ultimo_resultado'),
    re_path(r'^usuarios/sin-equipo/$', views.usuarios_sin_equipo, name='usuarios_sin_equipo'),
    path('usuario/<int:id_usuario>/', views.ficha_usuario, name='ficha_usuario'),
    path('torneo/<int:id_torneo>/estadisticas/', views.estadisticas_torneo, name='estadisticas_torneo'),
    path('inscripciones/observaciones/<str:texto>/', views.inscripciones_observaciones, name='inscripciones_observaciones'),
    path('equipo/<int:id_equipo>/partidos/', views.ultimos_partidos_equipo, name='ultimos_partidos_equipo'),
    path('error/400/', views.mi_error_400, name='error_400'),
    path('error/403/', views.mi_error_403, name='error_403'),
    path('error/500/', views.mi_error_500, name='error_500'),
    
    path('deporte/crear/', views.deporte_crear, name='deporte_crear'),
    path('deporte/', views.deporte_lista, name='deporte_lista'),
    path('deporte/<int:id_deporte>/editar/', views.deporte_editar, name='deporte_editar'),
    path('deporte/<int:id_deporte>/eliminar/', views.deporte_eliminar, name='deporte_eliminar'),
    
    path('ubicacion/', views.ubicacion_lista, name='ubicacion_lista'),
    path('ubicacion/crear/', views.ubicacion_crear, name='ubicacion_crear'),
    path('ubicacion/<int:id_ubicacion>/editar/', views.ubicacion_editar, name='ubicacion_editar'),
    path('ubicacion/<int:id_ubicacion>/eliminar/', views.ubicacion_eliminar, name='ubicacion_eliminar'),
    
    path('usuario/', views.usuario_lista, name='usuario_lista'),
    path('usuario/crear/', views.usuario_crear, name='usuario_crear'),
    path('usuario/<int:id_usuario>/editar/', views.usuario_editar, name='usuario_editar'),
    path('usuario/<int:id_usuario>/eliminar/', views.usuario_eliminar, name='usuario_eliminar'),
    
    path('equipo/', views.equipo_lista, name='equipo_lista'),
    path('equipo/crear/', views.equipo_crear, name='equipo_crear'),
    path('equipo/<int:id_equipo>/editar/', views.equipo_editar, name='equipo_editar'),
    path('equipo/<int:id_equipo>/eliminar/', views.equipo_eliminar, name='equipo_eliminar'),
    
    path('torneo/listado/', views.torneo_listado, name='torneo_listado'),
    path('torneo/crear/', views.torneo_crear, name='torneo_crear'),
    path('torneo/<int:id_torneo>/editar/', views.torneo_editar, name='torneo_editar'),
    path('torneo/<int:id_torneo>/eliminar/', views.torneo_eliminar, name='torneo_eliminar'),

    path('partido/listado/', views.partido_listado, name='partido_listado'),
    path('partido/crear/', views.partido_crear, name='partido_crear'),
    path('partido/<int:id_partido>/editar/', views.partido_editar, name='partido_editar'),
    path('partido/<int:id_partido>/eliminar/', views.partido_eliminar, name='partido_eliminar'),
]