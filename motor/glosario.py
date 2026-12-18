r"""Las siglas se desarrollan la primera vez: «Banco Central de Venezuela (BCV)».

    from motor import glosario
    cuerpo = glosario.desarrollar(cuerpo)

POR QUE

Auditoria SEO de Jungle, diciembre de 2026: OFAC, SUDEBAN o IGTF a secas son
opacos para un lector nuevo y para los buscadores con IA, que necesitan saber
de que entidad se habla. La regla de la casa desde entonces: primera mencion,
nombre completo y la sigla entre parentesis; a partir de ahi, solo la sigla.

POR QUE ES CODIGO Y NO SOLO PROMPT

Es mecanico y el prompt lo cumple «casi siempre», que es como acabaron
publicadas seis piezas con guiones largos el 25/08/2026. El prompt lo pide
para que el modelo escriba bien la frase; el codigo lo asegura.

EL GLOSARIO es la base que propuso Jungle con dos correcciones que se hicieron
al revisarlo el 18/12/2026:
  - CEPAL es «para America Latina Y EL CARIBE»; la lamina lo dejaba a medias.
  - SENIAT decia «Adm.»: un nombre oficial no se abrevia.
Lo valida Saul. Para añadir una sigla, una linea mas aqui.
"""

import re

GLOSARIO = {
    "BCV": "Banco Central de Venezuela",
    "BVC": "Bolsa de Valores de Caracas",
    "PDVSA": "Petróleos de Venezuela, S.A.",
    "FMI": "Fondo Monetario Internacional",
    "SENIAT": "Servicio Nacional Integrado de Administración Aduanera y Tributaria",
    "CEPAL": "Comisión Económica para América Latina y el Caribe",
    "SUDEBAN": "Superintendencia de las Instituciones del Sector Bancario",
    "OPEP": "Organización de Países Exportadores de Petróleo",
    "OFAC": "Oficina de Control de Activos Extranjeros",
    "IGTF": "Impuesto a las Grandes Transacciones Financieras",
}


def _sigla(sigla):
    # Ni dentro de otra palabra ni como parte de «OPEP+», que es otra cosa
    # (la OPEP ampliada) y no se desarrolla igual.
    return re.compile(r"(?<![\w(])" + sigla + r"(?![\w+\-])")


def desarrollar(texto):
    """Desarrolla en el texto la primera mencion de cada sigla del glosario.

    - Si el nombre completo ya aparece antes que la sigla, no se repite: se
      le añade la sigla entre parentesis, si luego se usa y aun no la lleva.
    - Si solo aparece la sigla, su primera aparicion pasa a «Nombre (SIGLA)».
    - Una sigla que ya va entre parentesis se deja: la frase la explica de
      otra forma («la oficina del Tesoro (OFAC)»).
    """
    for sigla, nombre in GLOSARIO.items():
        patron = _sigla(sigla)
        m_sigla = patron.search(texto)
        m_nombre = re.search(re.escape(nombre), texto, re.IGNORECASE)
        if m_nombre and (not m_sigla or m_nombre.start() < m_sigla.start()):
            ya = texto[m_nombre.end():m_nombre.end() + len(sigla) + 3]
            if m_sigla and not ya.lstrip().startswith("(" + sigla):
                texto = (texto[:m_nombre.end()] + " (%s)" % sigla
                         + texto[m_nombre.end():])
            continue
        if m_sigla:
            texto = (texto[:m_sigla.start()] + "%s (%s)" % (nombre, sigla)
                     + texto[m_sigla.end():])
    return texto


def para_el_prompt():
    """El glosario como lo lee el redactor."""
    return "\n".join("- %s: %s (%s)" % (s, n, s) for s, n in GLOSARIO.items())
