"""#09 Construction_Workers (32,41 s) — sofá."""
from dsl import Diretor
N = 9

def montar():
    D = Diretor(N)
    # obra de verdade nos EUA (equipe de capacete e cinto na estrutura de madeira), não alguém arrumando a própria casa,
    # e mais imagens de construtores: uma imagem por item da lista
    D.broll(0.0, 1.80, "aerial-house-frame-workers", "Every day you | BUILD FOR OTHERS", inicio=0.8)
    D.broll(1.80, 2.66, "aerial-house-being-built", "HOMES,", inicio=1.0, whoosh=False)
    D.broll(2.66, 3.54, "cranes-blue-sky", "BUILDINGS,", inicio=0.5, whoosh=False)
    D.broll(3.54, 4.95, "nail-gun-framing", "SOLID STRUCTURES.", inicio=8.8, whoosh=False)
    D.F("But who protects | YOUR HOME | _and your family_")
    D.icone("casa", 5.42, 7.60)
    D.F("if one day | YOU CAN'T RETURN | _to work?_")
    D.F("Life insurance with | | _gives you that support_")
    D.broll(13.00, 17.85, "man-blood-pressure", "if you become | SERIOUSLY ILL | _or face a major medical situation._", inicio=0.5)   # homem 40+ sendo atendido
    D.F("It provides | INCOME | _when you can't earn it,_")
    D.icone("moeda", 18.72, 21.00)
    D.F("giving you a | PEACE OF MIND | _to you and your loved ones._")
    D.azul3d(24.30, 26.35, "BUILD YOUR | OWN SECURITY")
    D.recorte(26.35, 29.07, "You're | WORTH IT. | _Your family deserves it._")
    D.cta()
    return D.fim()
