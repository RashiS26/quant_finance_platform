from sklearn.ensemble import IsolationForest
import pandas as pd

def detect_anomalies(df: pd.DataFrame,
                     features: list = ["Close","Volume","Return_1d"],
                     contamination: float = 0.05) -> pd.DataFrame:
    model = IsolationForest(contamination=contamination, random_state=42)
    df = df.copy()
    df.dropna(subset=features, inplace=True)
    df["Anomaly_Score"] = model.fit_predict(df[features])
    df["Is_Anomaly"]    = df["Anomaly_Score"] == -1
    return df