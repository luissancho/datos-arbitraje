"""La descarga respeta robots.txt, se para ante una barrera y no guarda basura."""

import csv
import io
import urllib.error

import pytest

from arbitraje import descarga
from arbitraje.descarga import (
    AGENTE,
    PAUSA_MINIMA_S,
    BarreraDetectada,
    ContenidoInesperado,
    NoPermitidoPorRobots,
    descargar,
    parece_barrera,
    permitido_por_robots,
)
from arbitraje.manifiesto import CABECERA, FuenteNoAutorizada

LINEA_CABECERA = ",".join(CABECERA)
URL = "https://ejemplo.test/datos/a.csv"
ROBOTS = "https://ejemplo.test/robots.txt"
CSV_BUENO = b"Div,Date\nSP1,01/01/01\n"


class Respuesta:
    def __init__(self, estado=200, cuerpo=b"", cabeceras=None):
        self.status = estado
        self.headers = cabeceras or {}
        self._cuerpo = cuerpo

    def read(self):
        return self._cuerpo

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


class Red:
    """Sustituto de urlopen: responde según la URL y cuenta las llamadas."""

    def __init__(self, respuestas):
        self.respuestas = respuestas
        self.llamadas = []
        self.agentes = []

    def __call__(self, peticion, timeout=None):
        self.llamadas.append(peticion.full_url)
        self.agentes.append(peticion.get_header("User-agent"))
        respuesta = self.respuestas[peticion.full_url]
        if isinstance(respuesta, Exception):
            raise respuesta
        return respuesta

    def veces(self, url):
        return self.llamadas.count(url)


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.setattr(descarga, "_robots", {})
    monkeypatch.setattr(descarga, "_ultima_peticion", {})
    datos = tmp_path / "datos"
    datos.mkdir()
    manifiesto = datos / "manifest.csv"
    manifiesto.write_text(LINEA_CABECERA + "\n", encoding="utf-8")
    fuentes = datos / "fuentes.csv"
    fuentes.write_text(
        "fuente,sitio,condiciones_url,fecha_lectura,robots,origen,veredicto,nota\n"
        "prueba,https://ejemplo.test,https://ejemplo.test/t,2026-12-08,permite,propio,permitido,\n"
        "dudosa,https://ejemplo.test,,,,propio,pendiente,\n",
        encoding="utf-8",
    )
    pausas = []
    return {
        "raiz": tmp_path,
        "manifiesto": manifiesto,
        "fuentes": fuentes,
        "destino": datos / "raw" / "prueba" / "a.csv",
        "pausas": pausas,
        "dormir": pausas.append,
    }


def _descargar(repo, red, fuente="prueba", tipo="csv", url=URL, destino=None):
    return descargar(
        url,
        destino or repo["destino"],
        fuente=fuente,
        licencia="libre",
        tipo=tipo,
        abrir=red,
        dormir=repo["dormir"],
        manifiesto=repo["manifiesto"],
        fuentes=repo["fuentes"],
        raiz=repo["raiz"],
    )


def _sin_anotar(repo):
    return repo["manifiesto"].read_text(encoding="utf-8").splitlines() == [LINEA_CABECERA]


def test_barrera_con_estado_200_no_guarda_nada(repo):
    red = Red({
        ROBOTS: Respuesta(404),
        URL: Respuesta(200, b"<html><title>Just a moment...</title></html>"),
    })
    with pytest.raises(BarreraDetectada):
        _descargar(repo, red)
    assert not repo["destino"].exists()
    assert _sin_anotar(repo)


@pytest.mark.parametrize("estado", [403, 429, 503])
def test_barrera_no_se_reintenta(repo, estado):
    red = Red({ROBOTS: Respuesta(404), URL: Respuesta(estado, b"no")})
    with pytest.raises(BarreraDetectada):
        _descargar(repo, red)
    assert red.veces(URL) == 1
    assert not repo["destino"].exists()


def test_barrera_que_llega_como_error_http(repo):
    error = urllib.error.HTTPError(URL, 429, "Too Many Requests", {}, io.BytesIO(b""))
    red = Red({ROBOTS: Respuesta(404), URL: error})
    with pytest.raises(BarreraDetectada):
        _descargar(repo, red)
    assert red.veces(URL) == 1


def test_html_inesperado(repo):
    red = Red({ROBOTS: Respuesta(404), URL: Respuesta(200, b"<html>404</html>")})
    with pytest.raises(ContenidoInesperado):
        _descargar(repo, red)
    assert not repo["destino"].exists()
    assert _sin_anotar(repo)


def test_fichero_que_no_existe_en_el_servidor(repo):
    red = Red({ROBOTS: Respuesta(404), URL: Respuesta(404, b"")})
    with pytest.raises(ContenidoInesperado):
        _descargar(repo, red)
    assert not repo["destino"].exists()


