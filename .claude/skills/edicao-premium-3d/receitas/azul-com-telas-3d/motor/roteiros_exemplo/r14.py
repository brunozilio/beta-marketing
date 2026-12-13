"""#14 Annual_Review_Dont_Forget (34,45 s) — bancada; fecha com "as soon as possible."."""
from dsl import Diretor
N = 14

def montar():
    D = Diretor(N)
    D.F("Let me tell you | SOMETHING IMPORTANT.")
    D.F("Having a life insurance policy | _isn't something you buy once_", zoom=1.32)
    D.broll(5.20, 6.30, "filing-documents", "AND FORGET ABOUT.", inicio=3.5)
    D.broll(6.30, 9.20, "dad-daughters-shoulders", "Your life changes, | YOUR GOALS CHANGE,", inicio=0.5)
    D.F("and your protection | SHOULD CHANGE TOO.")
    D.suavizar_corte(11.55)                     # jump cut -> leve punch-in no corte
    D.F("that's why")
    D.azul3d(12.40, 15.55, "ANNUAL | POLICY REVIEW", sub="is so important,")
    D.F("to make sure | YOUR COVERAGE | _is still enough,_")
    D.icone("calendario", 15.58, 17.95)
    D.F("to confirm your | BENEFICIARIES | _are correct,_")
    D.broll(20.77, 24.52, "senior-reviewing-bills", "review your payment | _so your policy isn't_ | !AT RISK OF LAPSING,", inicio=0.3)
    D.broll(24.52, 28.35, "doctor-clipboard", "And ensure you have | | _in case of an illness._", inicio=1.0)
    D.recorte(28.35, 30.95, "If you haven't | REVIEWED YOUR POLICY | _this year,_")
    D.cta("contact the person | _who shared_ | THIS VIDEO | as soon as possible.")
    return D.fim()
