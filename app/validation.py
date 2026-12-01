from decimal import Decimal, InvalidOperation

# initialize needed fields
txt_field = ("manufacturer_name", "description", "model_name", "fuel_type")
int_field = ("horse_power", "model_year")
allowed_fields = txt_field + int_field + ("purchase_price",)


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
