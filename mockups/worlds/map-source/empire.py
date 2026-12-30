"""Fall of the American Empire: the definition file for make.py. Who owns which land and water comes from empire_plan.py, not from places as on
the other boards, because most of the spaces are whole states and provinces."""
NAME = 'empire'; RULES = 'maps-local/empire.pmap'
CENTER = (45, -104); BOX = (-5450, 3850, -5030, 3470)  # middle of the projection (lat, lon); left, right, bottom, top in km from there
DEM = (84, -12, -180, -30)  # the piece of the world whose heights are needed: top, bottom, left, right
WATERS, CORNERS = {}, []
# the two waterways fleets may use, and where a fleet lies in a space that has only the river (lon, lat)
RIVERS = {'Illinois and Mississippi': [(-87.7, 41.8), (-88.6, 41.3), (-89.5, 40.8), (-90.3, 39.9), (-90.4, 38.9), (-90.1, 38.2), (-89.2, 37.0), (-89.6, 35.9), (-90.4, 34.8), (-91.1, 33.6), (-91.0, 32.4), (-91.5, 31.2), (-91.0, 30.2), (-89.9, 29.7), (-89.2, 29.0)],
    'Ohio': [(-85.7, 38.2), (-86.6, 37.9), (-87.8, 37.8), (-89.2, 37.0)], 'St Lawrence': [(-76.6, 44.1), (-75.3, 44.8), (-73.9, 45.4), (-72.8, 46.2), (-71.3, 46.8), (-70.2, 47.4), (-69.0, 48.4)]}
HARBOURS = dict(ken=((-86.8, 37.7), 'S'), ten=((-88.9, 35.6), 'E'), ark=((-91.6, 34.2), 'W'), mis=((-91.0, 38.5), 'W'), mon=((-74.6, 45.4), 'N'), bea=((-72.2, 46.1), 'S'), lim=((-82.14, -1.75), 'E'))
PIECE, MARK = .62, .5  # 161 spaces share the table, so everything is smaller than on the Europe board
# spaces too small for the usual way: name (lon, lat, size), piece, which way a ship points (radians from east, against the clock), and its size
PUT = dict(lon=dict(l=(-78.75, 43.62, .0066), u=(-77.3, 43.7), f=.15, z=.8), ler=dict(l=(-82.4, 41.6, .0066), u=(-80.9, 42.15), f=.45, z=.85), lmi=dict(l=(-87.0, 42.2, .0070), u=(-86.95, 43.8), f=1.4, z=.9), lsu=dict(l=(-88.9, 47.75, .0066), u=(-87.0, 47.6), f=0., z=.9))
LINKS = [('nun', 'ung', (-72.0, 63.4), (-73.7, 62.4)), ('mic', 'upe', (-84.75, 45.65), (-84.75, 46.05))]  # the land bridges over Hudson Strait and at Mackinac
# the real towns behind the centers (lon, lat)
CITY = dict(anc=(-149.9, 61.2), cgy=(-114.1, 51.05), van=(-121.5, 50.2), ung=(-73.0, 58.5), que=(-71.8, 47.6), mon=(-74.5, 46.1), sfr=(-121.9, 37.8), lan=(-118.2, 34.6), sdi=(-116.6, 33.1), dal=(-98.5, 32.8), hou=(-95.6, 30.2), san=(-98.5, 29.4),
    min=(-93.6, 45.0), chi=(-88.6, 41.5), mil=(-88.6, 43.3), nyc=(-73.4, 41.3), nje=(-74.5, 40.2), phi=(-75.8, 40.4), jac=(-81.9, 30.2), mia=(-80.6, 26.0), tam=(-82.1, 28.1), hav=(-81.9, 22.9), hol=(-76.3, 20.7), kin=(-77.1, 18.1), gua=(-103.4, 20.6), ver=(-96.6, 19.2), mex=(-99.2, 19.5),
    bog=(-74.1, 4.4), lim=(-76.8, -6.3), cal=(-76.6, 3.4), man=(-97.5, 50.2), ont=(-80.0, 44.4), nsc=(-63.6, 44.8), was=(-121.8, 47.5), ore=(-122.3, 45.0), ari=(-112.0, 33.5), col=(-104.9, 39.6), kan=(-97.6, 38.2), mis=(-91.4, 38.5), lou=(-91.4, 30.5), mic=(-84.0, 42.7), ohi=(-83.0, 40.0),
    mas=(-71.9, 42.2), gre=(-45.5, 61.3), wdc=(-76.9, 39.1), ten=(-86.8, 35.9), geo=(-84.2, 33.4), nca=(-78.8, 35.6), dom=(-70.2, 18.8), chh=(-106.3, 28.7), nle=(-99.9, 25.6), dur=(-105.0, 24.4), gut=(-90.4, 15.0), yuc=(-89.3, 20.6), nic=(-85.7, 12.6), pan=(-80.0, 8.8), ven=(-71.3, 9.9), haw=(-157.3, 20.7))
