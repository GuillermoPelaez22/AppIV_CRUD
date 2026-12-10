from django import forms
from .models import Deporte, Ubicacion, Usuario, Equipo, Torneo, Partido


class DeporteForm(forms.ModelForm):
    class Meta:
        model = Deporte
        fields = ['nombre', 'descripcion', 'por_equipos', 'jugadores_por_equipo']
        widgets = {
            'nombre': forms.TextInput(attrs={'placeholder': 'Ej: Baloncesto'}),
            'descripcion': forms.Textarea(attrs={'rows': 4}),   # widget distinto de Deporte
            'jugadores_por_equipo': forms.NumberInput(attrs={'min': 1}),
        }

    def clean_nombre(self):
        nombre = self.cleaned_data['nombre'].strip()
        if len(nombre) < 3:
            raise forms.ValidationError('El nombre debe tener al menos 3 letras.')
        return nombre

    def clean_jugadores_por_equipo(self):
        jugadores = self.cleaned_data['jugadores_por_equipo']
        if jugadores < 1:
            raise forms.ValidationError('Debe haber al menos 1 jugador.')
        return jugadores

    def clean(self):
        cleaned = super().clean()
        por_equipos = cleaned.get('por_equipos')
        jugadores = cleaned.get('jugadores_por_equipo')
        if por_equipos and jugadores is not None and jugadores < 2:
            self.add_error('jugadores_por_equipo',
                           'Un deporte por equipos necesita al menos 2 jugadores.')
        return cleaned
    
class DeporteBuscarForm(forms.Form):
    OPCIONES = [('', 'Todos'), ('si', 'Por equipos'), ('no', 'Individual')]

    nombre = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Nombre del deporte'}))
    por_equipos = forms.ChoiceField(
        required=False, choices=OPCIONES, widget=forms.Select)
    jugadores_min = forms.IntegerField(
        required=False, label='Jugadores por equipo (mínimo)',
        widget=forms.NumberInput(attrs={'min': 1}))

    def clean_nombre(self):
        nombre = self.cleaned_data['nombre'].strip()
        if nombre and len(nombre) < 2:
            raise forms.ValidationError('Escribe al menos 2 letras para buscar.')
        return nombre

    def clean_jugadores_min(self):
        minimo = self.cleaned_data['jugadores_min']
        if minimo is not None and minimo < 1:
            raise forms.ValidationError('El mínimo de jugadores debe ser 1 o más.')
        return minimo

    def clean(self):
        cleaned = super().clean()
        if not any([cleaned.get('nombre'), cleaned.get('por_equipos'),
                    cleaned.get('jugadores_min') is not None]):
            raise forms.ValidationError('Rellena al menos un campo para buscar.')
        return cleaned
    
class UbicacionForm(forms.ModelForm):
    class Meta:
        model = Ubicacion
        fields = ['nombre', 'direccion', 'capacidad', 'latitud', 'deportes']
        widgets = {
            'nombre': forms.TextInput(attrs={'placeholder': 'Ej: Polideportivo Norte'}),
            'direccion': forms.TextInput(),
            'capacidad': forms.NumberInput(attrs={'min': 1}),
            'latitud': forms.NumberInput(attrs={'step': 'any'}),
            'deportes': forms.CheckboxSelectMultiple(),   # widget distinto de Ubicacion
        }

    def clean_nombre(self):
        nombre = self.cleaned_data['nombre'].strip()
        if len(nombre) < 3:
            raise forms.ValidationError('El nombre debe tener al menos 3 caracteres.')
        return nombre

    def clean_capacidad(self):
        capacidad = self.cleaned_data['capacidad']
        if capacidad is not None and capacidad <= 0:
            raise forms.ValidationError('La capacidad debe ser mayor que 0.')
        return capacidad

    def clean_latitud(self):
        latitud = self.cleaned_data['latitud']
        if latitud is not None and not -90 <= latitud <= 90:
            raise forms.ValidationError('La latitud debe estar entre -90 y 90.')
        return latitud

    def clean_deportes(self):
        deportes = self.cleaned_data['deportes']
        if not deportes:
            raise forms.ValidationError('Selecciona al menos un deporte.')
        return deportes


