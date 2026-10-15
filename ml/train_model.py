"""Train and persist the CareerOS soft-voting placement ensemble.
Uses the supplied train/validation/test splits; validation selects a conservative
probability cutoff, while test remains a final untouched evaluation.
"""
from pathlib import Path
import json, joblib, numpy as np, pandas as pd
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score

ROOT=Path(__file__).resolve().parents[1]
FEATURES=['CGPA','Internships','Projects','Workshops/Certifications','AptitudeTestScore','SoftSkillsRating','ExtracurricularActivities','PlacementTraining','SSC_Marks','HSC_Marks']

def prep(df):
    x=df[FEATURES].copy()
    for c in ['ExtracurricularActivities','PlacementTraining']:
        x[c]=x[c].map({'Yes':1,'No':0}).fillna(0).astype(int)
    y=(df['PlacementStatus'].astype(str).str.lower()=='placed').astype(int)
    return x,y

def metrics(y,pred,prob):
    return {'accuracy':round(accuracy_score(y,pred),4),'precision':round(precision_score(y,pred,zero_division=0),4),'recall':round(recall_score(y,pred,zero_division=0),4),'f1':round(f1_score(y,pred,zero_division=0),4),'roc_auc':round(roc_auc_score(y,prob),4)}

def choose_threshold(y,prob):
    candidates=np.arange(0.35,0.71,0.01); best=(0.5,-1)
    for t in candidates:
        pred=(prob>=t).astype(int); m=metrics(y,pred,prob)
        # Prefer useful recall while imposing a precision floor to reduce false positives.
        score=m['f1'] + (0.05 if m['precision']>=0.75 else 0)
        if score>best[1]: best=(float(t),score)
    return best[0]

def main():
    train=pd.read_csv(ROOT/'data/train.csv'); val=pd.read_csv(ROOT/'data/validation.csv'); test=pd.read_csv(ROOT/'data/test.csv')
    X,y=prep(train); Xv,yv=prep(val); Xt,yt=prep(test)
    rf=RandomForestClassifier(n_estimators=250,max_depth=12,min_samples_leaf=3,class_weight='balanced_subsample',random_state=42,n_jobs=-1)
    gb=GradientBoostingClassifier(n_estimators=220,learning_rate=0.04,max_depth=3,min_samples_leaf=5,random_state=42)
    model=VotingClassifier([('rf',rf),('gb',gb)],voting='soft',weights=[1.0,1.15])
    model.fit(X,y)
    pv=model.predict_proba(Xv)[:,1]; threshold=choose_threshold(yv,pv); pvt=(pv>=threshold).astype(int)
    pt=model.predict_proba(Xt)[:,1]; ptest=(pt>=threshold).astype(int)
    bundle={'model':model,'features':FEATURES,'threshold':threshold,'model_version':'careeros-ensemble-1.0','validation_metrics':metrics(yv,pvt,pv),'test_metrics':metrics(yt,ptest,pt)}
    out=ROOT/'ml'/'advanced_ensemble_model.pkl'; joblib.dump(bundle,out,compress=3)
    (ROOT/'ml'/'model_metadata.json').write_text(json.dumps({k:v for k,v in bundle.items() if k!='model'},indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in bundle.items() if k!='model'},indent=2)); print(f'Saved {out}')

if __name__=='__main__': main()
