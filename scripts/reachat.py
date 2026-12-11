"""Baseline retrospective. Install requirements-ml.txt and run pipeline.py first."""
from pathlib import Path
import argparse
import json
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer

parser = argparse.ArgumentParser()
parser.add_argument('--mode', choices=['demo','olist'], default='demo')
parser.add_argument('--cutoff', help='First evaluation date (YYYY-MM-DD)')
args = parser.parse_args()
folder = Path(__file__).resolve().parents[1]/'exports'/args.mode
df = pd.read_csv(folder/'features_reachat.csv',parse_dates=['first_date'])
if df.empty:
    raise SystemExit('Historique insuffisant pour une cible à 90 jours.')
dates = df.first_date
cut = pd.Timestamp(args.cutoff) if args.cutoff else dates.min()+(dates.max()-dates.min())*0.70
cut = cut.normalize()
# Every training outcome must have matured before the evaluation period.
train = df.loc[dates + pd.Timedelta(days=90) < cut]
future = df.loc[dates >= cut]
y, observed = train.repeat_90d, future.repeat_90d
if min(y.nunique(),observed.nunique()) < 2:
    raise SystemExit('Deux classes nécessaires dans chaque période. Choisir une autre coupure.')
features = ColumnTransformer([
    ('numeric',make_pipeline(SimpleImputer(strategy='median'),StandardScaler()),
     ['gmv','freight','item_count']),
    ('state',OneHotEncoder(handle_unknown='ignore'),['customer_state'])
])
model = make_pipeline(features,LogisticRegression(max_iter=1000))
model.fit(train,y)
scores = model.predict_proba(future)[:,1]
def metrics(s):
    return dict(roc_auc=float(roc_auc_score(observed,s)),
                average_precision=float(average_precision_score(observed,s)),
                brier=float(brier_score_loss(observed,s)))
report = dict(source=args.mode,cutoff=str(cut.date()),train=len(train),evaluation=len(future),
              excluded=len(df)-len(train)-len(future),prevalence=float(observed.mean()),
              constant=metrics([float(y.mean())]*len(future)),logit=metrics(scores))
payload = json.dumps(report,indent=2)
(folder/'scores.json').write_text(payload+'\n',encoding='utf-8')
print(payload)
