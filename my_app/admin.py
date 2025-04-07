from django.contrib import admin
from .models import CustomUser, Wallet, Transaction, Feed

# Register your models here.

class MonitorAdmin(admin.ModelAdmin):
    list_display = ('sender','receiver','amount','type')
    search_fields = ('sender', 'receiver')
    # list_filter = ('type')
    
admin.site.register(CustomUser)
admin.site.register(Wallet)
admin.site.register(Transaction, MonitorAdmin)
admin.site.register(Feed)