from django.urls import path
from . import views

urlpatterns = [
    path("", views.jogo_view, name="jogo"),
    path("reiniciar/", views.reiniciar_jogo, name="reiniciar"),
    path("kanban/", views.kanban_view, name="kanban"),
    path("mover/<int:tarefa_id>/<str:novo_status>/", views.mover_tarefa, name="mover"),
    path("kanban/adicionar/", views.adicionar_tarefa, name="adicionar_tarefa"),
    path("batalha/", views.iniciar_batalha_naval, name="batalha_naval"),
    path(
        "batalha/<int:partida_id>/disparar/",
        views.disparar_parabola,
        name="disparar_parabola",
    ),
    path("forca/", views.forca_view, name="forca"),
    path("plano/", views.plano_cartesiano_view, name="plano_cartesiano"),
    path("decodificador/", views.decodificador_log_view, name="decodificador_log"),
    path("termodinamica/", views.termodinamica_view, name="termodinamica"),
    path("quimica/", views.quimica_parser_view, name="quimica_parser"),
]
