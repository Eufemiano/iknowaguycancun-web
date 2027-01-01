# Locals know · ferry a Isla Mujeres. Datos leídos el 1 ene 2027:
# Ultramar adulto 399 pesos por viaje (~20 USD) y 798 redondo desde Puerto Juárez, Playa Tortugas y Playa Caracol; antes 290 (~14.5 USD); subió el 26 nov 2026:
#   ultramarferry.com/fares, Poder Quintana Roo, Digital News QR (26 nov), Sal! Revista (23 nov)
# Último regreso: a la Zona Hotelera 6:45 PM en ultramarferry.com (otras páginas dicen 6:30 o 7:00); a Puerto Juárez, medianoche (todas coinciden)
# Carrito de golf: 70 USD por el día del 16 dic al 15 ene (Prisma); rango 65 a 100 USD (mrplayas.com, dic 2026)
# Viento: rachas de 30 a 50 km/h del 2 al 4 ene (SMN vía Quinta Fuerza, 31 dic)
RESALTAR = r'ISLA MUJERES|MORE|\$|EACH WAY|LOCALS|6:30|MIDNIGHT|SAME TICKET|RUNNING|COMING WITH'
FIX_EXTRA = [('ˈaɪlə mjˈuːdʒɚz','ˈiːslə muːhˈɛɹɛs'), ('dʒjˈuːɚɹˌɛz','hwˈɑːɹɛz')]
CAJAS = {'IMG_6289': [[(0,0,920,152,1025),(16,0,920,152,1025)], [(0,395,890,500,938),(16,395,890,500,938)]]}
R = [
 ("Going to Isla Mujeres this week?", [('GOING TO',2),('ISLA MUJERES',4),('THIS WEEK?',2)], ('IMG_5822',1.0), (.5,.38,1.3,1.42), .08),
 ("The ferry costs more now.", [('THE FERRY',2),('COSTS MORE NOW.',4)], ('IMG_6289',0.4), (.75,.75,1.12,1.22), .14),
 ("About twenty dollars each way. It was fifteen.", [('ABOUT $20',4),('EACH WAY.',2),('IT WAS $15.',3)], ('6351',3.0), (.5,.6,1.0,1.1), .14),
 ("Forty, round trip, per person.", [("$40",2),('ROUND TRIP,',2),('PER PERSON.',3)], ('IMG_5822',8.0), (.6,.4,1.45,1.55), .2),
 ("Here's what locals know.", [("HERE'S WHAT",2),('LOCALS KNOW.',3)], ('IMG_6289',10.5), (.35,.85,1.25,1.35), .1),
 ("Boats back to the Hotel Zone stop around six thirty.", [('BOATS BACK TO',3),('THE HOTEL ZONE',4),('STOP AROUND',2),('6:30 PM.',3)], ('IMG_6177',1.0), (.5,.6,1.0,1.1), .14),
 ("From Puerto Juarez, they run till midnight.", [('FROM PUERTO JUÁREZ',5),('THEY RUN',2),('TILL MIDNIGHT.',4)], ('IMG_6177',8.0), (.5,.6,1.35,1.55), .16),
 ("Same ticket price. More beach.", [('SAME TICKET PRICE.',4),('MORE BEACH.',3)], ('6351',9.5), (.6,.6,1.0,1.08), .16),
 ("Golf cart on the island? Around seventy a day.", [('GOLF CART ON',3),('THE ISLAND?',3),('AROUND $70 A DAY.',5)], ('IMG_5822',5.0), (.35,.45,1.2,1.3), .16),
 ("Windy day? Ask if the boats are running.", [('WINDY DAY?',3),('ASK IF THE BOATS',3),('ARE RUNNING.',3)], ('IMG_6289',6.0), (.5,.55,1.0,1.1), .16),
 ("Send this to whoever's coming with you.", [('SEND THIS TO',3),("WHOEVER'S",2),('COMING WITH YOU.',3)], ('6351',12.3), (.5,.6,1.0,1.08), .15),
 ("You know a guy.", [], None, None, .1),
 ("Tap WhatsApp on my profile.", [], None, None, .7)]
