import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))
sys.path.append(str(Path(__file__).resolve().parents[1]))


def test_config_paths():
    import config
    assert config.CHURN_HORIZON_DAYS == 365
    assert config.RAW_CSV.name == "Amazon.csv"


def test_modules_import():
    import database, data_integration
    assert callable(database.get_engine)
    assert callable(data_integration.validate_raw)


def test_cleaning_contract():
    import pandas as pd
    import data_cleaning as dc
    raw = pd.DataFrame({
        "OrderID": ["A", "A", "B"], "OrderDate": ["2023-01-01"] * 3,
        "CustomerID": ["C1", "C1", "C2"], "ProductID": ["P"] * 3, "ProductName": ["x"] * 3,
        "Category": ["c"] * 3, "Brand": ["b"] * 3, "Quantity": [1, 1, 2],
        "UnitPrice": [10.0, 10.0, 5.0], "Discount": [0.0] * 3, "Tax": [1.0] * 3,
        "ShippingCost": [1.0] * 3, "TotalAmount": [12.0, 12.0, 12.0],
        "PaymentMethod": ["p"] * 3, "OrderStatus": ["Delivered"] * 3, "City": ["c"] * 3,
        "State": ["s"] * 3, "Country": ["u"] * 3, "SellerID": ["S"] * 3, "CustomerName": ["n"] * 3})
    clean, log = dc.clean(raw)
    assert len(clean) == 2                       # duplicate OrderID removed
    assert "customer_id" in clean.columns
    assert "customer_name" not in clean.columns


def test_rfm_values():
    import pandas as pd
    import segmentation as sg
    o = pd.DataFrame({"customer_id": ["A", "A", "B"],
                      "order_id": ["1", "2", "3"],
                      "order_date": pd.to_datetime(["2023-01-01", "2023-01-11", "2023-01-05"]),
                      "total_amount": [100.0, 50.0, 30.0]})
    r = sg.compute_rfm(o)                      # reference date = 2023-01-12
    assert r.loc["A", "recency"] == 1 and r.loc["A", "frequency"] == 2
    assert r.loc["A", "monetary"] == 150.0 and r.loc["B", "recency"] == 7