class UbicacionBuscarForm(forms.Form):
    nombre = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Nombre de la ubicación'}))
    capacidad_min = forms.IntegerField(
        required=False, label='Capacidad mínima',
        widget=forms.NumberInput(attrs={'min': 1}))
    deporte = forms.ModelChoiceField(
        required=False, queryset=Deporte.objects.all(),
        empty_label='Todos', widget=forms.Select)

    def clean_capacidad_min(self):
        minimo = self.cleaned_data['capacidad_min']
        if minimo is not None and minimo < 1:
            raise forms.ValidationError('La capacidad mínima debe ser 1 o más.')
        return minimo

    def clean(self):
        cleaned = super().clean()
        if not any([cleaned.get('nombre'), cleaned.get('capacidad_min') is not None,
                    cleaned.get('deporte')]):
            raise forms.ValidationError('Rellena al menos un campo para buscar.')
        return cleaned
    
class UsuarioForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = ['nombre', 'email', 'fecha_nacimiento', 'activo']
        widgets = {
            'nombre': forms.TextInput(attrs={'placeholder': 'Nombre completo'}),
            'email': forms.EmailInput(attrs={'placeholder': 'correo@ejemplo.com'}),
            # widget distinto de Usuario
            'fecha_nacimiento': forms.DateInput(attrs={'type': 'date'},
                                                format='%Y-%m-%d'),
        }

    def clean_nombre(self):
        nombre = self.cleaned_data['nombre'].strip()
        if len(nombre) < 3:
            raise forms.ValidationError('El nombre debe tener al menos 3 caracteres.')
        return nombre

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        dominios_prohibidos = ['mailinator.com', 'tempmail.com', '10minutemail.com']
        if email.split('@')[-1] in dominios_prohibidos:
            raise forms.ValidationError('No se admiten correos desechables.')
        return email

    def clean_fecha_nacimiento(self):
        fecha = self.cleaned_data['fecha_nacimiento']
        if fecha:
            hoy = date.today()
            edad = hoy.year - fecha.year - (
                (hoy.month, hoy.day) < (fecha.month, fecha.day))
            if fecha > hoy:
                raise forms.ValidationError('La fecha de nacimiento no puede ser futura.')
            if edad < 14:
                raise forms.ValidationError('El usuario debe tener al menos 14 años.')
        return fecha


class UsuarioBuscarForm(forms.Form):
    ESTADOS = [('', 'Todos'), ('si', 'Activos'), ('no', 'Inactivos')]

    nombre = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Nombre del usuario'}))
    email = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Parte del correo'}))
    activo = forms.ChoiceField(required=False, choices=ESTADOS, widget=forms.Select)

    def clean_nombre(self):
        nombre = self.cleaned_data['nombre'].strip()
        if nombre and len(nombre) < 2:
            raise forms.ValidationError('Escribe al menos 2 letras en el nombre.')
        return nombre

    def clean_email(self):
        email = self.cleaned_data['email'].strip()
        if email and len(email) < 3:
            raise forms.ValidationError('Escribe al menos 3 caracteres del correo.')
        return email

    def clean(self):
        cleaned = super().clean()
        if not any([cleaned.get('nombre'), cleaned.get('email'),
                    cleaned.get('activo')]):
            raise forms.ValidationError('Rellena al menos un campo para buscar.')
        return cleaned
    
