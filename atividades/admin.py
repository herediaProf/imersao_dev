from django.contrib import admin
from .models import TarefaKanban, PartidaJogoDaVelha


@admin.register(TarefaKanban)
class TarefaKanbanAdmin(admin.ModelAdmin):
    list_display = ("titulo", "status", "criado_em")
    list_filter = ("status",)
    search_fields = ("titulo", "descricao")


@admin.register(PartidaJogoDaVelha)
class PartidaJogoDaVelhaAdmin(admin.ModelAdmin):
    list_display = ("id", "jogador_atual", "vencedor", "finalizado")
