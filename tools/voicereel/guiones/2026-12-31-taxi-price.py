# How much is ___, really? · taxi en Cancún. Datos leídos el 31 dic 2026:
# Sin taxímetro en casi todos, precio que se acuerda antes de subir: Por Esto (24 dic) y Cancun Sun (13 nov; piloto de taxímetros, 3,000 taxis para marzo 2027)
# A turistas les piden 30 a 40 USD por 5 minutos en la Zona Hotelera: Cancun Sun (13 nov)
# Autobús nuevo MOBI: 18 pesos (~0.90 USD), tarjeta o app, sin efectivo: Noticaribe (24 nov) y howisthesargassum.com. El normal: 12 pesos en efectivo
# R-1: última salida de la Zona Hotelera 1 AM; los normales siguen con menos frecuencia (howisthesargassum.com, 30 dic)
RESALTAR = r'REALLY|METER|AGREE ON|\$|IN PESOS|PER PERSON|A BUS|90 CENTS|TAP YOUR|1 AM|COMING WITH'
FIX_EXTRA = [('wˈʌn ɐ ˈɛm','wˈʌn ˌeɪ ˈɛm')]  # 1 AM
# IMG_6235.jpg en la carpeta de clips = copia con los letreros del centro comercial difuminados
CAJAS = {'6198': [[(0,292,1005,376,1068),(16,292,1005,376,1068)], [(0,265,725,375,845),(16,265,725,375,845)]]}
R = [
 ("How much is a taxi in Cancun, really?", [('HOW MUCH IS',3),('A TAXI IN CANCÚN',4),('REALLY?',2)], ('6198',5.2), (.3,.55,1.15,1.28), .1),
 ("Most cabs still don't have a meter.", [('MOST CABS STILL',4),("DON'T HAVE",2),('A METER.',2)], ('IMG_5791',20.0,1.5), (.4,.5,1.0,1.12), .14),
 ("So the price is whatever you agree on.", [('SO THE PRICE IS',4),('WHATEVER YOU',3),('AGREE ON.',3)], ('IMG_5793',1.6), (.5,.6,1.0,1.1), .14),
 ("Some visitors get quoted thirty, forty dollars.", [('SOME VISITORS',3),('GET QUOTED',2),('$30, $40',5)], ('IMG_6253',41.0), (.5,.5,1.0,1.1), .05),
 ("For a five minute ride.", [('FOR A',1),('5-MINUTE RIDE.',4)], ('IMG_6175',9.0,1.6), (.5,.5,1.0,1.1), .18),
 ("Ask before you get in. How much, in pesos?", [('ASK BEFORE',2),('YOU GET IN.',3),('HOW MUCH,',2),('IN PESOS?',3)], ('6271.jpg',0), (.33,.62,1.0,1.14), .12),
 ("Is that per car, or per person?", [('IS THAT',3),('PER CAR',2),('OR PER PERSON?',4)], ('IMG_6253',16.0), (.5,.5,1.0,1.1), .16),
 ("In the Hotel Zone, there's also a bus.", [('IN THE',1),('HOTEL ZONE',3),("THERE'S ALSO A BUS.",4)], ('IMG_6235.jpg',0), (.5,.5,1.0,1.1), .06),
 ("About ninety cents. On the new ones, tap your card.", [('ABOUT 90 CENTS.',5),('ON THE NEW ONES',4),('TAP YOUR CARD.',3)], ('IMG_6235.jpg',0), (.655,.66,1.2,1.5), .16),
 ("After one A M, they thin out. Have a plan.", [('AFTER 1 AM',4),('THEY THIN OUT.',3),('HAVE A PLAN.',4)], ('IMG_6150',2.0), (.5,.55,1.0,1.12), .16),
 ("Send this to whoever's coming with you.", [('SEND THIS TO',3),("WHOEVER'S",2),('COMING WITH YOU.',3)], ('6353.jpg',0), (.5,.72,1.1,1.25), .15),
 ("You know a guy.", [], None, None, .1),
 ("Tap WhatsApp on my profile.", [], None, None, .7)]
