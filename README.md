# TorneoHub · CRUD de 6 modelos (APP IV)

Autores: Guillermo Peláez Sánchez y Pedro (completa tu apellido)
Repositorio: `<PEGA AQUÍ EL ENLACE DEL REPOSITORIO>`

## Cómo ejecutar el proyecto

```bash
git clone <ENLACE DEL REPOSITORIO>
cd APP_IV_CRUD_GuillermoYPedro
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py generar_datos      # seeders (usa el comando que tengas)
python manage.py runserver
```

Servidor local: `http://127.0.0.1:8000/`

## Ramas

Hay una rama por cada CRUD y todo está fusionado en `main`.

| CRUD | Rama |
|---|---|
| Deporte | `crud_deporte` |
| Ubicación | `crud_ubicacion` |
| Usuario | `crud_usuario` |
| Equipo | `crud_equipo` |
| Torneo | `crud_torneo` |
| Partido | `crud_partido` |

## Enlaces para comprobar cada CRUD

Para editar y eliminar, pulsa los enlaces "Editar" y "Eliminar" de cada fila del listado.

| Modelo | Listado y búsqueda avanzada | Crear | Editar | Eliminar |
|---|---|---|---|---|
| Deporte | `/deporte/` | `/deporte/crear/` | `/deporte/<id>/editar/` | `/deporte/<id>/eliminar/` |
| Ubicación | `/ubicacion/` | `/ubicacion/crear/` | `/ubicacion/<id>/editar/` | `/ubicacion/<id>/eliminar/` |
| Usuario | `/usuario/` | `/usuario/crear/` | `/usuario/<id>/editar/` | `/usuario/<id>/eliminar/` |
| Equipo | `/equipo/` | `/equipo/crear/` | `/equipo/<id>/editar/` | `/equipo/<id>/eliminar/` |
| Torneo | `/torneo/listado/` | `/torneo/crear/` | `/torneo/<id>/editar/` | `/torneo/<id>/eliminar/` |
| Partido | `/partido/listado/` | `/partido/crear/` | `/partido/<id>/editar/` | `/partido/<id>/eliminar/` |

## Widgets (uno distinto por modelo)

| Modelo | Formulario | Campo | Widget |
|---|---|---|---|
| Deporte | Crear / editar | `descripcion` | `Textarea` |
| Ubicación | Crear / editar | `deportes` | `CheckboxSelectMultiple` |
| Usuario | Crear / editar | `fecha_nacimiento` | `DateInput` (`type="date"`) |
| Equipo | Crear / editar | `miembros` | `SelectMultiple` |
| Torneo | Crear / editar | `formato` | `RadioSelect` |
| Partido | Crear / editar | `fecha_hora` | `DateTimeInput` (`type="datetime-local"`) |

Otros widgets usados en los formularios: `TextInput`, `NumberInput`, `EmailInput`, `TimeInput`, `Select`, `ClearableFileInput`.

## Validaciones

Los errores se muestran junto a cada campo (y los de varios campos, encima del formulario). Todas están en `torneos/forms.py`. El formulario de eliminar no lleva validaciones.

### Deporte
Crear / editar (`DeporteForm`):
- `nombre`: mínimo 3 caracteres y único.
- `jugadores_por_equipo`: mínimo 1.
- Si el deporte es por equipos, mínimo 2 jugadores por equipo.

Búsqueda (`DeporteBuscarForm`) por **nombre, por equipos y jugadores mínimos**:
- Nombre: mínimo 2 letras si se rellena.
- Jugadores mínimos: 1 o más.
- Hay que rellenar al menos un campo.

### Ubicación
Crear / editar (`UbicacionForm`):
- `nombre`: mínimo 3 caracteres.
- `capacidad`: mayor que 0.
- `latitud`: entre -90 y 90.
- `deportes`: al menos uno seleccionado.

Búsqueda (`UbicacionBuscarForm`) por **nombre, capacidad mínima y deporte**:
- Capacidad mínima: 1 o más.
- Hay que rellenar al menos un campo.

### Usuario
Crear / editar (`UsuarioForm`):
- `nombre`: mínimo 3 caracteres.
- `email`: único y sin dominios de correo desechable.
- `fecha_nacimiento`: no futura y edad mínima de 14 años.

Búsqueda (`UsuarioBuscarForm`) por **nombre, correo y estado**:
- Nombre: mínimo 2 caracteres. Correo: mínimo 3 caracteres.
- Hay que rellenar al menos un campo.

### Equipo
Crear / editar (`EquipoForm`):
- `nombre`: mínimo 3 caracteres.
- `fecha_creacion`: no puede ser futura.
- `capitan`: tiene que estar entre los `miembros`.
- `escudo`: solo imágenes (lo comprueba Pillow) y máximo 2 MB.

Búsqueda (`EquipoBuscarForm`) por **nombre, color y estado**:
- Nombre: mínimo 2 caracteres. Color: mínimo 3 caracteres.
- Hay que rellenar al menos un campo.

### Torneo
Crear / editar (`TorneoForm`):
- `nombre`: mínimo 3 caracteres.
- `max_participantes`: entre 2 y 64.
- `fecha_inicio`: no puede ser pasada (al editar solo se exige si se cambia la fecha).
- `cuota_inscripcion`: no negativa.
- `codigo_invitacion`: mínimo 4 caracteres y único; obligatorio si el torneo no es público.
- `reglamento`: solo PDF y máximo 5 MB.

Búsqueda (`TorneoBuscarForm`) por **nombre, deporte y formato**:
- Nombre: mínimo 2 caracteres.
- Hay que rellenar al menos un campo.

### Partido
Crear / editar (`PartidoForm`):
- `jornada`: 1 o más.
- `equipo_local` y `equipo_visitante`: no pueden ser el mismo equipo.
- `fecha_hora`: no puede ser anterior a la fecha de inicio del torneo.

Búsqueda (`PartidoBuscarForm`) por **torneo, estado y jornada**:
- Jornada: 1 o más.
- Hay que rellenar al menos un campo.

## Imágenes y archivos (punto extra)

- **Escudo del equipo** (`Equipo.escudo`, `ImageField`): se sube en el formulario de crear/editar equipo y se ve en la columna "Escudo" del listado (`/equipo/`).
- **Reglamento del torneo** (`Torneo.reglamento`, `FileField`, solo PDF): se sube en el formulario de crear/editar torneo y se abre con el enlace "Ver PDF" del listado (`/torneo/listado/`).

Configuración: `MEDIA_URL = '/media/'` y `MEDIA_ROOT = BASE_DIR / 'media'` en `settings.py`, y `static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)` en `torneohub/urls.py`. Los formularios con archivos usan `enctype="multipart/form-data"` y la vista recibe `request.FILES`. Los archivos subidos se guardan en `media/` (carpeta ignorada por git).

Para probarlo: entra en `/equipo/crear/` y sube una imagen de escudo; entra en `/torneo/crear/` y sube un PDF como reglamento.