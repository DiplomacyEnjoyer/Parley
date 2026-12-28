"""Fall of the American Empire: the definition file for make.py. Who owns which land and water comes from empire_plan.py, not from places as on
the other boards, because most of the spaces are whole states and provinces."""
NAME = 'empire'; RULES = 'maps-local/empire.pmap'
CENTER = (45, -104); BOX = (-5450, 3850, -5030, 3470)  # middle of the projection (lat, lon); left, right, bottom, top in km from there
DEM = (84, -12, -180, -30)  # the piece of the world whose heights are needed: top, bottom, left, right
WATERS, RIVERS, HARBOURS, CORNERS = {}, {}, {}, []
PIECE, MARK = .8, .62  # 161 spaces share the table, so everything is smaller than on the Europe board
LINKS = [('nun', 'ung', (-72.0, 63.4), (-73.7, 62.4)), ('mic', 'upe', (-84.75, 45.65), (-84.75, 46.05))]  # the land bridges over Hudson Strait and at Mackinac
# the real towns behind the centers (lon, lat)
CITY = dict(anc=(-149.9, 61.2), cgy=(-114.1, 51.05), van=(-121.5, 50.2), ung=(-73.0, 58.5), que=(-71.8, 47.6), mon=(-74.5, 46.1), sfr=(-121.9, 37.8), lan=(-118.2, 34.6), sdi=(-116.6, 33.1), dal=(-98.5, 32.8), hou=(-95.6, 30.2), san=(-98.5, 29.4),
    min=(-93.6, 45.0), chi=(-88.6, 41.5), mil=(-88.6, 43.3), nyc=(-73.4, 41.3), nje=(-74.5, 40.2), phi=(-75.8, 40.4), jac=(-81.9, 30.2), mia=(-80.6, 26.0), tam=(-82.1, 28.1), hav=(-81.9, 22.9), hol=(-76.3, 20.7), kin=(-77.1, 18.1), gua=(-103.4, 20.6), ver=(-96.6, 19.2), mex=(-99.2, 19.5),
    bog=(-74.1, 4.4), lim=(-76.8, -6.3), cal=(-76.6, 3.4), man=(-97.5, 50.2), ont=(-80.0, 44.4), nsc=(-63.6, 44.8), was=(-121.8, 47.5), ore=(-122.3, 45.0), ari=(-112.0, 33.5), col=(-104.9, 39.6), kan=(-97.6, 38.2), mis=(-91.4, 38.5), lou=(-91.4, 30.5), mic=(-84.0, 42.7), ohi=(-83.0, 40.0),
    mas=(-71.9, 42.2), gre=(-45.5, 61.3), wdc=(-76.9, 39.1), ten=(-86.8, 35.9), geo=(-84.2, 33.4), nca=(-78.8, 35.6), dom=(-70.2, 18.8), chh=(-106.3, 28.7), nle=(-99.9, 25.6), dur=(-105.0, 24.4), gut=(-90.4, 15.0), yuc=(-89.3, 20.6), nic=(-85.7, 12.6), pan=(-80.0, 8.8), ven=(-71.3, 9.9), haw=(-157.3, 20.7))
# names that need less room, or a break
SHOW = dict(nwt='North West\nTerritories', fpa='Panhandle', wdc='Wash. DC', wpe='West\nPenn.', phi='Phila-\ndelphia', nys='New York\nState', nyc='New York\nCity', nje='New\nJersey', mas='Mass.', wvi='West\nVirginia', nca='North\nCarolina', sca='South\nCarolina', sjf='Juan de Fuca', esa='El\nSalvador', upe='Upper\nPeninsula', dom='Dominican\nRepublic', mex='Mexico\nCity', nle='Nuevo\nLeón', bea='Beauce',
    lon='Lake\nOntario', ler='Lake\nErie', lhu='Lake\nHuron', lmi='Lake\nMichigan', lsu='Lake\nSuperior', gop='Gulf of\nPanama', gmo='Gulf of\nMosquitos')
