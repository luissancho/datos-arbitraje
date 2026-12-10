"""Corrección por comparaciones múltiples: Holm, Benjamini-Hochberg y contrastes sin valor p."""

import pytest

from arbitraje.correccion import benjamini_hochberg, extremos_necesarios, holm


def test_holm():
    assert holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])


def test_benjamini_hochberg():
    assert benjamini_hochberg([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.04, 0.04])


def test_un_contraste_sin_valor_p_no_cuenta_en_la_familia():
    """Un descriptivo no agranda la familia: con él dentro, 0,01 pasaría a 0,03 y no a 0,02."""
    assert benjamini_hochberg([0.01, None, 0.04]) == [pytest.approx(0.02), None, pytest.approx(0.04)]
    assert holm([0.01, None, 0.04]) == [pytest.approx(0.02), None, pytest.approx(0.04)]


def test_un_nan_cuenta_como_sin_valor_p():
    assert benjamini_hochberg([0.01, float("nan"), 0.04]) == [
        pytest.approx(0.02),
        None,
        pytest.approx(0.04),
    ]


def test_una_familia_sin_ningun_valor_p_queda_vacia():
    assert holm([None, None]) == [None, None]
    assert benjamini_hochberg([]) == []


def test_extremos_necesarios_en_el_control_europeo():
    """Con 35 comparables el valor p no baja de 1/36: uno solo no basta entre cinco contrastes."""
    assert extremos_necesarios([35, 33, 35, 35, 35]) == 3
    assert extremos_necesarios([35] * 6) == 4


def test_extremos_necesarios_si_no_se_puede_rechazar():
    assert extremos_necesarios([8]) is None
    assert extremos_necesarios([]) is None


def test_con_un_solo_contraste_y_comparables_de_sobra_basta_uno():
    assert extremos_necesarios([35]) == 1


def test_extremos_necesarios_se_niega_si_ser_el_segundo_ya_basta():
    # Con 39 comparables el segundo más extremo tiene 2/40, que no baja de 0,05; con 40, 2/41 sí.
    assert extremos_necesarios([39]) == 1
    with pytest.raises(ValueError, match="segundo"):
        extremos_necesarios([35, 40])
