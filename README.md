# Certification_Get_Around
Projet de certification Get Around
Dans ce projet se trouve:

    - MLFlow
    Le dossier mlflow/ contient le code et les artefacts liés à la gestion du cycle de vie du machine learning de ce projet. Il est conçu pour assurer la reproductibilité, le suivi des expériences et la mise en production des modèles.
    Ce dossier a été utilisé pour :

    Le suivi des expériences : Utilisation de MLflow Tracking pour enregistrer les paramètres, les métriques (comme le RMSE et le r-carré) et les artefacts de chaque entraînement de modèle. Le suivi est centralisé sur un serveur 
    MLflow dédié hébergé sur Hugging Face Spaces.

    La sérialisation du modèle : Le modèle de prédiction final, ainsi que son pipeline de prétraitement, ont été sauvegardés au format MLflow. Cela permet de le charger facilement pour l'inférence.

    La création d'un conteneur Docker : Un environnement Docker a été créé pour encapsuler le modèle et ses dépendances, facilitant ainsi son déploiement et son exécution en tant qu'API de prédiction.

    Cette approche garantit que l'API FastAPI utilise le modèle exact et l'environnement qui ont été testés et validés pendant la phase de développement.

    - FastAPI
    Le dossier fastapi/ contient le code source de l'API REST qui sert de passerelle entre l'interface utilisateur et le modèle de machine learning. L'API est développée avec le framework FastAPI, reconnu pour sa rapidité et sa génération automatique de documentation.

    Le rôle principal de cette API est de :

    Servir les prédictions : Elle expose un endpoint /predict qui reçoit des données en entrée (les caractéristiques d'une voiture) et renvoie le prix de location journalier prédit par le modèle de machine learning.

    Gérer l'inférence du modèle : L'API charge le modèle MLflow sérialisé en mémoire au démarrage, garantissant ainsi des prédictions rapides et efficaces pour chaque requête.

    Fournir une documentation interactive : Grâce à FastAPI, la documentation de l'API est accessible via les endpoints /docs (Swagger UI) et /redoc, permettant aux développeurs de tester l'API et de comprendre ses spécifications sans effort.

    - Streamlit
    Le dossier streamlit/ contient l'application web interactive qui sert d'interface utilisateur pour ce projet. Construite avec le framework Streamlit, cette application offre une manière simple et intuitive de :

    Explorer les données : Elle présente des visualisations clés pour comprendre le jeu de données, les caractéristiques des voitures et la distribution des prix.

    Interagir avec le modèle : Les utilisateurs peuvent saisir les caractéristiques d'une voiture (kilométrage, puissance moteur, options, etc.) via des widgets intuitifs.

    Obtenir des prédictions : Une fois les paramètres entrés, l'application envoie une requête à l'API FastAPI et affiche le prix de location journalier prédit par le modèle de machine learning.

    Cette application est le point d'accès pour les utilisateurs qui souhaitent interagir avec le modèle sans avoir à écrire de code.

    - Notebook
    Le dossier notebook/ contient les notebooks Jupyter qui ont servi de terrain de jeu pour l'exploration des données et le développement du modèle. Ces notebooks sont une documentation détaillée du processus de création du modèle, incluant :

    Analyse Exploratoire des Données (EDA) : Visualisations et statistiques qui ont permis de comprendre le jeu de données et les relations entre les caractéristiques des voitures et leur prix de location.

    Nettoyage et Prétraitement : Les étapes de transformation des données brutes en un format prêt pour l'entraînement du modèle, comme la gestion des valeurs manquantes, l'encodage des variables catégorielles et la mise à l'échelle des données.

    Développement du Modèle : Le code pour l'entraînement de différents modèles de machine learning, l'évaluation de leurs performances et la sélection du modèle final (XGBoost) pour la mise en production.

    Ces notebooks sont essentiels pour assurer la reproductibilité de l'ensemble du projet, permettant à quiconque de comprendre et de répliquer les étapes de la modélisation.