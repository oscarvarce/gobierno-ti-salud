import shutil
from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest

from gobierno_ti.__main__ import main
from gobierno_ti.indicadores import calcular
from gobierno_ti.informe import generar
from gobierno_ti.modelo import DatoInvalido, cargar, nivel_riesgo
from gobierno_ti.reglas import evaluar

DATOS = Path(__file__).parent.parent / "datos"


@pytest.fixture
def registros():
    return cargar(DATOS)


@pytest.fixture
def copia(tmp_path):
    return Path(shutil.copytree(DATOS, tmp_path / "datos"))


def encontrados(r):
    return {(h.regla, h.referencia) for h in evaluar(r)}


@pytest.mark.parametrize("puntaje,nivel", [(1, "bajo"), (7, "bajo"), (8, "medio"), (14, "medio"), (15, "alto"), (25, "alto")])
def test_limites_de_nivel(puntaje, nivel):
    assert nivel_riesgo(puntaje) == nivel


def test_hallazgos_del_ejemplo(registros):
    assert encontrados(registros) == {
        ("RIE-1", "R07"), ("RIE-2", "R03"), ("CTL-1", "6.3"), ("CTL-2", "8.30"),
        ("RES-2", "A03"), ("RES-2", "A04"), ("RES-3", "A02"), ("ACT-1", "A04"),
        ("INC-1", "I03"), ("PRY-1", "P01"), ("PRY-1", "P03"),
    }


def test_los_hallazgos_mayores_van_primero(registros):
    gravedades = [h.gravedad for h in evaluar(registros)]
    assert gravedades == sorted(gravedades, key=lambda g: g != "mayor")


def test_detecta_respaldo_faltante(registros):
    r = replace(registros, respaldos=[b for b in registros.respaldos if b.activo != "A01"])
    assert ("RES-1", "A01") in encontrados(r)


def test_prueba_de_restauracion_en_el_limite(registros):
    b = registros.respaldos[0]
    limite = replace(b, ultima_prueba=date(2026, 10, 1))  # exactamente 90 días
    vencida = replace(b, ultima_prueba=date(2026, 9, 30))
    assert ("RES-2", "A01") not in encontrados(replace(registros, respaldos=[limite]))
    assert ("RES-2", "A01") in encontrados(replace(registros, respaldos=[vencida]))


def test_compromiso_vencido(registros):
    riesgo = replace(registros.riesgos[2], fecha_compromiso=date(2026, 1, 1))
    assert ("RIE-2", "R03") in encontrados(replace(registros, riesgos=[riesgo]))


def test_detecta_referencias_rotas(registros):
    riesgo = replace(registros.riesgos[0], activo="A99", controles=("9.99",))
    detalles = [h.detalle for h in evaluar(replace(registros, riesgos=[riesgo])) if h.regla == "REF"]
    assert len(detalles) == 2


def test_indicadores_del_ejemplo(registros):
    valores = {i.nombre: i.valor for i in calcular(registros)}
    assert valores == {
        "Controles demostrables": "50%",
        "Riesgos residuales altos": "1",
        "Sistemas críticos recuperables": "40%",
        "Incidentes resueltos a tiempo": "80%",
        "Presupuesto ejecutado": "21%",
    }


def test_indicadores_sin_datos_no_fallan(registros):
    vacio = replace(registros, activos=[], riesgos=[], controles=[], respaldos=[], incidentes=[], proyectos=[])
    assert len(calcular(vacio)) == 5
    assert evaluar(vacio) == []


@pytest.mark.parametrize("archivo,antes,despues,mensaje", [
    ("riesgos.csv", "deja sin historia clínica a la institución,4,5", "deja sin historia clínica a la institución,9,5", "fila 2"),
    ("activos.csv", "aplicacion,alta", "aplicacion,altísima", "no es válido"),
    ("incidentes.csv", "2026-10-03T12:40", "2026-10-02T12:40", "cierre es anterior"),
])
def test_rechaza_datos_invalidos(copia, archivo, antes, despues, mensaje):
    ruta = copia / archivo
    texto = ruta.read_text(encoding="utf-8")
    assert antes in texto
    ruta.write_text(texto.replace(antes, despues, 1), encoding="utf-8")
    with pytest.raises(DatoInvalido, match=mensaje):
        cargar(copia)


def test_el_tablero_escapa_html(registros):
    riesgo = replace(registros.riesgos[0], descripcion="<script>alert(1)</script>")
    r = replace(registros, riesgos=[riesgo])
    html = generar(r, calcular(r), evaluar(r))
    assert "<script>" not in html
    assert "&lt;script&gt;" in html


def test_codigos_de_salida(tmp_path):
    salida = tmp_path / "t.html"
    base = ["--datos", str(DATOS), "--salida", str(salida)]
    assert main(base) == 0
    assert salida.exists()
    assert main([*base, "--estricto"]) == 1
    assert main(["--datos", str(tmp_path / "nada"), "--salida", str(salida)]) == 2