# names that need less room, or a break
SHOW = dict(nwt='North West\nTerritories', fpa='Panhandle', wdc='Wash. DC', wpe='West\nPenn.', phi='Phila-\ndelphia', nys='New York\nState', nyc='New York\nCity', nje='New\nJersey', mas='Mass.', wvi='West\nVirginia', nca='North\nCarolina', sca='South\nCarolina', sjf='Juan de Fuca', esa='El\nSalvador', upe='Upper\nPeninsula', dom='Dominican\nRepublic', mex='Mexico\nCity', nle='Nuevo\nLeón', bea='Beauce',
    lon='Lake\nOntario', ler='Lake\nErie', lhu='Lake\nHuron', lmi='Lake\nMichigan', lsu='Lake\nSuperior', gop='Gulf of\nPanama', gmo='Gulf of\nMosquitos',
    sas='Saskat-\nchewan', nme='New\nMexico', wte='West\nTexas', dso='Deep\nSouth', san='San\nAntonio', min='Minne-\napolis', mil='Mil-\nwaukee', sdi='San\nDiego', cos='Costa\nRica', nbr='New Bruns-\nwick', ecs='East\nCaribbean\nSea', scs='South\nCaribbean\nSea', les='Lesser\nAntilles', mao='Mid\nAtlantic\nOcean', sos='Sea of\nSargasso',
    soy='Straits\nof Yucatan', gsl='Gulf of\nSt Lawrence', got='Gulf of\nTehuantepec', gof='Gulf of\nFonseca', goh='Gulf of\nHonduras', swp='South West\nPacific Ocean', npo='North\nPacific\nOcean', qcs='Queen\nCharlotte\nSound')
FLAT = dict(size=(22, 6.6), scales=(1, .85, .72, .6, .5), letters=(13.5, 12, 10.5, 9.5), codes=(11.5, 10, 9), clear=.2, names=dict(tab=(722, 673.5), esa=(774, 736)), islands=('kin', 'haw'),
    windows=[dict(name='fl', of=(.765, .562, .850, .645), at=(.012, .212, .170), set=dict(size=(108, 31), scales=(1, .88, .78, .68), letters=(60, 54, 48), codes=(54, 48))),
        dict(name='gl', of=(.680, .333, .776, .443), at=(.190, .212, .160), set=dict(size=(112, 33), scales=(1, .88, .78, .68), letters=(64, 57, 50), codes=(57, 50))),
        dict(name='ne', of=(.765, .325, .900, .505), at=(.012, .430, .29), set=dict(size=(66, 19), scales=(1, .88, .78, .68), letters=(34, 31, 28), codes=(32, 28))),
        dict(name='is', of=(.803, .646, .994, .717), at=(.012, .797, .305), set=dict(size=(48, 14.5), scales=(1, .88, .78, .68), letters=(29, 26, 23), codes=(26, 23), names=dict(kin=(372, 300))))],  # Florida, the western Great Lakes, the northeast and the islands, larger, on the empty Pacific
    short=dict(nwt='Northwest Territories', wdc='Wash. DC', wpe='West Penn', mas='Mass', fpa='Panhandle', dom='Dominican Rep'),
    coasts=dict(mil=dict(nc=['lsu'], ec=['lmi']), nbr=dict(nc=['gsl'], sc=['mab']), cam=dict(nc=['sof', 'bet'], sc=['cat', 'wcs']), gut=dict(sc=['got', 'com'], ec=['goh']), hon=dict(nc=['goh', 'wcs'], sc=['gof']), nic=dict(ec=['wcs', 'gmo'], wc=['cob', 'gof']), cos=dict(nc=['gmo'], sc=['cob']), cal=dict(nc=['scs'], sc=['gog', 'gop'])))
