import pytest

from backend.services.myinvestor_import import (
    _classify_tx,
    _parse_date,
    _parse_number,
    parse_file,
)


@pytest.mark.parametrize("raw,expected", [
    ("1.234,56", 1234.56),
    ("1,234.56", 1234.56),
    ("1234,56", 1234.56),
    ("€ 1.200,00", 1200.0),
    ("12,5 %", 12.5),
    (7, 7.0),
    ("", None),
    ("n/a", None),
    ("abc", None),
    (None, None),
])
def test_parse_number(raw, expected):
    assert _parse_number(raw) == expected


def test_parse_date_formats():
    assert str(_parse_date("2024-03-05")) == "2024-03-05"
    assert str(_parse_date("05/03/2024")) == "2024-03-05"
    assert _parse_date("") is None
    assert _parse_date("no-fecha") is None


@pytest.mark.parametrize("raw,expected", [
    ("Compra", "buy"),
    ("Suscripción", "buy"),
    ("Buy", "buy"),
    ("Venta", "sell"),
    ("Reembolso", "sell"),
    ("Sell", "sell"),
    ("Dividendo", "dividend"),
])
def test_classify_tx(raw, expected):
    assert _classify_tx(raw) == expected


def test_parse_positions_csv_european_format():
    csv = (
        "Nombre;ISIN;Participaciones;Valor liquidativo;Importe invertido\n"
        "Fondo A;es0000000001;10,5;120,00;1.000,00\n"
    ).encode("utf-8")
    out = parse_file("cartera.csv", csv)
    assert out["kind"] == "positions"
    pos = out["positions"][0]
    assert pos["isin"] == "ES0000000001"
    assert pos["quantity"] == 10.5
    assert pos["market_value"] == 1260.0
    assert pos["avg_price"] == pytest.approx(1000 / 10.5, rel=1e-5)
    assert pos["kind"] == "fund"
    assert pos["currency"] == "EUR"


def test_parse_transactions_csv():
    csv = (
        "Fecha;Tipo;Producto;ISIN;Participaciones;Importe\n"
        "05/03/2024;Compra;Fondo A;ES0000000001;2;200,00\n"
        "06/03/2024;Venta;Fondo A;ES0000000001;1;100,00\n"
    ).encode("utf-8")
    out = parse_file("movs.csv", csv)
    assert out["kind"] == "transactions"
    assert [t["tx_type"] for t in out["transactions"]] == ["buy", "sell"]
    assert out["transactions"][0]["amount"] == 200.0


def test_empty_file_warns():
    out = parse_file("x.csv", b"Foo;Bar\n;\n")
    assert out["positions"] == []
    assert out["warnings"]
