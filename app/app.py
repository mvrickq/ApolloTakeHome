
import json
import uuid
from decimal import Decimal, InvalidOperation
from flask import Flask, jsonify, request
from database.db import VehicleDatabase

# initialize needed fields
txt_field = ("manufacturer_name", "description", "model_name", "fuel_type")
int_field = ("horse_power", "model_year")
allowed_fields = txt_field + int_field + ("purchase_price",)


# reject number values that are invalid in json
def reject_non_json_number(value):
    '''
    rejects nan, infinity, and -infinity when reading the request body.
    returns: never returns because it raises valueerror.
    '''
    raise ValueError(f"{value} is not a valid json number.")


# check the vehicle fields before saving them
def validate_vehicle(data):
    '''
    checks seven editable fields and trims spaces from text values
    returns: dictionary of cleaned fields and errors.
    '''

    vehicle = {}
    errors = {}

    # server should generate vin, so only editable fields are allowed
    for field in data:
        if field not in allowed_fields:
            errors[field] = "error: vehicle field."

    # check the text fields
    for field in txt_field:
        value = data.get(field)

        if isinstance(value, str) and value.strip():
            vehicle[field] = value.strip()
        else:
            errors[field] = "field cannot be empty"

    # horsepower and model year must be integers that are zero or greater
    for field in int_field:
        value = data.get(field)

        if type(value) is int and value >= 0:
            vehicle[field] = value
        else:
            errors[field] = "must be a whole number zero or greater."

    # price can include cents but it must be finite and zero or greater
    try:
        price = Decimal(str(data.get("purchase_price")))

        if price.is_finite() and price >= 0:
            vehicle["purchase_price"] = str(price)
        else:
            errors["purchase_price"] = "price needs to be 0 or greater"
    except InvalidOperation:
        errors["purchase_price"] = "enter decimal amount."

    return vehicle, errors


# read and validate the vehicle from the request body
def read_vehicle():
    '''
    parses the request body and checks the seven editable vehicle fields.
    returns: (vehicle, none) on success, or (none, error_response) on failure.
    '''

    # check that the request is sent as json
    if not request.is_json:
        return None, (jsonify(error="content-type must be application/json."), 400)

    try:
        data = json.loads(
            request.get_data(),
            parse_float=Decimal,
            parse_constant=reject_non_json_number,
        )
    except (ValueError, InvalidOperation, RecursionError):
        return None, (jsonify(error="the body must contain valid json."), 400)

    # a vehicle must be a json object
    if not isinstance(data, dict):
        return None, (jsonify(error="a vehicle must be a json object."), 400)

    # check the vehicle fields
    vehicle, errors = validate_vehicle(data)

    if errors:
        return None, (jsonify(errors=errors), 422)

    return vehicle, None


# create the flask app and register its five routes
def create_app(database_path="vehicles.db"):  # database_path = the sqlite file to use
    '''
    connects routes to the vehicle repository
    returns: configured flask application
    '''
    app = Flask(__name__)
    repository = VehicleDatabase(database_path)
    app.json.compact = False  # display json with indentation and line breaks

    # get all vehicles
    @app.get("/vehicle")
    def list_vehicles():  # no parameters
        '''
        reads every saved vehicle from database
        returns: a json list and status 200 
                 empty database returns []
        '''
        vehicles = repository.list_vehicles()
        return jsonify(vehicles), 200

    # create a vehicle and assign its vin
    @app.post("/vehicle")
    def create_vehicle():  # no parameters, the vehicle comes from the request body
        '''
        validates vehicle generates vin and saves it
        returns: saved vehicle and 201 or a json error and 400 or 422
        '''
        vehicle, error = read_vehicle()
        if error is not None:
            return error

        vehicle["vin"] = str(uuid.uuid4())
        created_vehicle = repository.create_vehicle(vehicle)
        return jsonify(created_vehicle), 201

    # get one vehicle by vin
    @app.get("/vehicle/<vin>")
    def get_vehicle(vin):  # vin = the vehicle identifier from the url
        '''
        looks up the vehicle using its vin.
        returns: the vehicle and 200, or a json error and 404 if it is missing.
        '''
        vehicle = repository.get_vehicle(vin)
        if vehicle is None:
            return jsonify(error="vehicle not found."), 404

        return jsonify(vehicle), 200

    # update the editable fields of an existing vehicle
    @app.put("/vehicle/<vin>")
    def update_vehicle(vin):  # vin = the identifier of the vehicle to update
        '''
        validates replacement fields and updates vehicle at the url vin
        returns: updated vehicle and 200 or a json error and 400 422 or 404
        '''
        vehicle, error = read_vehicle()
        if error is not None:
            return error

        updated_vehicle = repository.update_vehicle(vin, vehicle)
        if updated_vehicle is None:
            return jsonify(error="vehicle not found."), 404

        return jsonify(updated_vehicle), 200

    # delete one vehicle by vin
    @app.delete("/vehicle/<vin>")
    def delete_vehicle(vin):  # vin = the identifier of the vehicle to delete
        '''
        deletes the vehicle with the given vin
        returns: empty body and 204 or json error and 404 if missing.
        '''
        deleted = repository.delete_vehicle(vin)
        if not deleted:
            return jsonify(error="vehicle not found."), 404

        return "", 204

    return app
