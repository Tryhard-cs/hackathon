#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script d'utilisation du modèle sur Raspberry Pi
Fonction simple pour générer les paramètres du climatiseur
"""

import joblib
import numpy as np
import pandas as pd
import os

class GestionnaireClimatisation:
    """
    Classe simple pour gérer la climatisation avec le modèle IA
    """
    
    def __init__(self, dossier_modele='modele_raspberrypi'):
        """
        Initialise le gestionnaire en chargeant les fichiers du modèle
        
        Args:
            dossier_modele: chemin vers le dossier contenant les fichiers .pkl
        """
        print("🚀 Initialisation du gestionnaire de climatisation...")
        
        # Vérification du dossier
        if not os.path.exists(dossier_modele):
            raise FileNotFoundError(f"Dossier {dossier_modele} non trouvé!")
        
        # Chargement des fichiers
        self.model = joblib.load(os.path.join(dossier_modele, 'modele_climatisation.pkl'))
        self.scaler = joblib.load(os.path.join(dossier_modele, 'scaler.pkl'))
        self.features = joblib.load(os.path.join(dossier_modele, 'features_list.pkl'))
        
        # Chargement des encodeurs (si présents)
        encoders_file = os.path.join(dossier_modele, 'label_encoders.pkl')
        if os.path.exists(encoders_file):
            self.label_encoders = joblib.load(encoders_file)
        else:
            self.label_encoders = {}
        
        # Chargement des métadonnées
        metadata_file = os.path.join(dossier_modele, 'metadata.pkl')
        if os.path.exists(metadata_file):
            self.metadata = joblib.load(metadata_file)
            print(f"✅ Modèle chargé: {self.metadata['best_model_name']}")
            print(f"   R²: {self.metadata['r2_score']:.3f}")
        else:
            self.metadata = {}
        
        print(f"✅ Gestionnaire prêt! ({len(self.features)} features)")
    
    def generer_parametres_climatiseur(self, 
                                        hour=14, 
                                        temperature_out=35, 
                                        humidity_out=55,
                                        is_peak=1,
                        temperature_in=28,
                        floor_area_m2=120,
                        window_open=0,
                        month=7,
                        is_weekend=0,
                        is_ramadan=0,
                        **kwargs):
        """
        Fonction principale pour générer les paramètres optimaux du climatiseur
        
        Args:
            hour: Heure de la journée (0-23)
            temperature_out: Température extérieure (°C)
            humidity_out: Humidité extérieure (%)
            is_peak: Heure de pointe (1=oui, 0=non)
            temperature_in: Température intérieure actuelle (°C)
            floor_area_m2: Surface de la pièce (m²)
            window_open: Fenêtre ouverte (1=oui, 0=non)
            month: Mois (1-12)
            is_weekend: Week-end (1=oui, 0=non)
            is_ramadan: Ramadan (1=oui, 0=non)
            **kwargs: Autres paramètres optionnels
        
        Returns:
            dict: Paramètres recommandés pour le climatiseur
        """
        
        # Valeurs par défaut pour les paramètres optionnels
        defaults = {
            'dayofweek': 2,
            'year': 2025,
            'is_holiday': 0,
            'pressure_out': 1013,
            'wind_speed': 4.0,
            'cloud_cover': 2,
            'solar_radiation': 500,
            'humidity_in': 50,
            'co2_level': 600,
            'lighting_lux': 300,
            'door_open': 0,
            'year_built': 1995,
            'floor_level': 2,
            'season_encoded': 2,
            'building_type_encoded': 0,
            'wall_insulation_encoded': 1,
            'window_type_encoded': 1
        }
        
        # Construction du dictionnaire des features
        feature_dict = {
            'hour': hour,
            'dayofweek': kwargs.get('dayofweek', defaults['dayofweek']),
            'month': month,
            'year': kwargs.get('year', defaults['year']),
            'is_weekend': is_weekend,
            'is_holiday': kwargs.get('is_holiday', defaults['is_holiday']),
            'is_ramadan': is_ramadan,
            'temperature_out': temperature_out,
            'humidity_out': humidity_out,
            'pressure_out': kwargs.get('pressure_out', defaults['pressure_out']),
            'wind_speed': kwargs.get('wind_speed', defaults['wind_speed']),
            'cloud_cover': kwargs.get('cloud_cover', defaults['cloud_cover']),
            'solar_radiation': kwargs.get('solar_radiation', defaults['solar_radiation']),
            'temperature_in': temperature_in,
            'humidity_in': kwargs.get('humidity_in', defaults['humidity_in']),
            'co2_level': kwargs.get('co2_level', defaults['co2_level']),
            'lighting_lux': kwargs.get('lighting_lux', defaults['lighting_lux']),
            'window_open': window_open,
            'door_open': kwargs.get('door_open', defaults['door_open']),
            'floor_area_m2': floor_area_m2,
            'year_built': kwargs.get('year_built', defaults['year_built']),
            'floor_level': kwargs.get('floor_level', defaults['floor_level']),
            'is_peak': is_peak
        }
        
        # Ajout des features encodées si présentes
        if 'season_encoded' in self.features:
            feature_dict['season_encoded'] = kwargs.get('season_encoded', defaults['season_encoded'])
        if 'building_type_encoded' in self.features:
            feature_dict['building_type_encoded'] = kwargs.get('building_type_encoded', defaults['building_type_encoded'])
        if 'wall_insulation_encoded' in self.features:
            feature_dict['wall_insulation_encoded'] = kwargs.get('wall_insulation_encoded', defaults['wall_insulation_encoded'])
        if 'window_type_encoded' in self.features:
            feature_dict['window_type_encoded'] = kwargs.get('window_type_encoded', defaults['window_type_encoded'])
        
        # Création du DataFrame avec les bonnes colonnes
        input_df = pd.DataFrame([feature_dict])
        
        # S'assurer que toutes les features sont présentes
        for col in self.features:
            if col not in input_df.columns:
                input_df[col] = 0
        
        # Réordonner les colonnes
        input_df = input_df[self.features]
        
        # Standardisation
        input_scaled = self.scaler.transform(input_df)
        
        # Prédiction de la puissance
        puissance_predite = float(self.model.predict(input_scaled)[0])
        puissance_predite = max(0, puissance_predite)  # Pas de puissance négative
        
        # Calcul du COP estimé (basé sur température extérieure)
        if temperature_out <= 25:
            cop_estime = 3.5
        elif temperature_out <= 30:
            cop_estime = 3.0
        elif temperature_out <= 35:
            cop_estime = 2.5
        else:
            cop_estime = 2.0
        
        # Ajustement du COP selon humidité
        if humidity_out > 70:
            cop_estime *= 0.95
        
        # Détermination de la température consigne recommandée
        if puissance_predite < 0.5:
            temperature_consigne = 24  # Clim éteinte ou très faible
        elif is_peak == 1:
            temperature_consigne = 23  # Heure de pointe - économie
        elif cop_estime > 3.0:
            temperature_consigne = 22  # COP bon - confort
        else:
            temperature_consigne = 23  # COP moyen - équilibre
        
        # ============================================
        # RÉSULTATS
        # ============================================
        resultats = {
            'puissance_recommandee_kw': round(puissance_predite, 2),
            'temperature_consigne_c': temperature_consigne,
            'cop_estime': round(cop_estime, 2),
            'mode_recommande': 'cooling' if puissance_predite > 0.1 else 'off',
            'confiance': 'haute' if puissance_predite > 0 else 'basse',
            'economie_estimee_dt_par_heure': round(puissance_predite * 0.21 * 0.3, 3) if is_peak else round(puissance_predite * 0.145 * 0.3, 3)
        }
        
        return resultats
    
    def analyser_situation(self, temperature_out, hour, is_peak):
        """
        Fonction utilitaire pour analyser la situation actuelle
        """
        if temperature_out < 24:
            return "Pas besoin de climatisation"
        elif is_peak:
            return "Heure de pointe - privilégier l'économie"
        elif 5 <= hour <= 8:
            return "Matin - opportunité de pre-cooling"
        else:
            return "Conditions normales"


# ============================================
# EXEMPLE D'UTILISATION
# ============================================
if __name__ == "__main__":
    
    print("="*60)
    print("🍓 GESTIONNAIRE CLIMATISATION INTELLIGENTE")
    print("="*60)
    
    # Initialisation
    try:
        gestionnaire = GestionnaireClimatisation('modele_raspberrypi')
    except FileNotFoundError:
        print("\n❌ Dossier 'modele_raspberrypi' non trouvé!")
        print("   Exécutez d'abord 'extraire_meilleur_modele.py'")
        exit(1)
    
    # ============================================
    # EXEMPLES D'UTILISATION
    # ============================================
    print("\n" + "="*60)
    print("📋 TESTS DE LA FONCTION")
    print("="*60)
    
    # Test 1: Après-midi chaude, heure de pointe
    print("\n☀️ SCÉNARIO 1: Après-midi chaude (14h, 36°C, heure de pointe)")
    params1 = gestionnaire.generer_parametres_climatiseur(
        hour=14,
        temperature_out=36,
        is_peak=1,
        humidity_out=45,
        temperature_in=32,
        floor_area_m2=120
    )
    print("   Résultats:")
    for key, value in params1.items():
        print(f"      {key}: {value}")
    
    # Test 2: Matin, pre-cooling
    print("\n🌅 SCÉNARIO 2: Matin (6h, 28°C, hors pointe)")
    params2 = gestionnaire.generer_parametres_climatiseur(
        hour=6,
        temperature_out=28,
        is_peak=0,
        humidity_out=60,
        temperature_in=26,
        floor_area_m2=80
    )
    print("   Résultats:")
    for key, value in params2.items():
        print(f"      {key}: {value}")
    
    # Test 3: Nuit, climat éteint
    print("\n🌙 SCÉNARIO 3: Nuit (2h, 25°C, hors pointe)")
    params3 = gestionnaire.generer_parametres_climatiseur(
        hour=2,
        temperature_out=25,
        is_peak=0,
        humidity_out=70,
        temperature_in=24,
        floor_area_m2=100
    )
    print("   Résultats:")
    for key, value in params3.items():
        print(f"      {key}: {value}")
    
    # ============================================
    # ANALYSE DE SITUATION
    # ============================================
    print("\n" + "="*60)
    print("🔍 ANALYSE DE SITUATION")
    print("="*60)
    
    situations = [
        (33, 14, 1),  # Chaud, après-midi, pointe
        (28, 6, 0),   # Matin, pré-cooling
        (22, 2, 0),   # Nuit, pas besoin
    ]
    
    for temp, hour, peak in situations:
        analyse = gestionnaire.analyser_situation(temp, hour, peak)
        print(f"   {temp}°C, {hour}h, pointe={peak} → {analyse}")
    
    # ============================================
    # UTILISATION SIMPLE - CE QUE VOUS DEMANDIEZ
    # ============================================
    print("\n" + "="*60)
    print("🎯 UTILISATION SIMPLE - FONCTION PRINCIPALE")
    print("="*60)
    
    # VOICI EXACTEMENT CE QUE VOUS DEMANDIEZ :
    # Une simple fonction appelée avec les inputs
    
    def obtenir_parametres_clim(temperature_actuelle, heure, humidite=None, surface=None):
        """
        Fonction ultra-simple pour obtenir les paramètres du climatiseur
        
        Args:
            temperature_actuelle: Température extérieure actuelle (°C)
            heure: Heure de la journée (0-23)
            humidite: Humidité (%) (optionnel)
            surface: Surface de la pièce (m²) (optionnel)
        
        Returns:
            tuple: (puissance_recommandee, temperature_consigne, cop_estime)
        """
        # Valeurs par défaut
        if humidite is None:
            humidite = 50
        if surface is None:
            surface = 100
        
        # Déterminer si heure de pointe
        heures_pointe = [8, 9, 10, 11, 12, 13, 14, 15, 16, 17]
        is_peak = 1 if heure in heures_pointe else 0
        
        # Appel à la fonction principale
        params = gestionnaire.generer_parametres_climatiseur(
            hour=heure,
            temperature_out=temperature_actuelle,
            is_peak=is_peak,
            humidity_out=humidite,
            floor_area_m2=surface
        )
        
        return (
            params['puissance_recommandee_kw'],
            params['temperature_consigne_c'],
            params['cop_estime']
        )
    
    # Test de la fonction simple
    print("\n📊 Tests de la fonction simple:")
    
    t, h, s = 35, 14, 120
    p, tc, cop = obtenir_parametres_clim(t, h, 45, s)
    print(f"   Input: T={t}°C, H={h}h → Output: P={p} kW, Tcons={tc}°C, COP={cop}")
    
    t, h = 28, 6
    p, tc, cop = obtenir_parametres_clim(t, h)
    print(f"   Input: T={t}°C, H={h}h → Output: P={p} kW, Tcons={tc}°C, COP={cop}")
    
    t, h = 22, 2
    p, tc, cop = obtenir_parametres_clim(t, h)
    print(f"   Input: T={t}°C, H={h}h → Output: P={p} kW, Tcons={tc}°C, COP={cop}")
    
    print("\n" + "="*60)
    print("✅ PRÊT POUR INTÉGRATION SUR RASPBERRY PI !")
    print("="*60)
    print("\n📝 Pour utiliser dans votre code:")
    print("""
    from utilisation_raspberrypi import GestionnaireClimatisation
    
    # Initialisation (une seule fois au démarrage)
    gestionnaire = GestionnaireClimatisation('modele_raspberrypi')
    
    # Fonction simple à appeler
    def get_clim_params(temp_ext, heure):
        return gestionnaire.generer_parametres_climatiseur(
            temperature_out=temp_ext,
            hour=heure
        )
    
    # Utilisation
    resultat = get_clim_params(35, 14)
    print(f"Puissance: {resultat['puissance_recommandee_kw']} kW")
    print(f"Température consigne: {resultat['temperature_consigne_c']}°C")
    print(f"COP estimé: {resultat['cop_estime']}")
    """)