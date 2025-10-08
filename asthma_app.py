import streamlit as st
import pandas as pd
import pickle
import requests

# Load the trained RandomForest model
with open("model.pkl", "rb") as f:
    model = pickle.load(f)

st.set_page_config(page_title="Asthma Prediction", page_icon="🌬️")
st.title("🌬️ Asthma Risk Prediction")

query_params = st.query_params
API_ENDPOINT = query_params.get("url") or ""
ACCESS_TOKEN = query_params.get("accessToken") or ""

# Input form matching the Flask scoring_script columns
dust = st.slider("Dust Exposure (0–10 scale)", 0, 10, 5)
gerd = st.selectbox("Gastroesophageal Reflux (GERD)?", ["No", "Yes"])
fev1 = st.number_input("Lung Function FEV1 (liters)", min_value=0.0, max_value=10.0, value=3.0)
fvc = st.number_input("Lung Function FVC (liters)", min_value=0.0, max_value=10.0, value=4.0)
wheezing = st.selectbox("Wheezing?", ["No", "Yes"])
chest = st.selectbox("Chest Tightness?", ["No", "Yes"])
cough = st.selectbox("Coughing?", ["No", "Yes"])
night = st.selectbox("Nighttime Symptoms?", ["No", "Yes"])
exercise_induced = st.selectbox("Exercise-Induced Symptoms?", ["No", "Yes"])

# Map Yes/No to binary
def yesno(val):
    return 1 if val == "Yes" else 0

# Prepare input DataFrame
input_data = pd.DataFrame([{
    "DustExposure": dust,
    "GastroesophagealReflux": yesno(gerd),
    "LungFunctionFEV1": fev1,
    "LungFunctionFVC": fvc,
    "Wheezing": yesno(wheezing),
    "ChestTightness": yesno(chest),
    "Coughing": yesno(cough),
    "NighttimeSymptoms": yesno(night),
    "ExerciseInduced": yesno(exercise_induced)
}])

original_input_data = {
    "Dust Exposure": dust,
    "Gastroesophageal Reflux": gerd,
    "Lung Function FEV1": fev1,
    "Lung Function FVC": fvc,
    "Wheezing": wheezing,
    "Chest Tightness": chest,
    "Coughing": cough,
    "Nighttime Symptoms": night,
    "Exercise-Induced Symptoms": exercise_induced
}

# Prediction
if st.button("Predict Asthma Risk"):
    proba = model.predict_proba(input_data)[0]
    prob = proba[1]
    risk = "High" if prob >= 0.5 else "Low"
    if risk == "High":
        st.error(f"⚠️ **High Risk** - {prob:.1%} probability of asthma")
    else:
        st.success(f"✅ **Low Risk** - {prob:.1%} probability of asthma")

    with st.expander("📊 View Detailed Probabilities"):
            st.write(f"**Low Risk**: {proba[0]:.2%}")
            st.write(f"**High Risk**: {proba[1]:.2%}")

    if API_ENDPOINT and ACCESS_TOKEN:
            payload = {
                "model_type": "asthma_disease",
                "prediction": risk,
                "confidence": float(prob),
                "inputs": original_input_data
            }

            headers = {
                "Authorization": f"Bearer {ACCESS_TOKEN}",
                "Content-Type": "application/json"
            }

            response = requests.post(API_ENDPOINT, json=payload, headers=headers, timeout=60)

            if response.status_code in [200, 201]:
                st.success("✅ Prediction saved to your dashboard successfully!")
            else:
                st.error(f"❌ Failed to save prediction to dashboard. Status code: {response.status_code}")
                st.json(response.json())
    else:
        st.warning("⚠️ API endpoint or access token not provided. Prediction not saved.")


