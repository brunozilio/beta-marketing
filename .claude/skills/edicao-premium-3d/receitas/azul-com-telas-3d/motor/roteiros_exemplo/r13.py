"""#13 Agents_Real_Solutions (65,06 s) — bancada; poucos cortes -> punches; fecha com "we're here to help you."."""
from dsl import Diretor
N = 13

def montar():
    D = Diretor(N)
    D.F("Are you offering | SOLUTIONS | _that truly help your clients?_")
    D.F("Many life insurance agents | SELL PRODUCTS", zoom=1.32)
    D.broll(6.15, 8.05, "contract-flatlay", "that sound good | ON PAPER,", inicio=0.5)
    D.F("but when the client | _actually needs them,_ | !THEY DON'T WORK.")
    D.suavizar_corte(11.30)                     # jump cut (fechado dos dois lados) -> abre um pouco no corte
    D.F("Policies that only | ACTIVATE UPON DEATH,")
    D.F("products with | NO REAL,", zoom=1.0)
    D.F("coverage that fails | _to solve the real_ | FINANCIAL PROBLEM | _a family faces._", zoom=1.32)
    D.azul3d(21.55, 22.90, "WHAT'S THE | RESULT?")
    D.broll(22.90, 26.20, "woman-worried-phone", "Disappointed clients, | DAMAGED REPUTATION,", inicio=2.0)
    D.F("agents who lose | CONFIDENCE | _in what they offer._")
    D.broll(29.05, 31.70, "team-meeting-bright", "We believe in a | DIFFERENT WAY | _of working._", inicio=0.5)
    D.F("Offering life insurance | _with_ |", zoom=1.0)
    D.F("isn't just | SELLING.")
    D.F("It's delivering a | FUNCTIONAL HUMAN | _and financial solution_")
    D.F("that helps the client | _while they're_ | STILL ALIVE", zoom=1.32)
    D.F("and when they | NEED IT MOST.")
    D.F("ACCESS TO MONEY | _in case of_", zoom=1.0)
    D.icone("moeda", 44.40, 46.40)
    D.broll(46.40, 49.25, "doctor-bp-patient-headscarf", "critical, chronic, | _or_ | TERMINAL ILLNESS.", inicio=1.0)
    D.F("Real | FINANCIAL PROTECTION | _for the client and their family._")
    D.icone("escudo", 50.20, 52.70)
    D.recorte(52.72, 56.55, "Immediate | PEACE OF MIND, | _not just future promises._")
    D.F("If you're ready to stop | _offering_ | EMPTY PRODUCTS,", zoom=1.32)
    D.F("if you want to | REPRESENT")
    D.broll(61.10, 63.70, "elderly-couple-confetti", "something that | TRULY TRANSFORMS LIVES,", inicio=0.5)
    D.cta("We're | HERE TO HELP YOU.")
    return D.fim()
