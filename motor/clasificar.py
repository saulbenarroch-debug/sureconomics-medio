r"""Traduce una pieza a la taxonomia real del sitio: temas y lugares.

    from motor import clasificar
    temas = clasificar.temas("EL PETROLEO...", cuerpo)      # -> ['Energía y Minería', ...]
    lugares = clasificar.lugares("[Noticia] [Venezuela]...")  # -> ['Venezuela']

POR QUE ESTO ES CODIGO Y NO UN MODELO

Porque tiene que dar siempre lo mismo y tiene que poder discutirse. Un modelo
clasificando temas acierta casi siempre y falla de formas que nadie puede
prever ni reproducir; una tabla de palabras se lee, se corrige y da igual
resultado el martes que el jueves. Cuando se equivoque, se ve por que y se
arregla la linea concreta, que es lo que no se puede hacer con un modelo.

La taxonomia del sitio tiene DIECISEIS temas y la nuestra cuatro genericos
(Economia, Finanzas, Politica, Sociedad). La correspondencia no es automatica:
por eso hay tabla.

LOS TEMAS SE ORDENAN POR CUANTAS VECES PEGA CADA UNO, y el primero es el
principal, que es el unico que sale en las tarjetas de portada. Si empatan, gana
el que aparece antes en la tabla, que esta puesta de lo mas especifico a lo mas
general: "Energia y Mineria" antes que "Macroeconomia", porque casi cualquier
nota de energia menciona el PIB pero no al reves.
"""

import re
import unicodedata

# De lo mas especifico a lo mas general. El orden decide los empates.
TABLA = [
    ("Energía y Minería", "petrole|crudo|barril|refiner|gas |gasolin|combustible|"
                          "electric|energet|mineri|oro|litio|carbon|pdvsa|opep|"
                          "yacimiento|pozo|glp|licuado"),
    ("Agro y Alimentos", "agro|agricol|cosecha|granos|soja|maiz|trigo|ganader|"
                         "alimento|pesca|cafe|azucar|siembra"),
    ("Transporte", "aerolinea|aeropuerto|vuelo|puerto|maritim|naviera|carretera|"
                   "ferrocarril|tren|transporte|flete|buque"),
    ("Infraestructura", "infraestructura|obra publica|carreter|puente|represa|"
                        "construccion|vivienda|acueducto"),
    ("Tecnología y Pagos", "tecnolog|digital|fintech|criptomoneda|bitcoin|"
                           "inteligencia artificial|ciberseg|ciberata|software|"
                           "pago movil|telecomunicacion|internet|satelit"),
    ("Clima y Sostenibilidad", "clima|climatic|emision|carbono|renovable|solar|"
                               "eolic|sostenib|ambiental|deforest|glaciar|sequia"),
    ("Trabajo y Migración", "empleo|desemplea|desocupa|salario|sueldo|sindicat|"
                            "trabajador|migra|remesa|refugiad|jubilac|pension"),
    ("Banca y Política Monetaria", "banco central|tasa de interes|tipo de cambio|"
                                   "devaluac|encaje|reserva internacional|"
                                   "politica monetaria|credito|prestamo|"
                                   "morosidad|inadimplen|bcv|bcra"),
    ("Política Fiscal y Deuda", "deuda|deficit|superavit|presupuesto|orcamento|"
                                "impuesto|tributar|fiscal|bono soberano|"
                                "default|acreedor|tesoro"),
    ("Mercados e Inversión", "bolsa|accion|indice|wall street|inversion|"
                             "inversor|fondo|rendimiento|cotiza|mercado bursatil"),
    ("Comercio Exterior", "exporta|importa|arancel|aduana|balanza comercial|"
                          "comercio exterior|tratado comercial|mercosur"),
    ("Geoeconomía", "sancion|ofac|geopolit|bloqueo|embargo|licencia general|"
                    "diplomat|acuerdo bilateral|relacion bilateral"),
    ("Empresas y Negocios", "empresa|corporacion|filial|fusion|adquisicion|"
                            "facturacion|ganancia|balance trimestral|multinacional"),
    ("Sociedad y Bienestar", "pobreza|desigualdad|salud|educacion|escolar|"
                             "hospital|social|canasta basica"),
    ("Política", "gobierno|presidente|ministro|congreso|parlamento|eleccion|"
                 "oposicion|asamblea|decreto|corte suprema"),
    ("Macroeconomía", "inflacion|pib|producto interno|crecimiento economico|"
                      "actividad economica|recesion|indice de precios|ipc"),
]

