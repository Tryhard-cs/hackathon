import os
import time
import joblib
import pandas as pd
import numpy as np
from datetime import datetime
from dotenv import load_dotenv
from supabase import create_client, Client

# ==========================================
# 1. INITIALIZATION & ML BRAIN
# ==========================================
load_dotenv()
url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_KEY")
supabase: Client = create_client(url, key)

UNIT_ID = "1" 

class GestionnaireClimatisation:
    def __init__(self, dossier_modele='modele_raspberrypi'):
        print("🚀 Initializing Edge Intelligence...")
        if not os.path.exists(dossier_modele):
            raise FileNotFoundError(f"Folder {dossier_modele} not found!")
        
        # Load Core Model Files
        self.model = joblib.load(os.path.join(dossier_modele, 'modele_climatisation.pkl'))
        self.scaler = joblib.load(os.path.join(dossier_modele, 'scaler.pkl'))
        self.features = joblib.load(os.path.join(dossier_modele, 'features_list.pkl'))
        
        # Load Optional Metadata/Encoders
        enc_path = os.path.join(dossier_modele, 'label_encoders.pkl')
        self.label_encoders = joblib.load(enc_path) if os.path.exists(enc_path) else {}
        
        print(f"✅ AI Brain Ready with {len(self.features)} features.")

    def generer_parametres(self, **kwargs):
        # 1. Defaults to prevent ML matrix crashes
        defaults = {
            'dayofweek': 2, 'year': 2026, 'is_holiday': 0, 'is_ramadan': 1,
            'pressure_out': 1013, 'wind_speed': 4.0, 'cloud_cover': 2,
            'solar_radiation': 500, 'humidity_in': 50, 'co2_level': 600,
            'lighting_lux': 300, 'window_open': 0, 'door_open': 0,
            'floor_area_m2': 120, 'year_built': 1995, 'floor_level': 2,
            'season_encoded': 2, 'building_type_encoded': 0,
            'wall_insulation_encoded': 1, 'window_type_encoded': 1
        }
        
        feature_dict = {**defaults, **kwargs}
        
        # 2. Strict feature alignment
        input_df = pd.DataFrame([feature_dict])
        for col in self.features:
            if col not in input_df.columns:
                input_df[col] = 0
        input_df = input_df[self.features]
        
        # 3. Prediction
        input_scaled = self.scaler.transform(input_df)
        power_pred = max(0, float(self.model.predict(input_scaled)[0]))
        
        # 4. COP & Setpoint Logic
        temp_out = feature_dict.get('temperature_out', 35)
        hum_out = feature_dict.get('humidity_out', 55)
        is_peak = feature_dict.get('is_peak', 1)

        if temp_out <= 25: cop = 3.5
        elif temp_out <= 30: cop = 3.0
        elif temp_out <= 35: cop = 2.5
        else: cop = 2.0
        
        if hum_out > 70: cop *= 0.95
        
        if power_pred < 0.5: setpoint = 24.0
        elif is_peak == 1: setpoint = 23.0
        elif cop > 3.0: setpoint = 22.0
        else: setpoint = 23.0
        
        return {
            'power': round(power_pred, 2),
            'setpoint': setpoint,
            'cop': round(cop, 2),
            'mode': 'Cooling' if power_pred > 0.1 else 'OFF'
        }

# ==========================================
# 2. PHYSICS SIMULATOR
# ==========================================
class HardwareSimulator:
    def __init__(self):
        self.temp_in = 25.0

    def update(self, power, mode, door_open, temp_out):
        if mode == 'Cooling': 
            self.temp_in -= (power * 0.45) 
        
        leak = 0.8 if door_open else 0.1
        if self.temp_in < temp_out: 
            self.temp_in += leak
            
        return round(self.temp_in, 2)

# ==========================================
# 3. MAIN LOOP
# ==========================================
def main():
    try:
        ai = GestionnaireClimatisation()
    except Exception as e:
        print(f"❌ AI loading failed: {e}")
        return

    hw = HardwareSimulator()
    
    # L'état (la mémoire) pour l'anti-jitter
    cooling_paused = False 

    print(f"📡 System live. Unit: {UNIT_ID} | Anti-Jitter Active (±0.5°C Deadband)")

    while True:
        try:
            # A. HANDSHAKE
            res = supabase.table('hvac_units').select('*').eq('id', UNIT_ID).execute()
            if not res.data:
                supabase.table('hvac_units').insert({
                    "id": UNIT_ID, "building_id": "ENIT_A", 
                    "control_mode": "optimised", "temperature_out": 34.0
                }).execute()
                continue
            
            db = res.data[0]
            now = datetime.now()
            
            # B. CONTEXT
            live_context = {
                'hour': now.hour, 'month': now.month, 'year': now.year, 'dayofweek': now.weekday(),
                'temperature_out': db.get('temperature_out', 32.0),
                'temperature_in': hw.temp_in,
                'is_peak': 1 if (8 <= now.hour <= 18) else 0,
                'door_open': 1 if db.get('door_open', False) else 0,
                'is_ramadan': 1 
            }
            
            # C. DECISION LOGIC & ANTI-JITTER
            if db.get('control_mode') == 'optimised':
                result = ai.generer_parametres(**live_context)
                p, s, m = result['power'], result['setpoint'], result['mode']
                
                # --- LOGIQUE ANTI-JITTER (HYSTÉRÉSIS) ---
                # 1. On atteint la limite basse : on met en pause
                if hw.temp_in <= (s - 0.5):
                    if not cooling_paused:
                        print(f"❄️ Target reached! ({hw.temp_in}°C). Pausing AC to save energy.")
                    cooling_paused = True
                
                # 2. La pièce s'est réchauffée, on dépasse la limite haute : on relance
                elif hw.temp_in >= (s + 0.5):
                    if cooling_paused:
                        print(f"🔥 Room warmed up ({hw.temp_in}°C). Resuming AC.")
                    cooling_paused = False

                # 3. Application de la pause (écrase la décision de l'IA)
                if cooling_paused:
                    p, m = 0.0, 'OFF'
                # ----------------------------------------
                
            else:
                # Manual Control
                p = db.get('hvac_power_kw', 0)
                s = db.get('hvac_setpoint_c', 22)
                m = db.get('hvac_mode', 'OFF')
                cooling_paused = False # On reset la pause si l'utilisateur prend le contrôle manuel

            # D. PHYSICS
            new_temp = hw.update(p, m, db.get('door_open', False), live_context['temperature_out'])
            
            # E. UPLINK
            supabase.table('hvac_units').update({
                'temperature_in': new_temp,
                'hvac_power_kw': p,
                'hvac_setpoint_c': s,
                'hvac_mode': m
            }).eq('id', UNIT_ID).execute()

            status = "⏸️ PAUSED" if cooling_paused else f"▶️ {m}"
            print(f"[{now.strftime('%H:%M:%S')}] Target: {s}°C | Room: {new_temp}°C | P: {p}kW | State: {status}")

        except Exception as e:
            print(f"⚠️ Loop Error: {e}")
        
        time.sleep(2)

if __name__ == "__main__":
    main()