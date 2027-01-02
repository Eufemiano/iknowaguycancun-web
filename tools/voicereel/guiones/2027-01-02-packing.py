# Cancún Report · qué no empacar. Datos leídos el 2 ene 2027:
# Departamento de Estado de EE. UU. (travel.state.gov, página de México): "It is illegal to bring e-cigarettes and vaping liquids into Mexico" (aduana puede decomisar; demoras, multas o cargos);
#   "pseudoephedrine (found in Sudafed) is illegal in Mexico"; "Importing drugs, including medical marijuana, is illegal"
# 2 laptops y 2 tabletas por persona sin impuesto (antes 1): UnoTV (15 dic), Cancun Sun (13 dic), Travel Off Path (26 nov, regla 3.2.3)
# No decir montos de multas ni cárcel: las fuentes no coinciden para el turista. No recomendar medicinas.
RESALTAR = r'CANCÚN\?|^3 THINGS|VAPE|ILLEGAL|SUDAFED|WEED|MEDICAL|2 EACH|WHOEVER'
FIX_EXTRA = [('sˈuːdeɪft','sˈuːdəfˌɛd')]
CAJAS = {
 '6337': [[(1.05,0,590,30,680),(1.5,0,585,62,685),(2.0,0,565,72,690),(2.4,0,560,90,700)],
          [(.9,395,345,470,415),(1.5,400,350,465,415),(2.0,490,285,570,375),(2.4,490,285,590,385)]],
 '6374': [[(.2,505,520,725,915),(1.0,515,530,725,910),(1.9,545,505,725,890),(2.3,560,500,725,890)],
          [(.2,400,585,485,665),(1.0,440,600,515,690),(1.9,450,620,540,715),(2.3,455,625,540,715)]]}
R = [
 ("Packing for Cancun?", [('PACKING FOR|CANCÚN?',4)], ('6337',.95,.6), (.3,.1,1.2,1.28), .05),
 ("Three things stay home.", [('3 THINGS',2),('STAY HOME.',2)], ('6274.jpg',0), (.16,.5,1.85,2.0), .18),
 ("One. Your vape.", [('1|YOUR VAPE.',4)], ('6374',.3), (.4,.45,1.08,1.16), .16),
 ("It's illegal to bring in. Customs can take it.", [("IT'S ILLEGAL",3),('TO BRING IN.',3),('CUSTOMS CAN',3),('TAKE IT.',2)], ('6333',7.2), (.5,.5,1.0,1.08), .18),
 ("Two. Sudafed. Yes, the cold medicine.", [('2|SUDAFED.',4),('YES, THE',1),('COLD MEDICINE.',3)], ('6352.jpg',0), (.36,.62,1.0,1.14), .16),
 ("What's in it is illegal in Mexico.", [("WHAT'S IN IT",2),('IS ILLEGAL',3),('IN MEXICO.',2)], ('IMG_6082',13.2), (.5,.5,1.0,1.08), .18),
 ("Three. Weed. Even medical.", [('3|WEED.',4),('EVEN MEDICAL.',4)], ('IMG_6276',13.3), (.5,.45,1.0,1.1), .18),
 ("Good news? Laptops. You get two each.", [('GOOD NEWS?',2),('LAPTOPS.',2),('YOU GET',1),('2 EACH.',2)], ('IMG_6286',3.0), (.45,.5,1.0,1.08), .14),
 ("It used to be one.", [('IT USED TO',2),('BE ONE.',2)], ('6343.jpg',0), (.45,.5,1.0,1.1), .18),
 ("Send this to whoever's packing right now.", [('SEND THIS TO',3),("WHOEVER'S",2),('PACKING NOW.',4)], ('6332',2.2), (.55,.5,1.1,1.2), .15),
 ("You know a guy.", [], None, None, .1),
 ("Tap WhatsApp on my profile.", [], None, None, .5)]
