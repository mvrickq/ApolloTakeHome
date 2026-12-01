import sqlite3

class VehicleDatabase:
    # prepare the vehicle database
    def __init__(self, database_path):  # self = this repository, database_path = the SQLite file to use
        '''
        store the database path and creates the vehicles table if needed.
        '''
        self.database_path = database_path
        connection = self.connect()
        try:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS vehicles (
                    vin TEXT NOT NULL COLLATE NOCASE PRIMARY KEY,
                    manufacturer_name TEXT NOT NULL,
                    description TEXT NOT NULL,
                    horse_power INTEGER NOT NULL,
                    model_name TEXT NOT NULL,
                    model_year INTEGER NOT NULL,
                    purchase_price TEXT NOT NULL,
                    fuel_type TEXT NOT NULL
                )
            """)
            connection.commit()
        finally:
            connection.close()

    # open database connection
    def connect(self):  # self = this repository
        '''
        connecsts to the saved SQLite path and configures rows so their columns can be read by name
        returns: open SQLite connection
        '''
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    # read all rows from the vehicles table
    def list_vehicles(self):  # self = this repository
        '''
        reads vehicles in SQLite row order and converts each row to a dictionary
        returns: a list of vehicle dictionaries, or an empty list if the table is empty
        '''
        connection = self.connect()
        try:
            rows = connection.execute("SELECT * FROM vehicles ORDER BY rowid")
            vehicles = []
            for row in rows:
                vehicles.append(dict(row))
            return vehicles
        finally:
            connection.close()

    # look up saved vehicle by VIN
    def get_vehicle(self, vin):  # self = this repository, vin = the VIN to look up
        '''
        reads the row with the matching VIN. The lookup ignores letter case
        returns: a vehicle dictionary, or None if no row matches
        '''
        connection = self.connect()
        try:
            row = connection.execute(
                "SELECT * FROM vehicles WHERE vin = ?", (vin,)
            ).fetchone()
            if row is None:
                return None
            return dict(row)
        finally:
            connection.close()

    # insert vehicle into the database
    def create_vehicle(self, vehicle):  # self = this repository, vehicle = the seven validated fields plus the generated VIN
        '''
        writes the supplied fields and reads back the row SQLite created.
        returns: saved vehicle as a dictionary, including server-generated VIN.
        '''

        connection = self.connect()
        try:
            row = connection.execute("""
                INSERT INTO vehicles (
                    vin, manufacturer_name, description, horse_power,
                    model_name, model_year, purchase_price, fuel_type
                ) VALUES (
                    :vin, :manufacturer_name, :description, :horse_power,
                    :model_name, :model_year, :purchase_price, :fuel_type
                ) RETURNING *
            """, vehicle).fetchone()
            connection.commit()
            return dict(row)
        finally:
            connection.close()

    # update stored vehicle fields
    def update_vehicle(self, vin, vehicle):  # self = this repository, vin = the VIN to look up, vehicle = the validated vehicle fields
        '''
        Uses VIN to find the row and replaces editable fields while keeping its og VIN
        returns: updated vehicle as a dictionary or None if no row matches
        '''
        parameters = dict(vehicle)
        parameters["lookup_vin"] = vin
        connection = self.connect()
        try:
            row = connection.execute("""
                UPDATE vehicles SET
                    manufacturer_name = :manufacturer_name,
                    description = :description,
                    horse_power = :horse_power,
                    model_name = :model_name,
                    model_year = :model_year,
                    purchase_price = :purchase_price,
                    fuel_type = :fuel_type
                WHERE vin = :lookup_vin
                RETURNING *
            """, parameters).fetchone()
            connection.commit()
            if row is None:
                return None
            return dict(row)
        finally:
            connection.close()

    # delete vehicle from the database
    def delete_vehicle(self, vin):  # self = this repository, vin = the VIN to look up
        '''
        delets the row with the given VIN and checks how many rows were removed
        returns: true if a vehicle was deleted otherwise false
        '''
        connection = self.connect()
        try:
            result = connection.execute("DELETE FROM vehicles WHERE vin = ?", (vin,))
            connection.commit()
            return result.rowcount == 1
        finally:
            connection.close()