import os
from app.app import create_app

if __name__ == "__main__":
    project_folder = os.path.dirname(os.path.abspath(__file__))
    database_path = os.path.join(project_folder, "database", "vehicles.db")

    app = create_app(database_path)
    app.run()
