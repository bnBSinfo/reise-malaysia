import json, math, sys, os
S = sys.argv[1]  # scratch dir with geo/ and credits.json
HERE = os.path.dirname(os.path.abspath(__file__))
B = dict(x0=99.5, x1=104.9, y0=1.15, y1=6.95); K = 100
P = lambda lo, la: ((lo - B['x0']) * K, (B['y1'] - la) * K)

# --- land from TopoJSON (world-atlas 10m)
t = json.load(open(f'{S}/geo/c10.json'))
sc, tr = t['transform']['scale'], t['transform']['translate']
arcs = []
for a in t['arcs']:
    x = y = 0; out = []
    for dx, dy in a:
        x += dx; y += dy; out.append((x * sc[0] + tr[0], y * sc[1] + tr[1]))
    arcs.append(out)
def ring(ids):
    pts = []
    for i in ids:
        a = arcs[i] if i >= 0 else arcs[~i][::-1]
        pts += a[1:] if pts else a
    return pts
paths = []
for g in t['objects']['countries']['geometries']:
    if g.get('id') not in ('458', '764', '702', '360'): continue
    polys = g['arcs'] if g['type'] == 'MultiPolygon' else [g['arcs']]
    for poly in polys:
        for r in poly:
            pts = ring(r)
            if not any(99 < lo < 105.5 and 0.5 < la < 7.5 for lo, la in pts): continue
            pp = [P(lo, la) for lo, la in pts]; keep = [pp[0]]
            for p in pp[1:]:
                if math.dist(p, keep[-1]) > 0.7: keep.append(p)
            if len(keep) < 4: continue
            paths.append('M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in keep) + 'Z')

def route(v):
    r = json.load(open(f'{S}/geo/route-{v}.json'))['routes'][0]
    c = r['geometry']['coordinates']; keep = [c[0]]
    for p in c[1:]:
        if math.dist(p, keep[-1]) > 0.006: keep.append(p)
    keep.append(c[-1])
    return [[round(a, 4), round(b, 4)] for a, b in keep], [(l['distance'] / 1000, l['duration'] / 3600) for l in r['legs']]

R1, L1 = route('v1'); R2, L2 = route('v2')

def leg(label, kmh, note='', pz=()):
    return dict(label=label, km=round(kmh[0]), h=round(kmh[1], 2), note=note, pause=[x for k in pz for x in PZ[k]])

# --- places
PL = {
 'klia': dict(name='Flughafen KLIA', short='Flughafen', lat=2.7417, lon=101.7016, ly=18,
  text='Ankunftsnacht direkt am Flughafen Kuala Lumpur (KLIA): ausschlafen nach dem Langstreckenflug und am nächsten Morgen ausgeruht den Mietwagen übernehmen.',
  hi=['Mietwagen erst am 11. August übernehmen – nach dem Flug nicht gleich im Dunkeln fahren', 'Hotels direkt am Terminal oder mit Shuttle', 'SIM-Karte und Bargeld (Ringgit) schon in der Ankunftshalle besorgen', 'Touch-’n-Go-Karte für die Autobahnmaut kaufen'],
  tip='Malaysia fährt links. Die Mautstellen auf den Autobahnen akzeptieren eine Touch-’n-Go-Karte; viele Mietwagenfirmen geben eine mit – bei der Übernahme nachfragen.',
  img=[dict(f='klia', alt='Ankunftshalle, Flughafen KLIA Terminal 1')]),
 'ipoh': dict(name='Ipoh', short='Ipoh', lat=4.5975, lon=101.0901, lx=-17, la='end',
  text='Start der Rundreise: Die Stadt im Kinta-Tal ist umgeben von Kalksteinfelsen, in deren Höhlen chinesische Tempel liegen. Gute erste Etappe, um sich an den Mietwagen und den Linksverkehr zu gewöhnen.',
  hi=['Kek Lok Tong – Höhlentempel mit Durchgang zu einem Garten mit See vor der Felswand', 'Sam Poh Tong – ältester Höhlentempel der Gegend, mit Schildkrötenteich', 'Altstadt mit Concubine Lane und Wandbildern', 'Ipoh White Coffee und Bean Sprout Chicken probieren'],
  tip='Höhlentempel am besten vormittags besuchen, bevor es heiß wird; Schultern und Knie bedecken.',
  img=[dict(f='ipoh-keklok', alt='Kek Lok Tong (Kek Lok Dong), Ipoh'), dict(f='ipoh-sampoh', alt='Sam Poh Tong, Ipoh')]),
 'cameron': dict(name='Cameron Highlands', short='Cameron Highlands', lat=4.4721, lon=101.3801,
  text='Auffahrt ins Hochland auf rund 1.500 m: Teeplantagen an steilen Hängen, Erdbeerfarmen, Nebelwald und spürbar kühlere Luft.',
  hi=['BOH-Teeplantage Sungai Palas mit Teestube über den Feldern', 'Mossy Forest – Nebelwald auf Holzstegen', 'Erdbeerfarmen und Märkte in Brinchang', 'Kühle Abende in Tanah Rata'],
  tip='Kurvige Bergstraße – bei Reisekrankheit Pausen einplanen. Abends eine Jacke einpacken.',
  img=[dict(f='cameron', alt='BOH-Teeplantage, Cameron Highlands')]),
 'taman': dict(name='Taman Negara', short='Taman Negara', lat=4.3851, lon=102.4004,
  text='Einer der ältesten tropischen Regenwälder der Welt. Unterkünfte in Kuala Tahan am Fluss Tembeling; von dort geht es zu Fuß oder per Boot in den Nationalpark.',
  hi=['Canopy Walkway – Hängebrücken in den Baumkronen', 'Bootsfahrt auf dem Sungai Tembeling, Stromschnellen-Tour', 'Aufstieg zum Aussichtspunkt Bukit Teresek', 'Geführte Nachtwanderung zur Tierbeobachtung'],
  tip='Lange, leichte Kleidung und Blutegelsocken gegen Egel; Mückenschutz. Parkeintritt und Kamera-Gebühr am Schalter in Kuala Tahan.',
  img=[dict(f='taman-canopy', alt='Canopy Walkway, Taman Negara'), dict(f='taman-river', alt='Sungai Tembeling, Taman Negara')]),
 'cherating': dict(name='Cherating', short='Cherating', lat=4.1268, lon=103.3928,
  text='Entspanntes Küstendorf am Südchinesischen Meer: langer Sandstrand, der Cherating River mit Mangroven und ein ruhiger Ausgleich vor der Insel.',
  hi=['Abendliche Bootstour auf dem Cherating River zu Glühwürmchen in den Mangroven', 'Strandzeit und Baden an der Bucht', 'Schildkröten-Schutzstation am Chendor-Strand (Öffnungszeiten vorher prüfen)', 'Fischerdorf-Atmosphäre und Seafood am Abend'],
  tip='Glühwürmchen-Touren starten nach Sonnenuntergang und sind in dunklen, mondarmen Nächten am schönsten.',
  img=[dict(f='cherating', alt='Strand von Cherating'), dict(f='turtle-a', alt='Meeresschildkröte in der Schutzstation bei Cherating'), dict(f='turtle-b', alt='Junge Schildkröten in der Schutzstation bei Cherating'), dict(f='mangrove', alt='Mangroven-Steg (Beispielfoto aus Kuala Selangor – so sieht es auch am Cherating River aus)'), dict(f='hornbill', alt='Nashornvogel in Cherating'), dict(f='cherating-sunset', alt='Cherating nach Sonnenuntergang')]),
 'mersing': dict(name='Tanjung Gemok (Endau)', short='Tanjung Gemok', lat=2.6582, lon=103.6228,
  text='Fährhafen für Tioman an der Mündung des Endau-Flusses, rund 40 km nördlich von Mersing. Die Fähren hängen hier weniger von den Gezeiten ab als in Mersing; gleich über der Brücke liegt das Fischerstädtchen Endau.',
  hi=['Fährtickets vorab online buchen, am Terminal 60–90 min vor Abfahrt sein', 'Seafood in Endau, gleich über der Brücke', 'Mietwagen für die Inseltage am Terminal abstellen', 'Mersing liegt ca. 35 min südlich'],
  tip='Die Fahrpläne richten sich nach den Gezeiten und erscheinen oft erst wenige Wochen vorher – Abfahrtszeit kurz vor der Reise prüfen. Bargeld (Ringgit) für Parkplatz und Marinepark-Gebühr mitnehmen.',
  img=[dict(f='gemok', alt='Wahrzeichen am Dataran Tanjung Gemok'), dict(f='endaubridge', alt='Brücke über den Endau-Fluss'), dict(f='endau', alt='Fischerhafen Endau')]),
 'tioman': dict(name='Tioman – ABC-Bucht', short='Tioman (ABC)', lat=2.8270, lon=104.1580, lx=-17, la='end',
  text='Fester Inselaufenthalt an der Air-Batang-Bucht („ABC“): kleine Chalets am Wasser, Korallenriffe direkt vor dem Steg, Dschungel im Rücken und keine Autostraße.',
  hi=['Schnorcheln am Hausriff und an Renggis Island', 'Wanderung über den Küstenpfad zur Monkey Beach', 'Bootsausflug zu Badebuchten und Wasserfall', 'Sonnenuntergang am ABC-Jetty'],
  tip='Fähre bis Haltestelle „ABC/Air Batang“ buchen, nicht Tekek. Bargeld mitnehmen – auf der Insel gibt es kaum Geldautomaten.',
  img=[dict(f='tioman-abc', alt='Blick vom Air-Batang-Steg, Tioman'), dict(f='tioman', alt='Küste von Tioman')]),
 'batu': dict(name='Batu Caves', short='Batu Caves', lat=3.2379, lon=101.6840, lx=-17, la='end', ly=-6,
  text='Hindu-Heiligtum am Nordrand von Kuala Lumpur: 272 farbige Stufen führen zur großen Tempelhöhle, davor die goldene Murugan-Statue.',
  hi=['272 bunte Stufen hinauf zur Tempelhöhle', 'Goldene Murugan-Statue am Fuß der Treppe', 'Ramayana-Höhle mit farbigen Figuren', 'Früh morgens kommen, solange es kühl und leer ist'],
  tip='Langhaar-Affen auf der Treppe: kein Essen offen tragen. Knie bedecken (Tücher gibt es vor Ort).',
  img=[dict(f='batu', alt='Treppe und Statue, Batu Caves')]),
 'kl': dict(name='Kuala Lumpur', short='Kuala Lumpur', lat=3.1579, lon=101.7117, ly=16,
  text='Stadtabschluss in der Hauptstadt: Skyline mit den Petronas Towers, Parks mitten in der Stadt, Märkte und Garküchen – und am 27. August zurück zum Flughafen.',
  hi=['Petronas Towers mit Skybridge und KLCC Park (Wasserspielplatz)', 'Aquaria KLCC – Aquarium mit Unterwassertunnel', 'KL Forest Eco Park – Hängebrücken mitten in der Stadt', 'Jalan Alor und Central Market zum Essen und Bummeln'],
  tip='Zum Abflug KLIA etwa 66 km und gut 1 h Fahrzeit (ohne Stau) einplanen, dazu die Mietwagenrückgabe.',
  img=[dict(f='kl', alt='Petronas Towers bei Nacht, Kuala Lumpur')]),
}

BK = 'https://www.booking.com/hotel/my/'
def o(name, slug, score, n, total, nights, info): return dict(name=name, url=BK + slug + '.de.html', score=score, n=n, total=total, nights=nights, pn=round(total / nights), info=info)
STAY = {
 'ipoh': dict(status='offen', opts=[
   o('Sunway Onsen Signature Suites', 'ipoh-sunway-onsen-3mins-walk-to-lost-world-themepark-6-11pax-2parking-ulu-kinta', '8,5', '1.294', 142, 2, '2 Schlafzimmer, 76 m², 2 Bäder, direkt am Freizeitpark Lost World of Tambun'),
   o('Stallionz Premium Suites', 'the-stallionz-premium-suites-at-ipoh-by-byon', '8,8', '342', 88, 2, 'Suite mit 2 Schlafzimmern, 60 m²'),
   o('Artworks Hotel', 'artworks-ipoh', '7,9', '602', 193, 2, '2 Hotelzimmer mit Frühstück')]),
 'klia': dict(status='gebucht', name='Holiday Inn (10.–11. Aug.)', paid='Bereits bezahlt: 144,28 €', opts=[]),
 'taman': dict(status='gebucht', name='Mutiara Taman Negara (13.–16. Aug.)', pay='Noch im Hotel zu bezahlen: 621 €', opts=[
   o('Kirana Guestroom', 'kirana-guestroom', '8,5', '111', 178, 3, '2 Doppelzimmer mit eigenem Bad'),
   o("D'pinggir Guest Room", 'di-39-pinggir-guest-house', '8,5', '360', 200, 3, '2 Zimmer mit Queensize-Bett'),
   o('Xcape Resort', 'xcape-resort-taman-negara', '7,0', '314', 315, 3, '1 Familienzimmer mit Frühstück')]),
 'cherating': dict(status='offen', opts=[
   o('Tanjung Inn', 'tanjung-inn-kuantan', '7,9', '299', 183, 2, '2 Zimmer, nah am Strand'),
   o('The Nest', 'the-nest-balok', '8,4', '9', 100, 2, '2 Doppelzimmer'),
   o('Royale Chulan Cherating Chalet', 'royale-chulan-cherating-chalet', '8,2', '1.125', 323, 2, '2 Chalets mit Frühstück, Strandresort (über Budget)')]),
 'tioman': dict(status='gebucht', pay='Noch zu bezahlen: 840 €', opts=[]),
 'batu': dict(status='offen', note='Alternative: gleich 4 Nächte in Kuala Lumpur bleiben – Batu Caves liegt nur 14 km entfernt.', opts=[
   o('Modern Escape Urban 360', 'modern-escape-urban-360-by-luvit-stay', '9,2', '17', 103, 1, '2 Schlafzimmer, 90 m², 2 km zu den Höhlen'),
   o('Veloura Luxury Stay', 'veloura-luxury-stay', '9,7', '10', 74, 1, '3 Schlafzimmer, 1,8 km zu den Höhlen')]),
 'kl': dict(status='offen', opts=[
   o('Opus Residence KL', 'baecation-home-opus-residence', '9,1', '483', 295, 3, '2 Schlafzimmer mit Blick auf die Skyline'),
   o('Soho Suites KLCC', 'soho-suites-klcc-by-guesthouse-kuala-lumpur', '8,6', '720', 219, 3, '2 Schlafzimmer, 250 m vom Zentrum'),
   o('Oakwood Hotel & Residence', 'oakwoodhotelkualalumpur', '8,0', '2.093', 484, 3, 'Familien-Apartment mit Frühstück (über Budget)')]),
}
for k, v in STAY.items(): PL[k]['stay'] = v
PL['tioman']['logi'] = [
 dict(h='Fähre Tanjung Gemok → Air Batang (ABC)', items=[
  dict(t='Bluewater Express (Hauptbetreiber ab Tanjung Gemok), Ziel „Air Batang (ABC)“ wählen, nicht Tekek; Fahrzeit ca. 1,5–2,5 h'),
  dict(t='Buchen über Easybook – Abfahrtshafen Tanjung Gemok wählen', u='https://www.easybook.com/ferry/operator/blue-water-express'),
  dict(t='Alternativ BusOnlineTicket oder tiomanferry.com', u='https://tiomanferry.com'),
  dict(t='Meist 1–2 Abfahrten am Tag, vormittags bis früher Nachmittag; Fahrplan erscheint erst wenige Wochen vorher'),
  dict(t='60–90 min vor Abfahrt am Terminal sein: Bordkarte abholen, Marinepark-Gebühr zahlen'),
  dict(t='Fährterminal Tanjung Gemok in Google Maps', u='https://www.google.com/maps/search/?api=1&query=Jeti+Penumpang+Tanjung+Gemok')]),
 dict(h='Parkplatz für den Mietwagen (5 Tage)', items=[
  dict(t='Parkplätze direkt am Terminal und private Plätze in Gehweite, wer zuerst kommt', u='https://www.google.com/maps/search/?api=1&query=parking+Tanjung+Gemok+jetty'),
  dict(t='Ca. 10–15 RM/Tag offen, ca. 20 RM/Tag überdacht (ca. 50–100 RM für 5 Tage); Bargeld mitnehmen'),
  dict(t='Teils umzäunt und tagsüber beaufsichtigt, eine Bewachung rund um die Uhr ist nicht sicher – nichts im Auto lassen. Angaben laut Reiseportalen, vor Ort prüfen')])]
def z(name, f, text, lat, lon, d=''): return dict(name=name, f=f, text=text, lat=lat, lon=lon, d=d)
PZ = {
 'gopeng': [z('Gua Tempurung', 'tempurung', 'Große Tropfsteinhöhle bei Gopeng mit Holzstegen, geführte Touren von kurz bis abenteuerlich.', 4.415, 101.188, 'Ausfahrt Gopeng, ca. 10 min von der Autobahn'),
            z("Kellie's Castle", 'kellie', 'Unvollendetes Herrenhaus eines schottischen Pflanzers aus den 1910ern, mit Türmchen und Geheimgängen.', 4.474, 101.087, 'bei Batu Gajah, ca. 20 min vor Ipoh')],
 'highlands': [z('Cameron Highlands', 'cameron', 'Die Strecke führt mitten durch das Hochland über Tanah Rata: Mittagspause im Ort, Teeplantagen und Erdbeerfarmen am Weg, kühle Luft auf rund 1.500 m. Abstecher zur BOH-Teestube Sungai Palas mit Blick über die Felder möglich.', 4.4721, 101.3801, 'Tanah Rata liegt an der Strecke; BOH-Teestube ca. 40 min Umweg')],
 'lipis': [z('Kuala Lipis', 'lipis', 'Ehemalige Hauptstadt von Pahang mit Kolonialbauten und Ladenzeilen – gut für Mittagspause und Tanken.', 4.184, 102.048, 'direkt an der Strecke, etwa auf halbem Weg')],
 'kuantan': [z('Sultan-Ahmad-Shah-Moschee', 'kuantanmosque', 'Die Staatsmoschee mit blauen Kuppeln im Zentrum von Kuantan.', 3.807, 103.326, 'Kuantan, ca. 30 min vor Cherating'),
             z('Teluk Cempedak', 'cempedak', 'Stadtstrand von Kuantan mit Felsen, Promenade und Cafés – ideal zum Beine vertreten.', 3.812, 103.372, 'Kuantan, kleiner Abstecher')],
 'pekan': [z('Pekan – Königsstadt', 'pekan', 'Sitz des Sultans von Pahang; das Museum Sultan Abu Bakar zeigt Geschichte und Königsschätze.', 3.493, 103.390, 'direkt an der Küstenstraße')],
 'bentong': [z('Bentong', 'bentong', 'Kleinstadt am Fuß der Berge kurz vor KL, bekannt für Ingwer, Durian und Kopitiam-Frühstück.', 3.5225, 101.9100, 'Ausfahrt Bentong, ca. 10 min von der Autobahn')],
 'endau': [z('Endau', 'endau', 'Fischerhafen an der Flussmündung – kurze Pause mit Blick auf die Boote, Seafood-Lokale.', 2.653, 103.620, 'ca. 45 min vor Mersing')],
 'kluang': [z('Kluang – alter Bahnhof', 'kluang', 'Der historische Bahnhof ist bekannt für das Kluang Rail Coffee mit Kaya-Toast und Kopi.', 2.034, 103.318, 'direkt an der Strecke')],
 'ayer': [z('Ayer Hitam', 'ayerhitam', 'Rastort an der alten Hauptstraße, bekannt für Töpferläden und Imbissstände.', 1.917, 103.183, 'kurz vor der Autobahn Nord-Süd')],
}
EX = {
 'ipoh': [z('Lost World of Tambun', 'tambun', 'Wasser- und Freizeitpark mit heißen Quellen vor Kalksteinfelsen – direkt neben Sunway Onsen.', 4.6247, 101.1556)],
 'taman': [z('Schwimmende Restaurants', 'kualatahan', 'Einfache Lokale auf Flößen am Tembeling, gegenüber dem Parkeingang – mit Boot für ein paar Ringgit.', 4.383, 102.401)],
 'cherating': [z('Schildkröten-Schutzstation', 'turtle-b', 'Aufzuchtstation für Meeresschildkröten am Chendor-Strand: Eier werden ausgebrütet, Jungtiere aufgezogen und ins Meer entlassen. Öffnungszeiten vorher prüfen.', 4.139, 103.408, '~5 min'),
               z('Mangroven & Glühwürmchen', 'mangrove', 'Bootstour am Abend auf dem Cherating River durch die Mangroven zu den Glühwürmchen. Foto: Mangroven-Steg in Kuala Selangor (Beispiel).', 4.128, 103.392, 'Start am Fluss im Ort'),
               z('Gua Charas', 'charas', 'Höhlentempel in einem Kalksteinberg bei Panching, mit liegendem Buddha in der großen Halle.', 3.906, 103.149, '~45 min'),
               z('Teluk Cempedak', 'cempedak', 'Stadtstrand von Kuantan mit Felsen und Promenade.', 3.812, 103.372, '~40 min')],
 'tioman': [z('Monkey Beach', 'monkey', 'Ruhige Bucht nördlich von ABC, zu Fuß über den Dschungelpfad oder per Wassertaxi.', 2.846, 104.168),
            z('Asah-Wasserfall', 'asah', 'Wasserfall mit Badebecken im Süden der Insel, gut per Bootsausflug.', 2.648, 104.118),
            z('Juara Beach', '', 'Langer, ruhiger Sandstrand an der Ostseite – Tagesausflug per Allrad-Taxi über die Inselstraße.', 2.791, 104.205)],
 'kl': [z('Thean-Hou-Tempel', 'theanhou', 'Sechsstöckiger chinesischer Tempel mit roten Laternen und Blick über die Stadt.', 3.1219, 101.6866),
        z('KL Forest Eco Park', 'ecopark', 'Hängebrücken durch Regenwald mitten in der Stadt, unterhalb des KL Tower.', 3.1525, 101.7020),
        z('Merdeka-Platz', 'merdeka', 'Platz der Unabhängigkeit mit dem Sultan-Abdul-Samad-Gebäude.', 3.1478, 101.6934),
        z('Putrajaya', 'putra', 'Regierungsstadt mit rosa Putra-Moschee am See – passt auf dem Weg zum Flughafen.', 2.936, 101.692, 'Richtung KLIA')],
}
for k, v in EX.items(): PL[k]['ex'] = v

EX['klia'] = [z('Sepang International Circuit', 'sepang', 'Formel-1-Rennstrecke direkt neben dem Flughafen – Tribünen und Museum, an manchen Tagen Fahrten auf der Strecke.', 2.7606, 101.7381, '~15 min'),
              z('Strand Bagan Lalang', 'baganlalang', 'Ruhiger Strand an der Westküste mit Casuarina-Bäumen und Sonnenuntergang über der Straße von Malakka.', 2.6018, 101.7020, '~30 min'),
              z('Putrajaya & Putra-Moschee', 'putramosque', 'Rosa Moschee am See in der Regierungsstadt – Besuch mit Gewändern vom Eingang.', 2.9360, 101.6895, '~25 min')]
EX['ipoh'] += [z("Kellie's Castle", 'kellie', 'Unvollendete Villa eines schottischen Pflanzers mit Türmen und Geheimgängen.', 4.4735, 101.0866, '~25 min'),
               z('Gunung Lang', 'gununglang', 'Freizeitpark an einem See zwischen Kalksteinfelsen, kurze Bootsfahrt zum Park.', 4.6264, 101.0947, '~10 min'),
               z('Bahnhof & Altstadt', 'ipohstation', 'Kolonialer Bahnhof („Taj Mahal von Ipoh“), daneben Rathaus und Altstadtgassen.', 4.5970, 101.0727, 'Stadtmitte')]
EX['cameron'] = [z('BOH-Teeplantage Sungai Palas', 'bohtea', 'Teestube mit Terrasse über den Teefeldern, Fabrikbesichtigung.', 4.5165, 101.4116, '~25 min'),
                 z('Mossy Forest', 'mossy', 'Moosbedeckter Nebelwald am Gunung Brinchang mit Holzsteg.', 4.5240, 101.3830, '~40 min'),
                 z('Erdbeerfarm', 'strawberry', 'Erdbeeren selbst pflücken, dazu Erdbeer-Shakes und Scones.', 4.4950, 101.3920, '~10 min'),
                 z('Sam-Poh-Tempel Brinchang', 'brinchang', 'Bunter buddhistischer Tempel oberhalb von Brinchang.', 4.4880, 101.3860, '~10 min')]
EX['taman'] += [z('Dschungelpfad & Bukit Teresek', 'tnforest', 'Gut ausgebaute Holzstege durch den Regenwald, Aufstieg zum Aussichtspunkt Bukit Teresek.', 4.3900, 102.4060, 'ab Parkzentrale')]
EX['mersing'] = [z('Endau-Rompin-Nationalpark', 'endaurompin', 'Unberührter Tieflandregenwald mit Flüssen und Wasserfällen – eher Tagesausflug mit Führer.', 2.4400, 103.2500, '~1 h'),
                 z('Pantai Air Papan', 'airpapan', 'Langer, ruhiger Sandstrand nördlich von Mersing.', 2.5550, 103.8450, '~40 min'),
                 z('Mersing', 'mersing', 'Hafenstadt mit Fischmarkt, Moschee und Seafood-Lokalen am Fluss.', 2.4305, 103.8355, '~35 min')]
EX['tioman'] += [z('Salang', 'salang', 'Lebhafteres Dorf im Norden mit Schnorchelriff und Strandbars, per Wassertaxi.', 2.8790, 104.1530, '~20 min Boot')]
EX['batu'] = [z('Dark Cave', 'darkcave', 'Naturhöhle neben der Haupthöhle – geführte Touren zu Fledermäusen und Tropfsteinen.', 3.2380, 101.6840, 'vor Ort'),
              z('FRIM Kepong', 'frim', 'Waldforschungsinstitut mit Regenwald, Wanderwegen und Picknickplätzen.', 3.2350, 101.6340, '~20 min'),
              z('Kanching-Wasserfall', 'kanching', 'Wasserfall in mehreren Stufen im Wald nördlich von Batu Caves – Badestellen.', 3.2950, 101.6250, '~25 min')]
for k, v in EX.items(): PL[k]['ex'] = v
MORE = {'klia': [('putrain', 'Putra-Moschee, Kuppel innen')], 'ipoh': [('ipohhall', 'Altes Rathaus Ipoh bei Nacht')],
        'taman': [('tahan', 'Kuala Tahan mit schwimmenden Restaurants')],
        'mersing': [('mersingriver', 'Sungai Mersing mit Fischerbooten')],
        'batu': [('hanuman', 'Hanuman-Statue an den Batu Caves')]}
for k, v in MORE.items(): PL[k]['img'] = PL[k]['img'] + [dict(f=f, alt=a) for f, a in v]
for k, p in PL.items():
    fs = [i['f'] for i in p['img']]
    p['gal'] = p['img'] + [dict(f=e['f'], alt=e['name']) for e in p.get('ex', []) if e['f'] and e['f'] not in fs]

GM1 ='https://www.google.com/maps/dir/Flughafen+Kuala+Lumpur,+64000,+KLIA,+64000+Sepang,+Selangor,+Malaysia/Ipoh,+Perak,+Malaysia/Cameron+Highlands,+39000,+Pahang,+Malaysia/Taman+Negara+National+Park,+27000+Kuala+Tahan,+Pahang,+Malaysia/Tanjung+Gemok+Ferry+Terminal,+Rompin,+Pahang,+Malaysia/Batu-H%C3%B6hlen,+Gombak,+68100+Batu+Caves,+Selangor,+Malaysia/Flughafen+Kuala+Lumpur,+64000,+KLIA,+64000+Sepang,+Selangor,+Malaysia/'
GM2 = 'https://www.google.com/maps/dir/Flughafen+Kuala+Lumpur,+64000,+KLIA,+64000+Sepang,+Selangor,+Malaysia/Ipoh,+Perak,+Malaysia/Taman+Negara+National+Park,+27000+Kuala+Tahan,+Pahang,+Malaysia/Cherating,+26080+Balok,+Pahang,+Malaysia/Tanjung+Gemok+Ferry+Terminal,+Rompin,+Pahang,+Malaysia/Batu-H%C3%B6hlen,+Gombak,+68100+Batu+Caves,+Selangor,+Malaysia/Flughafen+Kuala+Lumpur,+64000,+KLIA,+64000+Sepang,+Selangor,+Malaysia/'
FERRY = 'Fähre Tanjung Gemok → ABC ca. 1,5–2,5 h'
def st(pid, dates, n, lg): return dict(PL[pid], id=pid, dates=dates, n=n, leg=lg)

PLANS = {
 'v2': dict(label='Hauptplan', sub='mit Cherating', gmaps=GM2, route=R2, km=round(sum(l[0] for l in L2)), via=['mersing'],
  stops=[st('klia', '10.–11. Aug.', 1, dict(label='Ankunft am Flughafen', km=0, h=0)),
         st('ipoh', '11.–13. Aug.', 2, leg('Flughafen KLIA → Ipoh', L2[0], pz=['gopeng'])),
         st('taman', '13.–16. Aug.', 3, leg('Ipoh → Taman Negara (über Tanah Rata)', (L2[1][0]+L2[2][0], L2[1][1]+L2[2][1]), pz=['highlands','lipis'])),
         st('cherating', '16.–18. Aug.', 2, leg('Taman Negara → Cherating', L2[3], pz=['kuantan'])),
         st('tioman', '18.–23. Aug.', 5, leg('Cherating → Tanjung Gemok', L2[4], '+ ' + FERRY + ' – ohne Pausen, direkt zur Fähre')),
         st('batu', '23.–24. Aug.', 1, leg('Tanjung Gemok → Batu Caves', L2[5], '(nach der Fähre zurück, über Kuantan)', pz=['pekan','bentong'])),
         st('kl', '24.–27. Aug.', 3, leg('Batu Caves → Kuala Lumpur', L2[6]))]),
 'v1': dict(label='Alternative', sub='mit Cameron Highlands', gmaps=GM1, route=R1, km=round(sum(l[0] for l in L1)), via=[],
  stops=[st('klia', '10.–11. Aug.', 1, dict(label='Ankunft am Flughafen', km=0, h=0)),
         st('ipoh', '11.–12. Aug.', 1, leg('Flughafen KLIA → Ipoh', L1[0], pz=['gopeng'])),
         st('cameron', '12.–14. Aug.', 2, leg('Ipoh → Cameron Highlands', L1[1])),
         st('taman', '14.–17. Aug.', 3, leg('Cameron Highlands → Taman Negara', L1[2], pz=['lipis'])),
         st('mersing', '17.–18. Aug.', 1, leg('Taman Negara → Tanjung Gemok', L1[3], pz=['kuantan','pekan'])),
         st('tioman', '18.–23. Aug.', 5, dict(label=FERRY, km=0, h=0)),
         st('batu', '23.–24. Aug.', 1, leg('Tanjung Gemok → Batu Caves', L1[4], '(nach der Fähre zurück, über Kuantan)', pz=['bentong'])),
         st('kl', '24.–27. Aug.', 3, leg('Batu Caves → Kuala Lumpur', L1[5]))]),
}
for p in PLANS.values(): assert sum(s['n'] for s in p['stops']) == 17

MER = (PL['mersing']['lon'], PL['mersing']['lat'])
def legmids(p):
    R = p['route']; cur = 0
    def near(pt, start):
        return min(range(start, len(R)), key=lambda k: math.dist(R[k], pt))
    prev = None
    for s in p['stops']:
        end = MER if s['id'] == 'tioman' else (s['lon'], s['lat'])
        if prev is not None and s['leg']['km']:
            a = near(prev, cur); b = near(end, a)
            seg = R[a:b + 1]; L = [0]
            for u, v in zip(seg, seg[1:]): L.append(L[-1] + math.dist(u, v))
            k = min(range(len(seg)), key=lambda q: abs(L[q] - L[-1] / 2))
            s['leg']['mid'] = seg[k]; s['leg']['seg'] = [a, b]; cur = b
        prev = end
for p in PLANS.values(): legmids(p)
OFF = {'v1': {'cameron': (0, -30), 'mersing': (-75, 25), 'kl': (70, 0)}, 'v2': {'kl': (70, 0)}}
for v, p in PLANS.items():
    for s_ in p['stops']: s_['leg']['off'] = OFF[v].get(s_['id'], (0, 0))
VIA = {k: dict(name=PL[k]['name'], short=PL[k]['short'], lat=PL[k]['lat'], lon=PL[k]['lon']) for k in ['mersing']}

TITLES = {'ipoh-keklok': 'Kek Lok Tong', 'ipoh-sampoh': 'Sam Poh Tong', 'cameron': 'BOH-Teeplantage', 'taman-canopy': 'Canopy Walkway',
 'taman-river': 'Sungai Tembeling', 'mersing': 'Mersing', 'tioman-abc': 'Air Batang, Tioman', 'tioman': 'Tioman', 'batu': 'Batu Caves',
 'kl': 'Petronas Towers', 'cherating': 'Cherating Beach', 'cherating-sunset': 'Cherating am Abend'}
CR = [dict(c, title=TITLES.get(c['k'], c.get('title2', c['k']))) for c in json.load(open(f'{S}/credits.json')) if c['k'] != 'juara']
for k, p in PL.items(): assert len(p['gal']) >= 5, (k, len(p['gal']))

j = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))
h = open(f'{HERE}/template.html').read()
h = h.replace('__PLANS__', j(PLANS)).replace('__VIA__', j(VIA)).replace('__LAND__', j(paths)).replace('__CREDITS__', j(CR))
open(f'{HERE}/index.html', 'w').write(h)
print('ok', len(h) // 1024, 'KB, land paths', len(paths), 'route pts', len(R1), len(R2), 'km', PLANS['v1']['km'], PLANS['v2']['km'])