def test_robots_prohibe_y_no_se_pide(repo):
    red = Red({ROBOTS: Respuesta(200, b"User-agent: *\nDisallow: /datos/\n"), URL: Respuesta(200, CSV_BUENO)})
    with pytest.raises(NoPermitidoPorRobots):
        _descargar(repo, red)
    assert red.veces(URL) == 0


def test_fuente_pendiente_no_se_pide(repo):
    red = Red({ROBOTS: Respuesta(404), URL: Respuesta(200, CSV_BUENO)})
    with pytest.raises(FuenteNoAutorizada):
        _descargar(repo, red, fuente="dudosa")
    assert red.llamadas == []


def test_descarga_correcta_queda_en_el_manifiesto(repo):
    red = Red({ROBOTS: Respuesta(200, b"User-agent: *\nDisallow: /privado/\n"), URL: Respuesta(200, CSV_BUENO)})
    fila = _descargar(repo, red)
    assert repo["destino"].read_bytes() == CSV_BUENO
    assert fila["url"] == URL and fila["fuente"] == "prueba"
    with repo["manifiesto"].open(encoding="utf-8", newline="") as f:
        assert len(list(csv.DictReader(f))) == 1
    assert set(red.agentes) == {AGENTE}


def test_pausa_entre_peticiones_al_mismo_servidor(repo):
    otra = "https://ejemplo.test/datos/b.csv"
    red = Red({ROBOTS: Respuesta(404), URL: Respuesta(200, CSV_BUENO), otra: Respuesta(200, CSV_BUENO)})
    _descargar(repo, red)
    _descargar(repo, red, url=otra, destino=repo["destino"].with_name("b.csv"))
    assert sum(repo["pausas"]) >= PAUSA_MINIMA_S
    assert red.veces(ROBOTS) == 1


def test_contenido_nuevo_conserva_la_copia_anterior(repo):
    red = Red({ROBOTS: Respuesta(404), URL: Respuesta(200, CSV_BUENO)})
    _descargar(repo, red)
    red.respuestas[URL] = Respuesta(200, CSV_BUENO + b"SP1,02/01/01\n")
    fila = _descargar(repo, red)
    assert fila["notas"].startswith("sustituye a ")
    copias = [p for p in repo["destino"].parent.iterdir() if p != repo["destino"]]
    assert [p.read_bytes() for p in copias] == [CSV_BUENO]


def test_parece_barrera():
    assert parece_barrera(200, {"cf-mitigated": "challenge"}, b"") is True
    assert parece_barrera(200, {}, b"<html>Please verify you are human</html>") is True
    assert parece_barrera(200, {}, CSV_BUENO) is False
    assert parece_barrera(200, {}, b"<html><body>Ficha del partido</body></html>") is False


def test_permitido_por_robots():
    robots = "User-agent: *\nDisallow: /datos/\n"
    assert permitido_por_robots("https://ejemplo.test/datos/a.csv", robots) is False
    assert permitido_por_robots("https://ejemplo.test/libre/a.csv", robots) is True
    assert permitido_por_robots("https://ejemplo.test/datos/a.csv", "") is True


def test_cabeceras_se_envian_y_no_se_anotan(repo):
    class RedConCabeceras(Red):
        def __call__(self, peticion, timeout=None):
            self.ultima = dict(peticion.header_items())
            return super().__call__(peticion, timeout)

    red = RedConCabeceras({ROBOTS: Respuesta(404), URL: Respuesta(200, CSV_BUENO)})
    descargar(
        URL, repo["destino"], fuente="prueba", licencia="libre", tipo="csv",
        cabeceras={"x-clave": "secreto-123"}, abrir=red, dormir=repo["dormir"],
        manifiesto=repo["manifiesto"], fuentes=repo["fuentes"], raiz=repo["raiz"],
    )
    assert "secreto-123" in red.ultima.values()
    assert "secreto-123" not in repo["manifiesto"].read_text(encoding="utf-8")


def test_validar_rechaza_y_no_guarda(repo):
    def validar(cuerpo):
        raise ValueError("respuesta con errores")

    red = Red({ROBOTS: Respuesta(404), URL: Respuesta(200, CSV_BUENO)})
    with pytest.raises(ValueError):
        descargar(
            URL, repo["destino"], fuente="prueba", licencia="libre", tipo="csv",
            validar=validar, abrir=red, dormir=repo["dormir"],
            manifiesto=repo["manifiesto"], fuentes=repo["fuentes"], raiz=repo["raiz"],
        )
    assert not repo["destino"].exists()
    assert _sin_anotar(repo)


def test_fuente_sin_robots_no_pide_robots_txt(repo):
    with repo["fuentes"].open("a", encoding="utf-8") as f:
        f.write("api,https://ejemplo.test,https://ejemplo.test/t,2026-12-08,no aplica,licenciado,permitido con condiciones,\n")
    red = Red({URL: Respuesta(200, b'{"response": []}')})
    _descargar(repo, red, fuente="api", tipo="json")
    assert red.veces(ROBOTS) == 0 and red.veces(URL) == 1
