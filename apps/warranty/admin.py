from django.contrib import admin

from .models import Review, Warranty, WarrantyClaim

admin.site.register(Warranty)
admin.site.register(WarrantyClaim)
admin.site.register(Review)