# ten colors that stay apart for normal, red-blind, green-blind and blue-blind eyes, on pieces and as a tint on paper; nearly all differ in lightness too
POWERS = {'british-columbia': ('British Columbia', '#1100ee', {'flag': ['bars', '#ffffff']}), 'california': ('California', '#ffee00', {'flag': ['wedge', '#2b1a12']}), 'florida': ('Florida', '#eeaa77', {'map': '#dd9977', 'flag': ['checks', '#2b1a12']}), 'heartland': ('Heartland', '#bb7700', {'flag': ['post', '#ffffff']}), 'new-york': ('New York', '#442288', {'flag': ['cross', '#ffffff']}), 'peru': ('Peru', '#776688', {'flag': ['diamond', '#ffffff']}), 'quebec': ('Quebec', '#7799ff', {'flag': ['saltire', '#141a2b']}), 'texas': ('Texas', '#773300', {'flag': ['disc', '#ffffff']}), 'cuba': ('Cuba', '#88ddff', {'flag': ['band', '#141a2b']}), 'mexico': ('Mexico', '#330000', {'flag': ['half', '#ffffff']})}
PLAN = [('dal', 'okl'), ('chi', 'mis'), ('nyc', 'mas'), ('hav', 'mia')]

# ---- for empire_plan.py: whole states and provinces that belong to one space (Natural Earth's names, by country)
STATES = dict(
  USA=dict(was='Washington', ore='Oregon', ida='Idaho', mta='Montana', dak='North Dakota,South Dakota', min='Minnesota', ohi='Ohio', vem='Vermont,New Hampshire', mai='Maine', ari='Arizona', nme='New Mexico', lou='Louisiana', dso='Mississippi,Alabama', geo='Georgia', sca='South Carolina', nca='North Carolina', vir='Virginia', wdc='District of Columbia,Maryland,Delaware', nje='New Jersey', nyc='Connecticut', mas='Massachusetts,Rhode Island', uta='Utah', wyo='Wyoming', nev='Nevada', col='Colorado', neb='Nebraska', kan='Kansas', okl='Oklahoma', iow='Iowa', mis='Missouri', mil='Wisconsin', chi='Illinois', ken='Kentucky', ark='Arkansas', ten='Tennessee', wvi='West Virginia', ind='Indiana', anc='Alaska'),
  CAN=dict(cgy='Alberta', sas='Saskatchewan', man='Manitoba', nbr='New Brunswick', yuk='Yukon', nun='Nunavut', nsc='Nova Scotia,Prince Edward Island', nwt='Northwest Territories'),
  MEX=dict(baj='Baja California,Baja California Sur', chh='Sonora,Chihuahua', coa='Coahuila', nle='Nuevo León', yuc='Quintana Roo,Campeche,Yucatán', tab='Tabasco', chp='Chiapas', gua='Colima,Nayarit,Jalisco,Aguascalientes', dur='Sinaloa,Durango', ver='Veracruz', gue='Guerrero,Michoacán', oax='Oaxaca', mex='México,Puebla,Morelos,Querétaro,Hidalgo,Guanajuato,Tlaxcala,Distrito Federal', pot='San Luis Potosí,Zacatecas'),
  CUB=dict(hav='Isla de la Juventud,Matanzas,Mayabeque,Ciudad de la Habana,Artemisa,Pinar del Río,Cienfuegos', cam='Camagüey,Ciego de Ávila,Sancti Spíritus,Villa Clara', hol='Guantánamo,Holguín,Las Tunas,Granma,Santiago de Cuba'),
  COL=dict(cal='Nariño,Chocó,Cauca,Valle del Cauca', ant='Antioquia,Córdoba,Caldas,Quindío,Risaralda', guj='La Guajira,Cesar,Sucre,Bolívar,Atlántico,Magdalena', vic='Norte de Santander,Arauca,Boyacá,Vichada,Casanare,Santander', bog='Putumayo,Guainía,Vaupés,Amazonas,Caquetá,Huila,Guaviare,Meta,Bogota,Cundinamarca,Tolima'))
