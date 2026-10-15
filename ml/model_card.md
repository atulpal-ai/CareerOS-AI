# CareerOS Placement Ensemble — Model Card

**Version:** careeros-ensemble-1.0  
**Task:** binary placement-status classification  
**Inputs:** CGPA, internships, projects, workshops/certifications, aptitude score, soft-skills rating, extracurricular activity, placement training, SSC marks, HSC marks.  
**Architecture:** soft-voting Random Forest + Gradient Boosting.  
**Threshold selection:** validation split; final test split is not used to choose the cutoff.  
**Persistence:** `advanced_ensemble_model.pkl` with feature order, threshold and metrics.

The model is a decision-support signal, not a guarantee of employment. Its probability should be interpreted relative to the training population and monitored after deployment.
