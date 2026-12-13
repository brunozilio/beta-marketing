"""#16 Update_Address_Beneficiaries (39,75 s) — bancada."""
from dsl import Diretor
N = 16

def montar():
    D = Diretor(N)
    D.F("If your life insurance policy | _has your_ | OLD ADDRESS,")
    D.F("it's like having coverage | !THAT NO ONE CAN FIND.")
    D.azul3d(6.80, 8.55, "IT'S THAT | SIMPLE.")
    D.broll(8.55, 10.15, "couple-packing-boxes", "Because | WHEN YOU MOVE,", inicio=0.5)
    # mesmo plano com um número de telefone padrão escrito na tela -> tela trocada no próprio clipe
    # (broll/_tela_fone/tela_fone.py: discador com (555) 123-4567 digitado na fala); texto em cima, sem cobrir a tela
    D.broll(10.15, 11.40, "phone-number-screen", "CHANGE YOUR | PHONE NUMBER,", inicio=0.5, pos="cima")
    D.broll(11.40, 13.15, "woman-bank-card-laptop", "or switch | BANK ACCOUNTS,", inicio=0.5)
    D.F("your policy can | FALL BEHIND | _without even realizing it._")
    D.F("And what's even worse | _is when the_ | BENEFICIARIES | haven't been updated")
    D.broll(21.02, 22.75, "mother-baby", "after the birth | OF YOUR CHILDREN,", inicio=0.5)
    D.broll(22.75, 23.65, "couple-apart-upset", "A DIVORCE,", inicio=0.5)
    D.F("or simply because | _you don't have a_ | CONTINGENT BENEFICIARY.")
    D.recorte(27.94, 32.55, "That's why an annual | _life insurance policy_ | REVIEW | _is essential._")
    D.F("Your policy should be | READY TO BE USED | _when it's needed._")
    D.cta()
    return D.fim()