COUNTRIES = dict(GTM='gut', BLZ='gut', SLV='esa', HND='hon', NIC='nic', CRI='cos', PAN='pan', HTI='hai', DOM='dom', JAM='kin', VEN='ven', ECU='ecu', PER='lim', GRL='gre')
CUTS = {('CAN', 'British Columbia'): 'van nbc', ('CAN', 'Ontario'): 'non won ont', ('CAN', 'Québec'): 'ung cot abi que mon bea gas', ('CAN', 'Newfoundland and Labrador'): 'lab new', ('USA', 'Pennsylvania'): 'phi wpe', ('USA', 'New York'): 'nys nyc', ('USA', 'Michigan'): 'mic upe', ('USA', 'California'): 'sfr lan sdi', ('USA', 'Texas'): 'dal san wte hou', ('USA', 'Florida'): 'mia jac fpa tam', ('MEX', 'Tamaulipas'): 'nle pot'}  # and those the game divides
# Every bit of a divided state goes to the nearest of these places (lon, lat); every bit of sea likewise, measured over water.
PARTS = dict(
  van=[(-124.7, 49.9), (-128, 54.3), (-122.5, 52.6), (-116.8, 50), (-122.8, 54.8), (-126.5, 51.9), (-121.1, 50.1), (-119.1, 51.9)],
  nbc=[(-126.8, 56.9), (-130.4, 57.3), (-123.8, 56.7), (-133.8, 59.3), (-123.5, 59.3), (-121.1, 56.6), (-121.6, 58.3), (-128.1, 59.1)],
  non=[(-81.6, 51), (-89.1, 55.4), (-91.1, 53.8), (-85.5, 54.7), (-84.8, 51), (-83.6, 53.2), (-87.6, 52.6), (-81.1, 49)],
  won=[(-84.6, 48.7), (-94, 50.3), (-89.1, 50.8), (-91.3, 51.5), (-89.9, 49.1), (-93.7, 52.4), (-86.9, 49.7), (-92.3, 49.2)],
  ont=[(-81.3, 43.1), (-83.2, 47.5), (-77.9, 45.2), (-80.2, 46.6), (-82.5, 46.4), (-75.3, 45), (-80, 44.2)],
  ung=[(-74, 51.6), (-75.6, 60.9), (-70.1, 56.9), (-71.9, 59.7), (-71.7, 54.5), (-65.9, 57.1), (-76.9, 53.7), (-75.1, 57.3)],
  cot=[(-70, 50.1), (-60.1, 51.2), (-63.4, 51.1), (-68.7, 53.5), (-70.1, 51.8), (-67, 50.6), (-67.3, 52)], abi=[(-76.3, 50.2), (-75.5, 49.2), (-78.4, 51), (-76.3, 48.1), (-78.3, 49.3)],
  que=[(-70.4, 48.7), (-73.6, 47.2), (-71.6, 47.4), (-74.1, 48.4), (-72.5, 49.2)], mon=[(-78.7, 47.7), (-75.7, 46.3), (-73.6, 46.2), (-77.5, 46.9)], bea=[(-72, 45.5), (-71.1, 46.1), (-73.2, 45.2)],
  gas=[(-67.9, 48.3), (-65.6, 48.7), (-70, 47.1)], phi=[(-76.3, 40.4), (-75.7, 41.5), (-77.4, 41.4)], wpe=[(-79.5, 41.5), (-78.3, 40.4), (-79.8, 40.3)],
  nys=[(-77.5, 42.7), (-74.1, 42.7), (-75.9, 42.9), (-78.8, 42.5), (-74.6, 44.1)], nyc=[(-72.6, 41.6), (-73.5, 41), (-74.2, 41.6)],
  sfr=[(-123.3, 40.9), (-119.8, 38), (-122.5, 38.8), (-121.2, 41.3), (-121.4, 37.2), (-121.1, 39.7)], lan=[(-117.2, 35.9), (-117.9, 34.5), (-118.6, 36.8), (-120.4, 36), (-119.4, 35)],
  sdi=[(-115, 34.3), (-116.8, 33.5), (-115.5, 33.3), (-116, 35.1)], dal=[(-96.8, 32.7), (-102.2, 34.3), (-98.6, 33.6), (-94.9, 32.6), (-101.5, 35.8), (-100.6, 33.7), (-99.3, 32.4)],
  san=[(-97.4, 28.9), (-98.2, 26.8), (-99.4, 31.1), (-98.4, 30), (-100.1, 29.4), (-98.6, 28.1)], wte=[(-102.4, 32.4), (-103, 30), (-101.4, 31.2), (-105.3, 31.6), (-103.9, 30.9)],
  hou=[(-96.8, 31.2), (-95.9, 29.2), (-94.6, 30.6), (-96.4, 30.2)], mia=[(-81.7, 27), (-80.6, 27), (-80.8, 25.8)], jac=[(-81.9, 29.3), (-81.1, 28.3), (-82.1, 30.3)], fpa=[(-85.1, 30.4), (-83.6, 30.3), (-86.7, 30.7)],
  tam=[(-82.2, 27.7), (-83.1, 29.6), (-82.4, 28.5)], nle=[(-100.1, 26.6), (-98.3, 24.8), (-98.5, 25.7), (-100, 24.5), (-98.6, 23.6)],
  pot=[(-103.1, 23.5), (-99, 22.2), (-101.7, 24.2), (-101.4, 22.5), (-100.3, 22.8), (-103.3, 22.1)])
