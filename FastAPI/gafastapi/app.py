import uvicorn
import mlflow
import os
import pandas as pd
import numpy as np
from fastapi import FastAPI, File, UploadFile
from pydantic import BaseModel
from typing import Literal, List, Union
from contextlib import asynccontextmanager


description = """
# GetAround API 

API permettant de prédire le prix de location d'une voiture sur l'application Get Around.
L'API est basée sur un modèle XGBoost optimisé sur les données fournies.

## info
* `/info` Permet de visualiser les données demandées pour la prédiction

## prediction

* `/predict` Fournir les données nécessaires et obtenir un prix.
"""

# tags to identify different endpoints
tags_metadata = [
        {
            "name": "info",
            "description": "Fournit les informations que l'on doit rentrer dans le modèle de prédiction."
        },
        {
            "name": "prediction", 
            "description": "Prediction Endpoint."
        }
        ]




class Voiture(BaseModel):
    model_key: str
    
    mileage: float
    engine_power: int

    paint_color: str
    
    car_type: str
    
    private_parking_available:bool
    has_gps:bool
    has_air_conditioning:bool
    automatic_car:bool
    has_getaround_connect:bool
    has_speed_regulator:bool
    mileage_log:float
    # winter_tires:bool

# Variable globale pour stocker le modèle chargé
price_model = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Gère le cycle de vie de l'application, chargeant
    le modèle au démarrage et le déchargeant à l'arrêt.
    """
    global price_model
    logged_model = 's3://mlflow-get-around-bucket/mlflow/501327266445476703/models/m-a886e64668b543d1921aeeb38e8f5769/artifacts/'

    try:
        print("Chargement du modèle MLflow...")
        price_model = mlflow.pyfunc.load_model(logged_model)
        print("Modèle chargé avec succès.")
        print(price_model.metadata.get_input_schema())
    except Exception as e:
        print(f"Erreur lors du chargement du modèle : {e}")


 
    yield

    # Code d'arrêt : facultatif, mais bonne pratique si des ressources doivent être libérées
    print("Arrêt de l'application. Déchargement des ressources...")
    price_model = None
    print("Ressources déchargées.")


app = FastAPI(
    title="🚗 Getaround API",
    description=description,
    version="1.0",
    contact={
        "name": "Stephane Marcellin",
        "url": "https://github.com/StephMarcellin/Certification_Get_Around.git",
    },
    openapi_tags=tags_metadata,
    lifespan=lifespan)

@app.get("/")
async def index():

    message = "Welcome to the GetAround API. If you want to learn more, check out documentation of the api at `/docs`"

    return message

@app.get("/info", tags=["info"])
async def info():
    """
      Retourne un dictionnaire avec la liste des clés (noms des champs) du modèle Pydantic
    """
    return {"informations": list(Voiture.model_fields.keys())}
    
# ========================================================================================= #
#                                    *** PREDICTION ***                                     #
# ========================================================================================= #

@app.post("/predict", tags=["prediction"])
async def predict(predictionFeatures: Voiture):
    """
    Prediction du prix de location à partir des informations suivantes:
    
    * model_key: str
    Modèle de la voiture restreint à ['Citroën', 'Renault', 'BMW', 'Peugeot','Audi','Nissan','other','Mitsubishi','Mercedes','Volkswagen']
    
    * mileage: int ou float
    Kilometrage de la voiture

    * engine_power: int
    Puissance de la voiture

    * paint_color: str
    Couleur de la voiture restreint à ['black', 'grey', 'blue', 'white', 'brown', 'silver','other']
    
    * car_type: str
    Type de chassis de la voiture restreint à ['estate', 'sedan','suv','hatchback','subcompact','coupe', 'other']
    
    * private_parking_available: bool
    Est-ce que la voiture possède une place de parking individuelle ?

    * has_gps:bool
    Est-ce que la voiture possède un GPS

    * has_air_conditioning:bool
    Est-ce que la voiture possède l'air climatisée

    * automatic_car:bool
    Est-ce que la voiture possède est automatique ?

    * has_getaround_connect:bool
    Est-ce que la voiture possède l'application Get Around Connect ?

    * has_speed_regulator:bool
    Est-ce que la voiture possède un régulateur de vitesse ?

    * mileage_log:float
    Conversion du kilométrage en échelle logarithmique

    """
    data_dict = predictionFeatures.model_dump()
    caracteristique_voiture = pd.DataFrame([data_dict])


    # Vérifier si le modèle est chargé
    if price_model is None:
        return {"error": "Le modèle n'a pas été chargé au démarrage de l'API."}

    # Faire la prédiction
    prediction = price_model.predict(caracteristique_voiture)

    # Format response
    response = {"prediction": prediction.tolist()[0]}

    return response