class EquipoForm(forms.ModelForm):
    class Meta:
        model = Equipo
        fields = ['nombre', 'fecha_creacion', 'color', 'activo',
                  'escudo', 'capitan', 'miembros']
        widgets = {
            'nombre': forms.TextInput(attrs={'placeholder': 'Nombre del equipo'}),
            'fecha_creacion': forms.DateInput(attrs={'type': 'date'},
                                              format='%Y-%m-%d'),
            'color': forms.TextInput(attrs={'placeholder': 'Ej: rojo'}),
            'escudo': forms.ClearableFileInput(attrs={'accept': 'image/*'}),
            'capitan': forms.Select(),
            # widget distinto de Equipo
            'miembros': forms.SelectMultiple(attrs={'size': 6}),
        }

    def clean_nombre(self):
        nombre = self.cleaned_data['nombre'].strip()
        if len(nombre) < 3:
            raise forms.ValidationError('El nombre debe tener al menos 3 caracteres.')
        return nombre

    def clean_fecha_creacion(self):
        fecha = self.cleaned_data['fecha_creacion']
        if fecha and fecha > date.today():
            raise forms.ValidationError('La fecha de creación no puede ser futura.')
        return fecha

    def clean_escudo(self):
        escudo = self.cleaned_data.get('escudo')
        if escudo and hasattr(escudo, 'size') and escudo.size > 2 * 1024 * 1024:
            raise forms.ValidationError('El escudo no puede pesar más de 2 MB.')
        return escudo

    def clean(self):
        cleaned = super().clean()
        capitan = cleaned.get('capitan')
        miembros = cleaned.get('miembros')
        if capitan and miembros is not None and capitan not in miembros:
            self.add_error('miembros', 'El capitán debe estar entre los miembros.')
        return cleaned


class EquipoBuscarForm(forms.Form):
    ESTADOS = [('', 'Todos'), ('si', 'Activos'), ('no', 'Inactivos')]

    nombre = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Nombre del equipo'}))
    color = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Color'}))
    activo = forms.ChoiceField(required=False, choices=ESTADOS, widget=forms.Select)

    def clean_nombre(self):
        nombre = self.cleaned_data['nombre'].strip()
        if nombre and len(nombre) < 2:
            raise forms.ValidationError('Escribe al menos 2 letras en el nombre.')
        return nombre

    def clean_color(self):
        color = self.cleaned_data['color'].strip()
        if color and len(color) < 3:
            raise forms.ValidationError('Escribe al menos 3 letras en el color.')
        return color

    def clean(self):
        cleaned = super().clean()
        if not any([cleaned.get('nombre'), cleaned.get('color'),
                    cleaned.get('activo')]):
            raise forms.ValidationError('Rellena al menos un campo para buscar.')
        return cleaned
    
class TorneoForm(forms.ModelForm):
    class Meta:
        model = Torneo
        fields = ['nombre', 'descripcion', 'formato', 'fecha_inicio',
                  'hora_partidos', 'max_participantes', 'es_publico',
                  'codigo_invitacion', 'cuota_inscripcion', 'reglamento',
                  'deporte', 'organizador', 'sede']
        widgets = {
            'nombre': forms.TextInput(attrs={'placeholder': 'Nombre del torneo'}),
            'descripcion': forms.Textarea(attrs={'rows': 3}),
            # widget distinto de Torneo
            'formato': forms.RadioSelect(),
            'fecha_inicio': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'hora_partidos': forms.TimeInput(attrs={'type': 'time'}, format='%H:%M'),
            'max_participantes': forms.NumberInput(attrs={'min': 2, 'max': 64}),
            'codigo_invitacion': forms.TextInput(attrs={'placeholder': 'Mín. 4 caracteres'}),
            'cuota_inscripcion': forms.NumberInput(attrs={'step': '0.01', 'min': 0}),
            'reglamento': forms.ClearableFileInput(attrs={'accept': 'application/pdf'}),
        }

    def clean_nombre(self):
        nombre = self.cleaned_data['nombre'].strip()
        if len(nombre) < 3:
            raise forms.ValidationError('El nombre debe tener al menos 3 caracteres.')
        return nombre

    def clean_max_participantes(self):
        maximo = self.cleaned_data['max_participantes']
        if maximo < 2 or maximo > 64:
            raise forms.ValidationError('Los participantes deben estar entre 2 y 64.')
        return maximo

    def clean_fecha_inicio(self):
        fecha = self.cleaned_data['fecha_inicio']
        # Solo exigimos fecha futura al crear o al cambiar la fecha
        if fecha and fecha < date.today() and (
                not self.instance.pk or 'fecha_inicio' in self.changed_data):
            raise forms.ValidationError('La fecha de inicio no puede ser pasada.')
        return fecha

    def clean_cuota_inscripcion(self):
        cuota = self.cleaned_data['cuota_inscripcion']
        if cuota is not None and cuota < 0:
            raise forms.ValidationError('La cuota no puede ser negativa.')
        return cuota

    def clean_codigo_invitacion(self):
        codigo = self.cleaned_data.get('codigo_invitacion')
        if codigo and len(codigo.strip()) < 4:
            raise forms.ValidationError('El código debe tener al menos 4 caracteres.')
        return codigo.strip() if codigo else codigo

    def clean_reglamento(self):
        archivo = self.cleaned_data.get('reglamento')
        if archivo and hasattr(archivo, 'size') and archivo.size > 5 * 1024 * 1024:
            raise forms.ValidationError('El reglamento no puede pesar más de 5 MB.')
        return archivo

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('es_publico') is False and not cleaned.get('codigo_invitacion'):
            self.add_error('codigo_invitacion',
                           'Un torneo privado necesita un código de invitación.')
        return cleaned


