# Cancún Report · clima 1–7 ene. Datos leídos el 31 dic 2026:
# AccuWeather: 55% o más de lluvia 5 de 7 días (sáb 2, lun 4, mar 5, mié 6, jue 7) · vie 1: 1%, 77 °F · dom 3: 1%, 81 °F, mayormente soleado
# Meteored: vie 1 y dom 3 sin lluvia, 77 y 81 °F, dom viento hasta 24 mph · mar 5: 80%, 2.2 mm (0.09 in) · Weather25 mar 5: 2.3 mm · weather.com mar 5: 55%, el más alto hasta el 8
RESALTAR = r'FIRST WEEK|5 DAYS|CLOSER|DRY|SUN \+|FLAG|WETTEST|0\.1|CENOTE|HOODIE|COMING WITH'
FIX_EXTRA = [('sˈɛnoʊt','sɪnˈoʊɾi')]  # cenote
CAJAS = {}
R = [
 ("Rain in Cancun, the first week of January?", [('RAIN IN CANCÚN',3),('FIRST WEEK|OF JANUARY?',4)], ('IMG_6082',26.6), (.5,.45,1.0,1.08), .05),
 ("Some apps show rain five days out of seven.", [('SOME APPS',2),('SHOW RAIN',2),('5 DAYS OUT OF 7.',5)], ('IMG_6075',12.2), (.5,.4,1.05,1.16), .16),
 ("Look closer.", [('LOOK CLOSER.',2)], ('IMG_6286',.6), (.45,.5,1.0,1.08), .16),
 ("Friday looks dry. Seventy-seven.", [('FRI, JAN 1|LOOKS DRY',3),('FRI, JAN 1|DRY, 77°F',3)], ('IMG_6276',10.2), (.6,.45,1.0,1.1), .14),
 ("Sunday looks like beach day. Sun, and eighty-one.", [('SUN, JAN 3|BEACH DAY',6),('SUN, JAN 3|SUN + 81°F',4)], ('IMG_6171-vertical',.8), (.5,.5,1.0,1.12), .1),
 ("It'll be breezy, so check the flag first.", [('BREEZY, SO',4),('CHECK THE FLAG.',4)], ('IMG_6082',24.7,.65), (.45,.56,1.35,1.5), .18),
 ("Tuesday looks like the wettest.", [('TUE, JAN 5|THE WETTEST',5)], ('6358',17.2), (.5,.45,1.0,1.1), .05),
 ("About a tenth of an inch.", [('ABOUT 0.1 INCH.',5)], ('6355.jpg',0), (.42,.6,1.0,1.14), .2),
 ("Save the cenote for Tuesday. You'll get wet anyway.", [('SAVE THE',2),('CENOTE',1),('FOR TUESDAY.',2),("YOU'LL GET",2),('WET ANYWAY.',2)], ('6347.jpg',0), (.72,.5,1.22,1.36), .16),
 ("Some nights drop to the sixties. Pack one hoodie.", [('SOME NIGHTS',2),('DROP TO THE 60s.',4),('PACK 1 HOODIE.',3)], ('6273.jpg',0), (.2,.6,1.7,1.85), .16),
 ("Send this to whoever's coming with you.", [('SEND THIS TO',3),("WHOEVER'S",2),('COMING WITH YOU.',3)], ('IMG_6171-vertical',8.6), (.5,.55,1.0,1.1), .15),
 ("You know a guy.", [], None, None, .1),
 ("Tap WhatsApp on my profile.", [], None, None, .7)]
