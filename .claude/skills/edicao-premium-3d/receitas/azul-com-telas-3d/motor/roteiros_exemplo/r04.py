"""#04 Protect_Your_Home_Living_Benefits (44,71 s) — bancada."""
from dsl import Diretor
N = 4

def montar():
    D = Diretor(N)
    D.F("Life insurance with |")
    c = D.broll(2.30, 3.95, "porch-rocking-chairs", "protects | YOUR HOME", inicio=0.5)
    D.icone("casa", 2.40, 3.95, 478, 1090, 220, cena=c)
    D.F("if illness, injury, | _or diagnosis_ | TAKES YOU OUT.")
    D.F("Serious health events | _like_ | HEART ATTACKS, CANCER,")
    D.icone("coracao", 9.58, 11.62)
    D.F("aren't just | HEALTH EMERGENCIES.")
    D.broll(13.55, 16.25, "couple-worried-documents", "They become | FINANCIAL EMERGENCIES", inicio=0.5)
    D.F("your mortgage, income, | _and family's future_ | !AT RISK.")
    D.azul3d(19.48, 20.85, "DID YOU | KNOW")
    D.F("medical issues | _are linked to about_ | HALF")
    D.broll(23.45, 25.90, "for-sale-sign-house", "of all | HOME FORECLOSURES | _in the US,_", inicio=6.0,
            pos="cima")                                # embaixo o texto cairia em cima da placa FOR SALE
    D.broll(25.90, 31.55, "aerial-suburb", "_and potentially_ | 1.5 MILLION | _American homes_ | are at risk every year", inicio=2.0)
    D.F("because of | ILLNESS-RELATED | _financial disruption?_")
    D.recorte(34.45, 36.85, "If you're healthy today, | _this is the_ | MOMENT")
    D.broll(36.85, 39.15, "father-daughter-bike", "to protect | YOUR LIFE | _and your family_", inicio=2.0)
    D.F("with life insurance | _with_ |.")
    D.cta()
    return D.fim()