class TorneoBuscarForm(forms.Form):
    nombre = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Nombre del torneo'}))
    deporte = forms.ModelChoiceField(
        required=False, queryset=Deporte.objects.all(),
        empty_label='Todos', widget=forms.Select)
    formato = forms.ChoiceField(
        required=False, choices=[('', 'Todos')] + Torneo.FORMATOS,
        widget=forms.Select)

    def clean_nombre(self):
        nombre = self.cleaned_data['nombre'].strip()
        if nombre and len(nombre) < 2:
            raise forms.ValidationError('Escribe al menos 2 letras para buscar.')
        return nombre

    def clean(self):
        cleaned = super().clean()
        if not any([cleaned.get('nombre'), cleaned.get('deporte'),
                    cleaned.get('formato')]):
            raise forms.ValidationError('Rellena al menos un campo para buscar.')
        return cleaned
    
class PartidoForm(forms.ModelForm):
    class Meta:
        model = Partido
        fields = ['torneo', 'equipo_local', 'equipo_visitante',
                  'fecha_hora', 'jornada', 'estado', 'notas']
        widgets = {
            'torneo': forms.Select(),
            'equipo_local': forms.Select(),
            'equipo_visitante': forms.Select(),
            # widget distinto de Partido
            'fecha_hora': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'jornada': forms.NumberInput(attrs={'min': 1}),
            'estado': forms.Select(),
            'notas': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['fecha_hora'].input_formats = ['%Y-%m-%dT%H:%M']

    def clean_jornada(self):
        jornada = self.cleaned_data['jornada']
        if jornada < 1:
            raise forms.ValidationError('La jornada debe ser 1 o mayor.')
        return jornada

    def clean(self):
        cleaned = super().clean()
        local = cleaned.get('equipo_local')
        visitante = cleaned.get('equipo_visitante')
        torneo = cleaned.get('torneo')
        fecha = cleaned.get('fecha_hora')

        if local and visitante and local == visitante:
            self.add_error('equipo_visitante',
                           'El equipo local y el visitante no pueden ser el mismo.')

        if torneo and fecha and fecha.date() < torneo.fecha_inicio:
            self.add_error('fecha_hora',
                           'El partido no puede ser antes del inicio del torneo '
                           f'({torneo.fecha_inicio:%d/%m/%Y}).')
        return cleaned


class PartidoBuscarForm(forms.Form):
    torneo = forms.ModelChoiceField(
        required=False, queryset=Torneo.objects.all(),
        empty_label='Todos', widget=forms.Select)
    estado = forms.ChoiceField(
        required=False, choices=[('', 'Todos')] + Partido.ESTADOS,
        widget=forms.Select)
    jornada = forms.IntegerField(
        required=False, widget=forms.NumberInput(attrs={'min': 1}))

    def clean_jornada(self):
        jornada = self.cleaned_data['jornada']
        if jornada is not None and jornada < 1:
            raise forms.ValidationError('La jornada debe ser 1 o mayor.')
        return jornada

    def clean(self):
        cleaned = super().clean()
        if not any([cleaned.get('torneo'), cleaned.get('estado'),
                    cleaned.get('jornada') is not None]):
            raise forms.ValidationError('Rellena al menos un campo para buscar.')
        return cleaned