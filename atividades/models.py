from django.db import models


class TarefaKanban(models.Model):
    STATUS_CHOICES = [
        ("backlog", "Backlog do Produto"),
        ("todo", "A Fazer"),
        ("doing", "Em Andamento"),
        ("done", "Concluído"),
    ]

    titulo = models.CharField(max_length=100)
    descricao = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="todo")
    criado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.titulo} [{self.get_status_display()}]"


class PartidaJogoDaVelha(models.Model):
    tabuleiro = models.CharField(max_length=9, default=".........")
    jogador_atual = models.CharField(max_length=1, default="X")
    vencedor = models.CharField(max_length=1, default="", blank=True)
    finalizado = models.BooleanField(default=False)


class BatalhaNaval(models.Model):
    # Armazena posições dos navios como JSON, ex: [{"x": 2, "y": 4}, {"x": -1, "y": 1}]
    navios = models.JSONField(default=list)
    # Histórico de disparos efetuados
    tiros = models.JSONField(default=list)
    pontuacao = models.IntegerField(default=0)

    def __str__(self):
        return f"Partida Batalha Naval #{self.id}"


from django.db import models


class PartidaJogoDaForca(models.Model):
    palavra_secreta = models.CharField(max_length=50, default="PYTHON")
    dica = models.CharField(max_length=100, default="Linguagem de Programação")
    letras_chutadas = models.CharField(max_length=50, default="")
    tentativas_maximas = models.IntegerField(default=6)
    finalizado = models.BooleanField(default=False)
    vencedor = models.BooleanField(default=False)

    def __str__(self):
        return f"Forca #{self.id} - {self.palavra_secreta}"
