RESALTAR = r'IN TULUM|2 HOURS|SUNRISE|DRIVING YOU|UP TO 6|AND BACK|BEFORE'
FIX_EXTRA = [('ˈɛnɪmə','ˈænɪmə')]
P = 'IMG_6072'  # luces de noche, muy cerrado
R = [
 ("Partying in Tulum this weekend?", [('PARTYING|IN TULUM?',5)], ('IMG_6150',1.0), (.5,.6,1.0,1.1), .05),
 ("Your hotel's in Cancun. That's two hours away.", [('YOUR HOTEL IS',2),('IN CANCÚN.',2),('2 HOURS AWAY.',4)], ('IMG_6175',1.0,1.6), (.5,.55,1.0,1.18), .2),
 ("Saturday, Amnesia.", [('SAT, JAN 2|AMNESIA',2)], (P,.3), (.42,.55,1.7,1.85), .04),
 ("Monday, Anyma.", [('MON, JAN 4|ANYMA',2)], (P,3.2), (.62,.36,2.0,2.15), .04),
 ("Wednesday, Black Coffee.", [('WED, JAN 6|BLACK COFFEE',3)], (P,6.0), (.3,.6,1.9,2.05), .04),
 ("Friday, Adriatique.", [('FRI, JAN 8|ADRIATIQUE',2)], (P,9.0), (.55,.5,1.5,1.65), .04),
 ("Saturday, Day Zero.", [('SAT, JAN 9|DAY ZERO',3)], (P,4.5), (.35,.45,2.1,2.25), .04),
 ("Sunday, Adam Port.", [('SUN, JAN 10|ADAM PORT',3)], (P,7.2), (.6,.55,1.7,1.85), .2),
 ("You get there at night.", [('YOU GET THERE',3),('AT NIGHT.',2)], ('IMG_6177',1.0), (.5,.55,1.05,1.15), .05),
 ("You could walk out at sunrise.", [('YOU COULD',2),('WALK OUT',2),('AT SUNRISE.',2)], ('IMG_5791',.5), (.35,.5,1.0,1.12), .15),
 ("So who's driving you back?", [('SO WHO IS',2),('DRIVING YOU BACK?',3)], ('IMG_5791',15.0,1.5), (.4,.5,1.15,1.3), .22),
 ("One car, up to six of you.", [('ONE CAR.',2),('UP TO 6 OF YOU.',5)], ('IMG_5793',.3), (.5,.6,1.0,1.1), .05),
 ("Your hotel, to Tulum, and back.", [('YOUR HOTEL',2),('TO TULUM',2),('AND BACK.',2)], ('IMG_5793',4.0), (.5,.65,1.2,1.32), .2),
 ("Book the ride home before you buy the drinks.", [('BOOK THE',2),('RIDE HOME',2),('BEFORE THE DRINKS.',5)], ('IMG_6150',7.0), (.5,.6,1.1,1.25), .18),
 ("You know a guy.", [], None, None, .1),
 ("Tap WhatsApp on my profile.", [], None, None, .7)]
