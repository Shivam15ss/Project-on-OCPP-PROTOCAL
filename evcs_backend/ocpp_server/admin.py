from django.contrib import admin
from .models import Transaction , Charger, Connector, MeterValue


# Register your models here.
admin.site.register(Charger)
admin.site.register(Connector)
admin.site.register(Transaction)
admin.site.register(MeterValue)