# Cancún Report · regreso a casa 2–3 ene. Datos leídos el 30 dic 2026:
# 690 vuelos en un día en Cancún (El Congresista, publicado 3 ene 2026) · 3 h antes en internacional (El Heraldo de Quintana Roo, 18 dic)
# Zona Hotelera 30–45 min y Tulum 4.5–5 h antes del vuelo (Sal! Revista, ago 2026). Los 30 min de maletas son margen nuestro.
RESALTAR = r'THIS WEEKEND|690|BACKWARDS|\d|ROOM|FLYING WITH'
FIX_EXTRA = []
CAJAS = {
 'IMG_6114': [[(0,0,612,720,692),(4.6,0,612,720,692)]],
 'IMG_6285': [[(3.6,544,596,625,630),(4.2,544,596,634,632),(4.8,515,586,617,626),(5.4,460,552,580,604),(6.0,395,514,532,572),(6.3,361,494,512,556),(6.6,316,474,478,540),(6.9,254,448,429,520),(7.2,171,421,358,500)]],
 'IMG_6109': [[(19,505,660,570,694),(24,500,656,570,692)]],
 'IMG_6112': [[(17,445,935,490,990),(19,420,935,465,995),(21,410,965,460,1015),(22,405,965,460,1020)]],
 '6198': [[(0,250,1015,410,1120),(16,250,1015,410,1120)], [(0,265,725,375,845),(16,265,725,375,845)]]}
R = [
 ("Flying home from Cancun this weekend?", [('FLYING HOME',2),('FROM CANCÚN',2),('THIS WEEKEND?',2)], ('IMG_6114',.2), (.5,.56,1.0,1.1), .05),
 ("So is everybody else.", [('SO IS',2),('EVERYBODY ELSE.',3)], ('IMG_6113',.6), (.44,.315,1.75,1.85), .16),
 ("Same weekend last year: six hundred ninety flights in one day.", [('SAME WEEKEND',2),('LAST YEAR:',2),('690 FLIGHTS',5),('IN ONE DAY.',3)], ('IMG_6285',3.7), (.59,.38,1.35,1.38), .18),
 ("So count backwards.", [('SO COUNT',2),('BACKWARDS.',2)], ('IMG_6109',20.0), (.5,.55,1.0,1.08), .12),
 ("Say you fly at three PM.", [('SAY YOU FLY',3),('AT 3 PM.',3)], ('IMG_6113',3.4), (.62,.315,1.75,1.85), .1),
 ("Be at the airport by noon.", [('AT THE AIRPORT',4),('BY 12 NOON.',2)], ('IMG_6114',2.3), (.6,.58,1.25,1.35), .1),
 ("Leave the Hotel Zone by eleven.", [('LEAVE THE',2),('HOTEL ZONE',2),('BY 11 AM.',3)], ('6198',7.7), (.4,.5,1.0,1.1), .1),
 ("Bags in the lobby at ten thirty.", [('BAGS IN',2),('THE LOBBY',2),('AT 10:30.',3)], ('6272.jpg',0), (.45,.5,1.0,1.1), .16),
 ("Staying in Tulum? Leave by ten.", [('STAYING IN',2),('TULUM?',2),('LEAVE BY 10 AM.',3)], ('6351',11.0), (.6,.6,1.0,1.1), .16),
 ("And check your flight before you leave the room.", [('CHECK YOUR',3),('FLIGHT BEFORE',2),('YOU LEAVE',2),('THE ROOM.',2)], ('IMG_6112',18.4), (.45,.55,1.0,1.08), .18),
 ("Send this to whoever's flying with you.", [('SEND THIS TO',3),("WHOEVER'S",2),('FLYING WITH YOU.',3)], ('IMG_5822',5.0), (.5,.4,1.0,1.1), .15),
 ("You know a guy.", [], None, None, .1),
 ("Tap WhatsApp on my profile.", [], None, None, .7)]
