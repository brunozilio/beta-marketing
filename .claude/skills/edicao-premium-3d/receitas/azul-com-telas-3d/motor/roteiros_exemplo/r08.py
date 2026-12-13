"""#08 Stress_Cant_Be_Seen (29,53 s) — sofá."""
from dsl import Diretor
N = 8

def montar():
    D = Diretor(N)
    D.F("STRESS | _can't be seen,_")
    D.icone("coracao", 0.25, 2.25)
    D.F("but it comes at | !HIGH COST.")
    D.broll(4.70, 9.13, "worker-hardhat-stress", "Do you work under | CONSTANT PRESSURE? | _Feel stress all the time?_", inicio=0.3)   # operário, não estudante
    D.broll(9.13, 12.30, "man-exhausted-sofa", "What if one day | YOUR BODY | _just stops by force?_", inicio=0.5)
    D.F("Having life insurance | _with_ |")
    D.azul3d(14.75, 16.95, "A PRIVILEGE", sub="in today's world.")
    # família americana branca; os rostos ficam baixos -> pilha desce (y_base 1490) e o escudo vai para a parede
    c = D.broll(16.95, 21.52, "family-sofa-smiling", "It gives you and your family | FINANCIAL PROTECTION | _when you need it most._",
                inicio=0.5, y_base=1490)
    D.icone("escudo", 19.40, 21.50, 915, 360, 200, cena=c)
    D.recorte(21.52, 25.94, "Because you can't | _take care of anyone_ | IF YOU'RE THE ONE | _who falls first,_")
    D.cta("contact the person | _who shared_ | THIS VIDEO | for more information.")
    return D.fim()
