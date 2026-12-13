# Each short: beats; each beat: who, hook, pieces=[(take, start_phrase, near_start, end_phrase, near_end)]
# T01-T03 = the client ("Cliente"), T04-T06 = Laura McElroy (agent)
# Kept out on the director's request: carrier names, the "we had to fight for a reconsideration" part, SVT, Laura's commission.  # the agent's commission
def P(t, a, na, b, nb):
    return (t, a, na, b, nb)

SHORTS = {
"AG1_LAURA_the_phone_call": dict(kind="AGENTE", title="A ligação: \"acho que eu tive um infarto\"", beats=[
 dict(who="Laura", hook=True, pieces=[P("T04", "Well, I get a call one day", 1782.2, "uh", 1784.66),
                                     P("T04", "and he said, Well, I just thought", 1791.7, "I've had a heart attack", 1794.4)]),
 dict(who="Laura", pieces=[P("T04", "And I said, sure you have", 1796.2, "I'm in the hospital right now", 1816.5)]),
 dict(who="Laura", pieces=[P("T04", "So we started", 1819.2, "for our claims", 1861.5)]),
 dict(who="Laura", pieces=[P("T05", " being a friend of mine", 93.9, "But we did it together", 119.2)]),
]),
"AG2_LAURA_who_takes_care_of_you": dict(kind="AGENTE", title="Quem vai cuidar de você?", beats=[
 dict(who="Laura", hook=True, pieces=[P("T04", "you're right, you are not married", 468.9, "when a life event happens", 474.7)]),
 dict(who="Laura", pieces=[P("T04", "I'm McElroy with Financial, and", 60.9, "for over 20 years", 65.5)]),
 dict(who="Laura", pieces=[P("T04", "When we are out there sharing", 423.4, "leave this money to", 453.5)]),
 dict(who="Laura", pieces=[P("T04", "after getting to know him", 909.3, "three and a half years", 928.0)]),
 dict(who="Laura", pieces=[P("T04", "So when's dad had the stroke", 1280.5, "his parents were in", 1313.5)]),
 dict(who="Laura", pieces=[P("T04", "So really wanted to be protected in case", 1402.1, "don't have to die to use", 1416.3)]),
]),
"AG3_LAURA_dont_have_to_die": dict(kind="AGENTE", title="Seguro de vida que você não precisa morrer pra usar", beats=[
 dict(who="Laura", hook=True, pieces=[P("T04", "You know, for America today", 160.5, "sick before ever dying", 169.5)]),
 dict(who="Laura", pieces=[P("T04", "Well, we all know the traditional", 92.8, "when you need that most", 127.0)]),
 dict(who="Laura", pieces=[P("T04", "So if you had a cancer", 132.6, "during your lifetime", 146.5)]),
 dict(who="Laura", pieces=[P("T04", "And when someone is in the hospital", 171.5, "no longer working", 181.5)]),
 dict(who="Laura", pieces=[P("T04", ", to me, are all about freedom", 206.8, "memories with your family", 220.0)]),
 dict(who="Laura", pieces=[P("T04", "You know what? We can't cure", 290.6, "hope for a future", 318.2)]),
]),
"CL1_CLIENTE_widow_maker": dict(kind="CLIENTE", title="O infarto \"widow maker\"", beats=[
 dict(who="Cliente", hook=True, pieces=[P("T02", "On May 11th", 342.8, "the one they call the widow maker", 365.9)]),
 dict(who="Cliente", pieces=[P("T02", "And I didn't know it at the time", 379.8, "it seems like I shouldn't be", 412.0)]),
 dict(who="Cliente", pieces=[P("T02", "so I went to bed", 624.3, "of that nature, right", 641.0)]),
 dict(who="Cliente", pieces=[P("T02", "So if, when you go from not knowing", 918.9, "It was for me", 931.5)]),
 dict(who="Cliente", pieces=[P("T02", "And I said, Can I have the room", 1036.0, "ask for God's help", 1065.4)]),
]),
"CL2_CLIENTE_17500_in_559000_out": dict(kind="CLIENTE", title="US$ 17.500 pagos, US$ 559.000 recebidos", beats=[
 dict(who="Cliente", hook=True, pieces=[P("T02", "after putting", 1667.5, "return on premium dollars", 1686.5)]),
 dict(who="Cliente", pieces=[P("T01", "I'm, and this is my story", 265.4, " story", 267.0)]),
 dict(who="Cliente", pieces=[P("T01", "2015 had been great", 2021.7, "quite a few bills", 2030.5),
                            P("T01", "over the next several months", 2072.5, "that's all I could afford", 2094.1)]),
 dict(who="Cliente", pieces=[P("T01", "And she even came back", 2096.2, "I got started", 2127.5)]),
 dict(who="Cliente", pieces=[P("T02", "And over the next three years", 286.8, "unexpected might happen", 308.5)]),
]),
"CL3_CLIENTE_my_mom": dict(kind="CLIENTE", title="O que aconteceu com a minha mãe", beats=[
 dict(who="Cliente", hook=True, pieces=[P("T01", "But when I was a kid", 1151.4, "after Mom died", 1172.5)]),
 dict(who="Cliente", pieces=[P("T01", "she was a good old West girl", 1311.7, "Our house was always full", 1332.4),
                            P("T01", "She was a", 1344.2, "died too soon", 1347.5)]),
 dict(who="Cliente", pieces=[P("T01", "that was tough because", 1535.5, "I love you more", 1551.5)]),
 dict(who="Cliente", pieces=[P("T01", " was dealing with", 1867.5, "quality time with Mom", 1879.5),
                            P("T01", "that was the seed", 1903.5, "Who would take care of me", 1922.0)]),
]),
"MX1_MIX_i_would_have_gone_bankrupt": dict(kind="MIX", title="Eu teria falido", beats=[
 dict(who="Laura", hook=True, pieces=[P("T05", "I think would tell you himself", 993.1, "financial resources coming in", 1011.0)]),
 dict(who="Cliente", pieces=[P("T02", "my situation had already been highly stressful", 1471.0, "I never worried about it", 1526.0)]),
 dict(who="Laura", pieces=[P("T05", "We all have car payments", 778.2, "financial resources in place", 803.9)]),
 dict(who="Laura", pieces=[P("T05", "and I could not be any more proud", 806.2, "He took action", 812.5),
                           P("T05", "And pennies on the dollars", 826.5, " won that game", 828.5)]),
]),
"MX2_MIX_she_never_gave_up": dict(kind="MIX", title="Ela não desistiu de mim", beats=[
 dict(who="Cliente", hook=True, pieces=[P("T03", "I gave a talk at our annual", 53.0, "how I feel about her", 72.6)]),
 dict(who="Laura", pieces=[P("T04", "So over the last 20 years", 691.3, "", 703.0),
                           P("T04", "He's brightened up my life", 541.1, "what we have to offer", 564.0)]),
 dict(who="Cliente", pieces=[P("T01", "And she gave a 15-minute presentation", 716.0, "saw the need for myself for the first time", 748.0)]),
 dict(who="Cliente", pieces=[P("T03", "If I hadn't met her", 74.6, "One person can change your life", 97.0)]),
]),
"MX3_MIX_before_its_too_late": dict(kind="MIX", title="Antes que seja tarde", beats=[
 dict(who="Cliente", hook=True, pieces=[P("T03", "It's probably true", 984.6, "for quite some time, if ever", 1001.0)]),
 dict(who="Laura", pieces=[P("T06", " didn't know that May 12th", 478.5, "what tomorrow may bring", 490.3)]),
 dict(who="Cliente", pieces=[P("T03", "And so my point is", 1004.5, "Get covered today", 1048.1)]),
 dict(who="Laura", pieces=[P("T06", "Do not wait", 193.0, "any coverage in place", 205.0),
                           P("T06", "My advice to you would be", 283.5, "Get", 303.0)]),
 dict(who="Cliente", pieces=[P("T03", "Get, and get them today", 1299.3, "get them today", 1300.8)]),
]),
}