# LOS LUGARES QUE TIENE EL SITIO, copiados de /admin/places el 18/12/2026.
#
# Hasta ese dia aqui habia 27 paises de America mas China, porque el sitio
# solo tenia esos. Ahora tiene todos los paises, las regiones y «Mundo», y la
# tabla vieja era la causa de casi todas las piezas «sin lugar» que encontro
# la auditoria SEO de diciembre (167 de 1.142): una nota de España, Japon o
# Europa no casaba con nada y subia sin lugar. Si el sitio da de alta uno
# nuevo, se añade aqui; subir.py avisa si se pide uno que no existe.
PAISES_SITIO = """Afganistán|Albania|Alemania|Andorra|Angola|Antigua y Barbuda|
Arabia Saudí|Argelia|Argentina|Armenia|Australia|Austria|Azerbaiyán|Bahamas|
Bangladés|Barbados|Baréin|Belice|Benín|Bielorrusia|Birmania|Bolivia|
Bosnia y Herzegovina|Botsuana|Brasil|Brunéi|Bulgaria|Burkina Faso|Burundi|
Bután|Bélgica|Cabo Verde|Camboya|Camerún|Canadá|Catar|Chad|Chequia|Chile|
China|Chipre|Colombia|Comoras|Corea del Norte|Corea del Sur|Costa Rica|
Costa de Marfil|Croacia|Cuba|Dinamarca|Dominica|EE. UU.|Ecuador|Egipto|
El Salvador|Emiratos Árabes Unidos|Eritrea|Eslovaquia|Eslovenia|España|
Estonia|Esuatini|Etiopía|Filipinas|Finlandia|Fiyi|Francia|Gabón|Gambia|
Georgia|Ghana|Granada|Grecia|Groenlandia|Guatemala|Guinea|Guinea Ecuatorial|
Guinea-Bisáu|Guyana|Haití|Honduras|Hungría|India|Indonesia|Irak|Irlanda|Irán|
Islandia|Islas Marshall|Islas Salomón|Israel|Italia|Jamaica|Japón|Jordania|
Kazajistán|Kenia|Kirguistán|Kiribati|Kuwait|Laos|Lesoto|Letonia|Liberia|
Libia|Liechtenstein|Lituania|Luxemburgo|Líbano|Macedonia del Norte|
Madagascar|Malasia|Malaui|Maldivas|Malta|Malí|Marruecos|Mauricio|Mauritania|
Micronesia|Moldavia|Mongolia|Montenegro|Mozambique|México|Mónaco|Namibia|
Nauru|Nepal|Nicaragua|Nigeria|Noruega|Nueva Zelanda|Níger|Omán|Pakistán|
Palaos|Panamá|Papúa Nueva Guinea|Paraguay|Países Bajos|Perú|Polonia|
Portugal|Puerto Rico|Reino Unido|República Centroafricana|
República Democrática del Congo|República Dominicana|República del Congo|
Ruanda|Rumanía|Rusia|Samoa|San Cristóbal y Nieves|San Marino|
San Vicente y las Granadinas|Santa Lucía|Santo Tomé y Príncipe|Senegal|
Serbia|Seychelles|Sierra Leona|Singapur|Siria|Somalia|Sri Lanka|Sudáfrica|
Sudán|Sudán del Sur|Suecia|Suiza|Surinam|Tailandia|Tanzania|Tayikistán|
Timor Oriental|Togo|Tonga|Trinidad y Tobago|Turkmenistán|Turquía|Tuvalu|
Túnez|Ucrania|Uganda|Uruguay|Uzbekistán|Vanuatu|Vaticano|Venezuela|Vietnam|
Yemen|Yibuti|Zambia|Zimbabue""".replace("\n", "").split("|")

REGIONES_SITIO = ["Andina", "Asia", "Asia Central", "Asia Oriental",
                  "Asia del Sur", "Caribe", "Centroamérica", "Cono Sur",
                  "Cáucaso", "Europa", "Europa Occidental", "Europa del Este",
                  "Europa del Norte", "Europa del Sur", "Las Américas", "Mundo",
                  "Norte de África", "Oceanía", "Oriente Medio", "Región Norte",
                  "Sudeste Asiático", "África", "África Austral",
                  "África Central", "África Occidental", "África Oriental"]

# Como llama la cabecera del motor (prompts/00-base.md) a lo que el sitio
# llama de otra forma.
EN_LA_CABECERA = {"region andina": "Andina", "latinoamerica": "Las Américas",
                  "america latina": "Las Américas", "latam": "Las Américas",
                  "america": "Las Américas", "estados unidos": "EE. UU.",
                  "eeuu": "EE. UU.", "ee.uu": "EE. UU.", "ee. uu.": "EE. UU.",
                  "holanda": "Países Bajos", "arabia saudita": "Arabia Saudí"}