SEA = dict(
  apb=[(-84.6, 26.6), (-87.3, 29.4), (-88.5, 27.8), (-84.3, 28.6)], aro=[(-115.1, 75.2), (-154.7, 69.6), (-46.4, 67.1), (-59, 71.4), (-139.3, 73.3), (-97.5, 75.4), (-76.7, 74.2)],
  bab=[(-55, 63.9), (-61.1, 65), (-62.1, 69.5), (-57.1, 67.5), (-68.5, 71.6)], bef=[(-122.2, 70.6), (-130, 72.3), (-113.7, 73.5), (-138.8, 70.7)],
  ber=[(-180, 41), (-173, 58), (-179, 48), (-163, 66), (-188, 43), (-182, 52), (-177, 55), (-163, 57), (-186, 47), (-169, 62), (-173, 50), (-169, 54), (-177, 45)],
  bet=[(-73.3, 21.6), (-69.9, 27.5), (-69.1, 24.8), (-76.1, 23), (-67, 29.6), (-73, 25.1), (-70.2, 21.6)], cat=[(-79, 20.1), (-76.8, 19.1), (-74.3, 19.1)], chb=[(-74.4, 36.1), (-70.9, 33.4), (-71.3, 35)],
  cma=[(-67.9, 35.6), (-71.7, 39.9), (-68.5, 37.9), (-67.3, 33.1), (-72.8, 37.7)], cob=[(-86.3, 7.1), (-86.8, 10.4), (-85.2, 8.8), (-83.7, 7.1)],
  com=[(-93.9, 9), (-105.2, 17.2), (-97.2, 10), (-103.4, 12.9), (-106.8, 13.5), (-100.1, 11.9), (-100.5, 15.5), (-91.8, 12.2)], ecs=[(-71.3, 13.7), (-75.2, 15.6), (-75.6, 17.2), (-72.5, 16.6)],
  esb=[(-76.4, 26.4), (-69.9, 31), (-76.8, 33), (-79.2, 30.6), (-78.8, 27.6), (-74.1, 29.1), (-73.5, 32.3)], gal=[(-90.2, -1.3), (-90.1, 1.7), (-87.8, 3.3), (-84.2, -2.1), (-86.9, -0.6), (-93.7, -0.3), (-92.7, 3.4), (-91, 6.3)],
  gca=[(-108.2, 19.4), (-110.9, 21.8), (-113.2, 29.6), (-110.1, 25.6), (-107.5, 22.2)], gmo=[(-82.6, 12.4), (-81.7, 10.1), (-80.6, 11.6)],
  goa=[(-165, 33), (-174, 40), (-147, 52), (-138, 47), (-166, 49), (-169, 44), (-153, 46), (-151, 57), (-145, 47), (-169, 37), (-158, 52), (-142, 57), (-161, 39), (-159, 44)],
  goc=[(-95.3, 21), (-92.2, 20.5), (-96.5, 22.8), (-94, 19.3)], gof=[(-88, 6.3), (-88.9, 12), (-89, 8.8), (-90.6, 10.1)], gog=[(-82.3, -0.4), (-85.1, 4.3), (-81.5, -2.6), (-80.9, 2.2), (-83.5, 2)],
  goh=[(-86, 17.1), (-86.3, 19.3), (-87.6, 17)], gom=[(-93.6, 24.2), (-92.7, 28.1), (-95.9, 26.4), (-90.6, 22.6), (-87.1, 24.8), (-90.2, 25.7)], gop=[(-79, 4.1), (-81.2, 6.5), (-78.9, 7.1), (-82.1, 5.1)],
  got=[(-94.5, 12.2), (-96.5, 14.7), (-93.8, 14.5), (-96.9, 12.5)], gsc=[(-120.9, 29.5), (-119.6, 33), (-118, 30.9), (-122.2, 31.2)], gsl=[(-62.3, 47.4), (-59.3, 50), (-57.4, 47), (-65.3, 49.3)],
  hub=[(-80.5, 53.8), (-75.6, 63.3), (-80.7, 57.3), (-91.5, 60.2), (-81.1, 61), (-86.6, 62.4), (-79.6, 66.1), (-87.2, 57.9)], les=[(-70, 16.5), (-69.6, 13.8), (-68.5, 17.6)],
  mab=[(-62.1, 38), (-67.2, 43.6), (-61.2, 40.3), (-65.6, 39.6), (-63.8, 42.4), (-68.7, 41.5)], mao=[(-63.4, 33.2), (-57.5, 40.7), (-60.9, 35.3), (-64.5, 36), (-58.4, 38)],
  mpo=[(-116, 14), (-114, 19), (-110, 14), (-120, 14), (-118, 18), (-114, 25), (-117, 21), (-113, 15), (-110, 17)],
  nao=[(-59, 44), (-45, 51), (-32, 56), (-39, 61), (-43, 57), (-54, 45), (-36, 59), (-50, 49), (-39, 54), (-48, 54)],
  npo=[(-123, 18), (-154, 21), (-131, 33), (-142, 21), (-140, 40), (-153, 29), (-132, 25), (-150, 14), (-160, 29), (-146, 31), (-128, 21), (-138, 29), (-152, 38), (-121, 26)],
  qcs=[(-136.6, 51), (-139.8, 53.2), (-132.6, 53.7), (-136.2, 54.2), (-131.6, 51.8)], scs=[(-76.9, 10.2), (-73.2, 13.6), (-76.3, 13.1), (-78.8, 11.6), (-73.7, 12)],
  sjf=[(-126.1, 46.5), (-133.1, 47.2), (-128.5, 49.4), (-130.4, 45.5), (-132.6, 49.4)], sof=[(-78.8, 24), (-80.9, 24.4), (-83.2, 24.6)],
  sol=[(-54.3, 52), (-60.3, 59.9), (-48.7, 58.8), (-62.4, 62.7), (-67.7, 60.7), (-53.6, 60.8), (-52.7, 55.3), (-57.7, 57)], sos=[(-67.8, 20.4), (-63.5, 30.9), (-66.8, 23.2), (-65.8, 25.9), (-64.6, 28.5)],
  soy=[(-87.2, 22.6), (-84.3, 22.7), (-85.3, 21)], spo=[(-97, 1), (-105, 0), (-96, 6), (-109, 2), (-119, 10), (-114, 0), (-112, 5), (-111, 10), (-101, 8), (-106, 9), (-116, 5), (-115, 10), (-101, 2), (-105, 4)],
  swp=[(-130, 12), (-146, 2), (-137, 16), (-129, -2), (-141, 1), (-146, -8), (-121, 1), (-148, -3), (-149, 6), (-143, 10), (-138, -5), (-125, 7), (-136, 8), (-133, 1)],
  wcs=[(-82.2, 15.2), (-81.6, 20.6), (-80.5, 17.8), (-83.8, 18), (-79.8, 14.4), (-77.9, 16)], wsb=[(-123.4, 33.6), (-130.2, 42.3), (-126.9, 38.2), (-124.9, 36), (-126.2, 42.5), (-130.7, 39.3), (-133.5, 43.2)])
