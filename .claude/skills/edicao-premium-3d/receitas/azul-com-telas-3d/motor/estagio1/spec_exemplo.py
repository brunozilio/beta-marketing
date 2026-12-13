"""Edit decisions (decupagem): each short = one camera clip; pieces = (first_word_idx, last_word_idx) from wordlists/<clip>.txt,
in playback order. Best take per line, false starts / wrong words / director talk removed."""

THEMES = {
    "home": "01_Home_and_Family",
    "stress": "02_Stress_and_Health",
    "business": "03_Business_Owners",
    "agents": "04_For_Agents",
    "review": "05_Policy_Review",
    "holiday": "06_Holidays",
}

SHORTS = [
    # --- Home & family
    dict(n=1, theme="home", name="Life_Milestones_EN", clip="FX3_9048", pieces=[(11, 77)],
         note="take único limpo"),
    dict(n=2, theme="home", name="Life_Milestones_ES", clip="FX3_9046", pieces=[(39, 67), (78, 117)],
         note="tirado o falso começo 'No esperes que algo suceda porque tu...' e o 'Okay, keep going'"),
    dict(n=3, theme="home", name="First_Home", clip="FX3_9056", pieces=[(22, 46), (80, 120), (136, 156)],
         note="abertura do 2º take (o 1º foi reprovado no set); 'Life insurance... right choice' refeito; 'This policy gives you...' do 3º take"),
    dict(n=4, theme="home", name="Protect_Your_Home_Living_Benefits", clip="FX3_9057",
         pieces=[(44, 59), (82, 107), (173, 189), (195, 210), (212, 242)],
         note="tirados 'financial immersions... blah blah', a pergunta US/United States e o 'Americans' repetido; fica 'American homes'"),
    dict(n=5, theme="home", name="Foreclosure_Health", clip="FX3_9058", pieces=[(102, 117), (144, 173), (181, 191), (213, 258)],
         note="ordem certa 'heart attacks, cancer' (o take lido ao contrário saiu); 'One diagnosis can turn' do 3º take; 'A life insurance...' do take completo"),
    # --- Stress & health
    dict(n=6, theme="stress", name="Constant_Stress_EN", clip="FX3_9049", pieces=[(311, 332), (28, 43), (441, 466), (80, 129)],
         note="abertura do 2º take ('heart attacks'); 'built-up tension' do último take aprovado pela direção; resto do 1º take"),
    dict(n=7, theme="stress", name="Constant_Stress_ES", clip="FX3_9047", pieces=[(132, 155), (194, 208), (229, 306)],
         note="tirado 'se resiste... sino también tambalean' (refeito 'se resiente... también se tambalean') e o 'te pasa fa-'"),
    dict(n=8, theme="stress", name="Stress_Cant_Be_Seen", clip="FX3_9050", pieces=[(2, 22), (33, 67), (82, 105)],
         note="'What if one day...' do 2º take; 3 falsos começos de 'Because you can't take care...' tirados"),
    # --- Business owners / workers
    dict(n=9, theme="business", name="Construction_Workers", clip="FX3_9051", pieces=[(245, 290), (305, 346)],
         note="take 2 (o roteiro certo; no take 1 o fechamento estava diferente); 'It provides income...' refeito"),
    dict(n=10, theme="business", name="Business_Owner_Engine", clip="FX3_9052", pieces=[(1, 34), (74, 124)],
         note="tiradas as 3 tentativas que travaram em 'Living Benefits allows you...' (e o 'why am I tripping?')"),
    dict(n=11, theme="business", name="Business_Owner_Question", clip="FX3_9053", pieces=[(27, 104)],
         note="2º take da abertura (mais fluido) até o fim"),
    # --- Agents
    dict(n=12, theme="agents", name="Agents_Protect_Yourself", clip="FX3_9059", pieces=[(93, 115), (162, 174), (130, 153)],
         note="take completo + a frase 'Having life insurance...' refeita a pedido da direção"),
    dict(n=13, theme="agents", name="Agents_Real_Solutions", clip="FX3_9060", pieces=[(1, 86), (108, 149), (157, 187)],
         note="tirados 'functional fe-', 'situation' (palavra errada) e o 'Immediate peace of mind, not just s-'"),
    # --- Policy review
    dict(n=14, theme="review", name="Annual_Review_Dont_Forget", clip="FX3_9061", pieces=[(83, 113), (135, 168), (191, 220)],
         note="5º take da abertura; 'confirm your beneficiaries' incompleto tirado; 'ensure you have Living Benefits' (correção da direção)"),
    dict(n=15, theme="review", name="Annual_Review_4_Reasons", clip="FX3_9062", pieces=[(33, 46), (72, 158)],
         note="3º take da pergunta; 'Number one, coverage' do take que vai até o fim"),
    dict(n=16, theme="review", name="Update_Address_Beneficiaries", clip="FX3_9063", pieces=[(4, 45), (167, 194), (92, 122)],
         note="'And what's even worse...' da regravação 'in one line' pedida pela direção"),
    # --- Holidays
    dict(n=17, theme="holiday", name="Valentines_Love_With_Intention", clip="FX3_9054", pieces=[(83, 104), (135, 177)],
         note="abertura do 2º take (depois do teleprompter); 'a life insurance policy with Living Benefits...' do take limpo"),
    dict(n=18, theme="holiday", name="Gift_That_Cant_Be_Wrapped", clip="FX3_9055", pieces=[(19, 59), (75, 103)],
         note="2º take da abertura; 'it's not an expense...' refeito"),
]

SETUP = {"FX3_9046": "couch_beige", "FX3_9047": "couch_beige", "FX3_9048": "couch_beige", "FX3_9049": "couch_beige",
         "FX3_9050": "couch_beige", "FX3_9051": "couch_beige", "FX3_9052": "couch_beige", "FX3_9053": "couch_beige",
         "FX3_9054": "couch_pink"}
SETUP.update({f"FX3_90{n}": "counter_pink" for n in range(55, 64)})
LANG = {"Life_Milestones_ES": "es", "Constant_Stress_ES": "es"}

# ---------------------------------------------------------------- receita edição azul (lido por eng/base.py)
# SETUP: clipe da câmera -> nome do CENÁRIO (luz/roupa/lugar). Cada cenário tem a sua placa de fundo expandido em
#        motion/fundo_expandido/<cenario>_placa.png e é a chave das regras por cenário abaixo.
# CHAVE_BRANCA: cenários em que a roupa/fundo é de um tom onde o azul-céu NÃO lê (apresentadora de blusa rosa:
#        azul-céu, azul royal, aura e faixa não leem -> termo-chave em BRANCO). B-roll e telas 3D seguem azuis.
CHAVE_BRANCA = ("couch_pink", "counter_pink")
