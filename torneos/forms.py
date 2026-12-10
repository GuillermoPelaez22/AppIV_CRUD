from django import forms
from .models import Deporte, Ubicacion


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