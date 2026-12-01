from uuid import UUID
import pytest
from app.app import create_app

# give each test a client connected to a fresh database
@pytest.fixture
def api(tmp_path):  # tmp_path = a temporary directory
    app = create_app(tmp_path / "vehicles.db")
    app.config["TESTING"] = True
    return app.test_client()


# build a fresh request body for each test
@pytest.fixture
def car():  # no parameters
    '''
    builds the seven fields a client sends when creating a vehicle.
    returns: dictionary that the test can edit.
    '''
    return {
        "manufacturer_name": "Honda",
        "description": "SUV",
        "horse_power": 150,
        "model_name": "Pilot",
        "model_year": 2025,
        "purchase_price": "30000.50",
        "fuel_type": "gasoline",
    }


# check what a client sees before adding any vehicles
def test_get_all_empty(api):
    response = api.get("/vehicle")

    assert response.status_code == 200
    assert response.get_json() == []


# check that post generates a vin and saves the vehicle
def test_post_creates_vehicle(api, car):
    response = api.post("/vehicle", json=car)

    assert response.status_code == 201
    saved = response.get_json()
    assert UUID(saved["vin"]).version == 4

    expected = car.copy()
    expected["vin"] = saved["vin"]
    assert saved == expected

    # check the vehicle was actually saved
    inventory = api.get("/vehicle")
    assert inventory.status_code == 200
    assert inventory.get_json() == [expected]


# check that get by vin returns the saved vehicle
def test_get_vehicle_by_vin(api, car):
    created = api.post("/vehicle", json=car)
    assert created.status_code == 201
    saved = created.get_json()

    response = api.get(f"/vehicle/{saved['vin']}")

    assert response.status_code == 200
    assert response.get_json() == saved


# check that put updates the vehicle without changing its vin
def test_put_updates_vehicle(api, car):
    created = api.post("/vehicle", json=car)
    assert created.status_code == 201
    vin = created.get_json()["vin"]
    path = f"/vehicle/{vin}"

    car["horse_power"] = 200
    car["description"] = "updated suv"
    response = api.put(path, json=car)

    assert response.status_code == 200
    updated = response.get_json()
    assert updated["vin"] == vin
    assert updated["horse_power"] == 200
    assert updated["description"] == "updated suv"

    # check the update was saved in the database
    lookup = api.get(path)
    assert lookup.status_code == 200
    assert lookup.get_json() == updated


# check that delete removes the vehicle and returns no body
def test_delete_vehicle(api, car):
    created = api.post("/vehicle", json=car)
    assert created.status_code == 201
    vin = created.get_json()["vin"]
    path = f"/vehicle/{vin}"

    response = api.delete(path)

    assert response.status_code == 204
    assert response.data == b""

    # check the deleted vehicle is no longer available
    lookup = api.get(path)
    assert lookup.status_code == 404
    assert api.get("/vehicle").get_json() == []



# check that vin lookup ignores uppercase and lowercase differences
def test_get_vehicle_with_uppercase_vin(api, car):
    created = api.post("/vehicle", json=car)
    assert created.status_code == 201
    saved = created.get_json()

    response = api.get(f"/vehicle/{saved['vin'].upper()}")

    assert response.status_code == 200
    assert response.get_json() == saved


# check that a missing vin returns not found
@pytest.mark.parametrize("method", ["get", "put", "delete"])
def test_unknown_vin_returns_404(api, car, method):
    path = "/vehicle/unknown-vin"

    if method == "put":
        response = api.put(path, json=car)
    elif method == "delete":
        response = api.delete(path)
    else:
        response = api.get(path)

    assert response.status_code == 404
    assert response.get_json()["error"]


# check that a request with the wrong content-type is rejected
@pytest.mark.parametrize("method", ["post", "put"])
def test_wrong_content_type_returns_400(api, method):
    if method == "post":
        response = api.post("/vehicle", data="hello", content_type="text/plain")
    else:
        response = api.put("/vehicle/unknown-vin", data="hello", content_type="text/plain")

    assert response.status_code == 400
    assert response.get_json()["error"]


# check that unfinished json returns a parsing error
@pytest.mark.parametrize("method", ["post", "put"])
def test_invalid_json_returns_400(api, method):
    if method == "post":
        response = api.post("/vehicle", data='{"model_year":', content_type="application/json")
    else:
        response = api.put("/vehicle/unknown-vin", data='{"model_year":', content_type="application/json")

    assert response.status_code == 400
    assert response.get_json()["error"]


# check that valid json must contain an object
@pytest.mark.parametrize("body", ["[]", "null", '"hello"'])
def test_non_object_json_returns_400(api, body):
    response = api.post("/vehicle", data=body, content_type="application/json")

    assert response.status_code == 400
    assert response.get_json()["error"]


# check validation rules by changing one field per case
@pytest.mark.parametrize("field, value", [
    ("horse_power", "158"),
    ("horse_power", True),
    ("horse_power", -1),
    ("model_year", None),
    ("manufacturer_name", "   "),
    ("vin", "client-chosen-vin"),
    ("color", "blue"),
    ("purchase_price", "-2.50"),
])
def test_invalid_field_returns_422_without_saving(api, car, field, value):
    car[field] = value

    response = api.post("/vehicle", json=car)

    assert response.status_code == 422
    assert field in response.get_json()["errors"]
    assert api.get("/vehicle").get_json() == []


# check that an incomplete put does not replace the original vehicle
def test_incomplete_put_keeps_original_vehicle(api, car):
    created = api.post("/vehicle", json=car)
    assert created.status_code == 201
    original = created.get_json()
    path = f"/vehicle/{original['vin']}"

    response = api.put(path, json={"horse_power": 800})

    assert response.status_code == 422
    assert "model_year" in response.get_json()["errors"]
    assert api.get(path).get_json() == original
