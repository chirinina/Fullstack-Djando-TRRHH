from datetime import date
from django.core.exceptions import ValidationError


def validate_non_negative(value):
    if value < 0:
        raise ValidationError('El valor no puede ser negativo.')


def validate_postgrado_email(value):
    if not value.lower().endswith('@posgrado.edu'):
        raise ValidationError('El correo debe pertenecer al dominio @posgrado.edu.')


def validate_start_date_not_future(value):
    if value > date.today():
        raise ValidationError('La fecha de inicio no puede ser futura.')
