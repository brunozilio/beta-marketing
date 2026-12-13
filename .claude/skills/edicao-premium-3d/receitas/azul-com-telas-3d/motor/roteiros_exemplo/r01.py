"""#01 Life_Milestones_EN (20,4 s) — piloto no DSL: só sans (Light/Medium/Bold), blocos centrados e encaixados."""
from dsl import Diretor

N = 1

def montar():
    D = Diretor(N, moves=[(4.75, 3.0, 1.40)])
    D.F("Did you just | BUY A HOME?")
    D.icone("casa", 0.91, 1.60)
    c = D.broll(1.60, 2.62, "wedding-dance", "GOT MARRIED?", inicio=5.0)
    D.icone("aliancas", 1.70, 2.62, 540, 1060, 230, cena=c)
    D.broll(2.62, 4.62, "mother-newborn", "Welcome a baby | _into your life?_", inicio=1.0, pos="cima")
    D.F("You need to protect | _all those things that_ | MATTER MOST")
    D.icone("escudo", 5.11, 7.12)
    D.broll(7.12, 8.40, "father-son", "_to you and_ | YOUR FAMILY.", inicio=2.0)
    D.azul3d(8.40, 10.26, "DON'T | WAIT.", sub="until something happens.")
    D.punch(10.26, 1.42)
    D.F("It might be | !TOO LATE.")
    D.punch(11.74, 1.0)
    D.F("Life insurance with |")
    D.recorte(13.40, 16.77, "can help you | _in the most_ | IMPORTANT | _moments of your life._")
    D.cta()
    return D.fim()
