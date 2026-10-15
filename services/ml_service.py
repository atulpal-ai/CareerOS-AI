"""Production inference service for the CareerOS placement ensemble."""
from __future__ import annotations
from pathlib import Path
import joblib
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
MODEL_PATH=ROOT/'ml'/'advanced_ensemble_model.pkl'
FEATURES=['CGPA','Internships','Projects','Workshops/Certifications','AptitudeTestScore','SoftSkillsRating','ExtracurricularActivities','PlacementTraining','SSC_Marks','HSC_Marks']

class MLPredictionService:
    def __init__(self,path=MODEL_PATH):
        self.model_path=Path(path); self.model=None; self.metadata={}; self.error=None; self.load()
    @property
    def available(self): return self.model is not None
    def load(self):
        try:
            bundle=joblib.load(self.model_path)
            if isinstance(bundle,dict) and 'model' in bundle:
                self.model=bundle['model']; self.metadata={k:v for k,v in bundle.items() if k!='model'}
            else:
                self.model=bundle; self.metadata={'threshold':0.5,'features':FEATURES,'model_version':'legacy'}
            self.error=None
        except Exception as exc:
            self.model=None; self.error=str(exc)
    def predict_from_profile(self,p):
        need={'cgpa':'CGPA','internships':'Internships','projects':'Projects','certifications':'Certifications','aptitude_score':'Aptitude score','soft_skills':'Soft skills','ssc_marks':'SSC marks','hsc_marks':'HSC marks'}
        missing=[l for k,l in need.items() if p.get(k) is None]
        if missing: raise ValueError('Complete these profile fields first: '+', '.join(missing)+'.')
        values={
            'CGPA':float(p['cgpa']), 'Internships':int(p.get('internships') or 0), 'Projects':int(p.get('projects') or 0),
            'Workshops/Certifications':int(p.get('certifications') or 0), 'AptitudeTestScore':float(p.get('aptitude_score') or 0),
            'SoftSkillsRating':float(p.get('soft_skills') or 0), 'ExtracurricularActivities':1 if str(p.get('extracurricular','No')).lower()=='yes' else 0,
            'PlacementTraining':1 if str(p.get('placement_training','No')).lower()=='yes' else 0, 'SSC_Marks':float(p.get('ssc_marks') or 0), 'HSC_Marks':float(p.get('hsc_marks') or 0)
        }
        return self.predict(values)
    def _prob(self,values):
        df=pd.DataFrame([[values[f] for f in FEATURES]],columns=FEATURES)
        return float(self.model.predict_proba(df)[0][1])
    SCENARIOS=[('+1 internship','Internships',1,None),('+1 project','Projects',1,None),('+1 certification','Workshops/Certifications',1,None),('+10 aptitude points','AptitudeTestScore',10,100),('+0.5 soft-skills rating','SoftSkillsRating',0.5,5),('Complete placement training','PlacementTraining','set',None),('+0.5 CGPA','CGPA',0.5,10)]
    def what_if(self,values):
        """Re-score the same student after one improvement at a time (explainable sensitivity analysis)."""
        if not self.available: return []
        base=self._prob(values); out=[]
        for label,feat,delta,cap in self.SCENARIOS:
            v=dict(values)
            if delta=='set':
                if v[feat]==1: continue
                v[feat]=1
            else:
                nv=v[feat]+delta
                if cap is not None: nv=min(cap,nv)
                if nv==v[feat]: continue
                v[feat]=nv
            pr=self._prob(v); out.append({'label':label,'probability':round(pr*100,2),'gain':round((pr-base)*100,2)})
        return sorted(out,key=lambda x:-x['gain'])
    def predict(self,values):
        if not self.available: raise RuntimeError('Placement model is unavailable. Run python ml/train_model.py to build it.')
        probability=self._prob(values)
        threshold=float(self.metadata.get('threshold',0.5)); prediction=int(probability>=threshold)
        confidence=probability if prediction else 1-probability
        readiness='Highly Ready' if probability>=0.75 else 'Moderately Ready' if probability>=0.50 else 'Needs Improvement'
        strengths=[]; gaps=[]
        checks=[('CGPA',values['CGPA'],7.5,'Academic performance'),('Internships',values['Internships'],1,'Internship exposure'),('Projects',values['Projects'],2,'Project portfolio'),('Workshops/Certifications',values['Workshops/Certifications'],2,'Certifications'),('AptitudeTestScore',values['AptitudeTestScore'],70,'Aptitude score'),('SoftSkillsRating',values['SoftSkillsRating'],3.5,'Soft skills')]
        for _,v,t,label in checks: (strengths if v>=t else gaps).append(label)
        return {'probability':round(probability*100,2),'prediction':prediction,'status':'Placed' if prediction else 'Not Placed','readiness':readiness,'confidence':round(confidence*100,2),'threshold':round(threshold,3),'strengths':strengths,'gaps':gaps,'features':values,'model_version':self.metadata.get('model_version','unknown'),'evaluation':self.metadata.get('test_metrics',{})}

prediction_service=MLPredictionService()
