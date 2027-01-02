# Cancún Report · cuota de entrada a México 2027. Datos leídos el 1 ene 2027:
# DNR de 983 (~49 USD) a 1,158 pesos (~58 USD) desde el 1 ene; en vuelos suele ir dentro del boleto: USA TODAY vía AOL (31 dic), Cancun Sun (1 ene), El Imparcial, Travel and Tour World
# Visitax (estatal, aparte): 293 pesos, ~15 USD por persona, solo visitax.gob.mx, un QR por viajero: USA TODAY (31 dic), Luces del Siglo (2 dic), Cancun Sun (17 dic: copias cobran 35 a 65 USD de más; 1 ene: 30 a 60)
# No coinciden si los niños pagan la federal: no se dice. Boletos comprados antes del 1 ene: sin dato, no se dice. Visitax sube con la UMA en febrero.
RESALTAR = r'2027\?|WENT UP|\$|YOUR TICKET|TWICE|VISITAX|DOUBLE|QR|BOOKED'
FIX_EXTRA = []
CAJAS = {
 'IMG_6114': [[(0,0,612,720,692),(4.6,0,612,720,692)]],
 'IMG_6285': [[(3.6,544,596,625,630),(4.2,544,596,634,632),(4.8,515,586,617,626),(5.4,460,552,580,604),(6.0,395,514,532,572),(6.3,361,494,512,556),(6.6,316,474,478,540),(6.9,254,448,429,520),(7.2,171,421,358,500)]]}
R = [
 ("Flying to Cancun in twenty twenty-seven?", [('FLYING TO CANCÚN|IN 2027?',5)], ('IMG_6285',4.55), (.62,.36,1.3,1.36), .05),
 ("Mexico's entry fee just went up.", [("MEXICO'S",2),('ENTRY FEE',2),('JUST WENT UP.',3)], ('IMG_6113',4.3), (.5,.2,1.52,1.6), .14),
 ("From forty-nine dollars, to fifty-eight.", [('FROM $49',5),("TO $58 EACH.",4)], ('IMG_6114',.1), (.5,.6,1.0,1.12), .16),
 ("Flying in? It's usually in your ticket already.", [('FLYING IN?',3),("IT'S USUALLY",3),('IN YOUR TICKET.',6)], ('IMG_6109',12.4), (.5,.5,1.0,1.1), .14),
 ("So don't pay it twice.", [("SO DON'T",2),('PAY IT TWICE.',3)], ('IMG_6112',10.4), (.5,.62,1.0,1.1), .18),
 ("The one that isn't? Visitax.", [("THE ONE",2),("THAT ISN'T?",2),('VISITAX.',4)], ('6375',21.4), (.45,.5,1.0,1.1), .14),
 ("That's the state tax. About fifteen dollars.", [("THE STATE TAX.",4),('ABOUT $15 EACH.',6)], ('6340',23.6), (.5,.55,1.0,1.1), .14),
 ("Copycat sites can charge double.", [('COPYCATS CAN',4),('CHARGE DOUBLE.',4)], ('6359',.2), (.5,.5,1.0,1.12), .14),
 ("The real one ends in dot gob, dot M X.", [('THE REAL ONE:',3),('VISITAX.GOB.MX',6)], ('6341.jpg',0), (.5,.45,1.0,1.1), .2),
 ("Save the QR code. One per person.", [('SAVE THE QR.',5),('1 PER PERSON.',4)], ('6272.jpg',0), (.45,.5,1.0,1.1), .16),
 ("Send this to whoever booked the trip.", [('SEND THIS TO',3),('WHOEVER',2),('BOOKED THE TRIP.',3)], ('IMG_6072',4.6), (.55,.5,1.0,1.1), .15),
 ("You know a guy.", [], None, None, .1),
 ("Tap WhatsApp on my profile.", [], None, None, .5)]