# Nombres que en un TITULAR casi nunca son el pais: Georgia es tambien un
# estado de EE. UU., Granada una ciudad española, Chad un nombre de pila. En la
# cabecera si valen, porque ahi el motor ya decidio que es un pais.
AMBIGUOS_EN_TITULAR = {"Georgia", "Granada", "Chad", "Dominica"}

# Lo que en un titular dice el pais sin nombrarlo. «Mundo» no esta: «el mundo»
# sale en cualquier frase.
EN_EL_TITULAR = {"estados unidos": "EE. UU.", "ee. uu.": "EE. UU.",
                 "eeuu": "EE. UU.", "ee.uu": "EE. UU.", "washington": "EE. UU.",
                 "holanda": "Países Bajos", "arabia saudita": "Arabia Saudí",
                 "emiratos": "Emiratos Árabes Unidos", "caracas": "Venezuela",
                 "pdvsa": "Venezuela", "bcv": "Venezuela",
                 "union europea": "Europa", "eurozona": "Europa",
                 "zona euro": "Europa", "oriente medio": "Oriente Medio",
                 "europa": "Europa", "asia": "Asia", "africa": "África",
                 "caribe": "Caribe", "centroamerica": "Centroamérica"}


def _plano(s):
    s = unicodedata.normalize("NFKD", str(s).lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def temas(titulo, cuerpo, maximo=3):
    """Los temas del sitio que pegan, ordenados por cuanto pegan."""
    # El titulo pesa el triple: si algo esta en el titular, es de lo que va la
    # pieza. En el cuerpo cualquier nota de economia menciona medio diccionario.
    texto = _plano(titulo + " ") * 3 + _plano(cuerpo)
    puntuados = []
    for nombre, patron in TABLA:
        # El limite va SOLO al principio. Los patrones son raices a proposito
        # ("petrole" tiene que casar con "petroleras"), asi que cerrar por
        # detras los romperia. Abrir por delante, en cambio, es imprescindible:
        # sin esto "morosidad" casaba con "oro" y una nota sobre el credito
        # bancario en Brasil se clasificaba como mineria.
        golpes = len(re.findall(r"\b(?:" + patron + r")", texto))
        if golpes:
            puntuados.append((golpes, nombre))
    if not puntuados:
        # Nunca dejar una pieza sin tema: sin tema no sale en ninguna seccion y
        # se queda invisible aunque este publicada.
        return ["Macroeconomía"]
    orden = {n: i for i, (n, _) in enumerate(TABLA)}
    puntuados.sort(key=lambda x: (-x[0], orden[x[1]]))
    return [n for _, n in puntuados[:maximo]]


def lugares(cabecera, titulo="", cuerpo="", maximo=3):
    """Lugares del sitio, primero los que declara la propia pieza.

    La cabecera que escribe el motor ya trae el pais entre corchetes
    ("[Noticia] [Latinoamerica] [Region Andina] [Venezuela] [Economia]"). Eso es
    mas fiable que rastrear el cuerpo, donde aparecen paises de pasada.

    EL ORDEN: paises de la cabecera, paises del titular y, solo si no hay
    ningun pais, la region (de la cabecera o del titular). Una nota de
    Venezuela no necesita ademas «Las Américas»; una sobre Europa en general
    si necesita «Europa», que es mejor que nada.
    """
    paises = {_plano(p): p for p in PAISES_SITIO}
    regiones = {_plano(r): r for r in REGIONES_SITIO}

    de_pais, de_region = [], []

    def apuntar(nombre):
        destino = de_region if nombre in REGIONES_SITIO else de_pais
        if nombre not in destino:
            destino.append(nombre)

    for etiqueta in re.findall(r"\[([^\]]+)\]", cabecera or ""):
        clave = _plano(etiqueta).strip()
        nombre = paises.get(clave) or regiones.get(clave) or EN_LA_CABECERA.get(clave)
        if nombre:
            apuntar(nombre)

    # El titular se mira siempre por si nombra OTRO pais (la venta de
    # combustible de EE. UU. a España llevaba cabecera «[Mundo]» y nada mas).
    # Se mira el titular, no el cuerpo: en el cuerpo salen paises de contexto
    # que no son el sitio de la noticia. De mas largo a mas corto y borrando lo
    # que ya caso, para que «Papúa Nueva Guinea» no cuente tambien como Guinea.
    plano = " %s " % _plano(titulo)
    claves = {k: v for k, v in paises.items() if v not in AMBIGUOS_EN_TITULAR}
    claves.update(EN_EL_TITULAR)
    for clave in sorted(claves, key=len, reverse=True):
        patron = r"(?<![\w.])" + re.escape(clave) + r"(?![\w])"
        if re.search(patron, plano):
            apuntar(claves[clave])
            plano = re.sub(patron, " ", plano)

    return (de_pais or de_region)[:maximo]
