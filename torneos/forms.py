from django import forms
from .models import Deporte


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