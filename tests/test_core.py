from pathlib import Path
import io, pytest
from services.ml_service import MLPredictionService
from services.roadmap_engine import build_roadmap
from utils.skill_matcher import match_skills
from utils.scoring import score_of, normalize_resume

ROOT = Path(__file__).resolve().parents[1]
STUDENT = {'CGPA': 7.0, 'Internships': 0, 'Projects': 1, 'Workshops/Certifications': 0, 'AptitudeTestScore': 60, 'SoftSkillsRating': 3.0, 'ExtracurricularActivities': 0, 'PlacementTraining': 0, 'SSC_Marks': 70, 'HSC_Marks': 70}

def svc(): return MLPredictionService(ROOT / 'ml' / 'advanced_ensemble_model.pkl')

def test_model_bundle_loads():
    s = svc(); assert s.available and len(s.metadata['features']) == 10

def test_prediction_shape():
    r = svc().predict(STUDENT); assert 0 <= r['probability'] <= 100 and r['status'] in {'Placed', 'Not Placed'}

def test_what_if_sorted_and_bounded():
    w = svc().what_if(STUDENT); assert w and w == sorted(w, key=lambda x: -x['gain']) and all(0 <= x['probability'] <= 100 for x in w)

def test_incomplete_profile_rejected():
    with pytest.raises(ValueError): svc().predict_from_profile({'cgpa': 8, 'ssc_marks': None})

def test_skill_matcher():
    out = match_skills({'technical': ['Python', 'SQL']}, {'technical': ['Python', 'SQL', 'Docker']})
    assert out['match_percentage'] == 66.67 and out['missing_skills'] == ['Docker']

def test_roadmap_orders_prerequisites_and_adds_foundations():
    names = [p['skill'] for p in build_roadmap(['Deep Learning'], ['Python'], 8)['phases']]
    assert names.index('Machine Learning') < names.index('Deep Learning') and 'Pandas' in names

def test_roadmap_skips_foundations_already_owned():
    names = [p['skill'] for p in build_roadmap(['Docker'], [], 8)['phases']]; assert names == ['Docker']

def test_score_of_handles_old_dict_and_new_number():
    assert score_of({'final_score': {'total_score': 61.5}}) == 61.5 and score_of({'final_score': 70}) == 70.0
    assert normalize_resume({'final_score': {'total_score': 50}})['final_score'] == 50.0

@pytest.fixture
def client(tmp_path):
    from app import create_app
    app = create_app({'TESTING': True, 'DATABASE_PATH': str(tmp_path / 't.db'), 'UPLOAD_FOLDER': str(tmp_path / 'up'), 'SECRET_KEY': 'x'})
    return app.test_client()

def _csrf(c, url):
    c.get(url)
    with c.session_transaction() as s: return s.setdefault('csrf_token', 'tok')

def test_end_to_end_flow(client):
    t = _csrf(client, '/register')
    client.post('/register', data={'csrf_token': t, 'user_id': 'stud1', 'name': 'Test Student', 'email': 's@x.com', 'password': 'password123'})
    t = _csrf(client, '/login')
    assert client.post('/login', data={'csrf_token': t, 'identifier': 'stud1', 'password': 'password123'}).status_code == 302
    t = _csrf(client, '/profile')
    client.post('/profile', data={'csrf_token': t, 'name': 'Test Student', 'email': 's@x.com', 'cgpa': '7.5', 'internships': '1', 'projects': '2', 'certifications': '1', 'aptitude_score': '70', 'soft_skills': '3.5', 'extracurricular': 'Yes', 'placement_training': 'No', 'ssc_marks': '75', 'hsc_marks': '72', 'target_role': 'Data Analyst'})
    t = _csrf(client, '/placement')
    r = client.post('/placement', data={'csrf_token': t}); assert b'What-if' in r.data or b'WHAT-IF' in r.data
    pdf = (ROOT / 'utils' / 'sample_resume.pdf').read_bytes()
    t = _csrf(client, '/resume-analyzer')
    r = client.post('/resume-analyzer', data={'csrf_token': t, 'resume': (io.BytesIO(pdf), 'r.pdf'), 'job_description': 'Data analyst needing Python, SQL, Pandas, Docker, Machine Learning and strong communication skills.'}, content_type='multipart/form-data')
    assert r.status_code == 200
    for url in ('/dashboard', '/skill-gap', '/roadmap', '/report', '/placement', '/health'):
        assert client.get(url).status_code in (200, 503), url

def test_fake_pdf_rejected(client):
    t = _csrf(client, '/register')
    client.post('/register', data={'csrf_token': t, 'user_id': 'stud2', 'name': 'Two Student', 'email': 't@x.com', 'password': 'password123'})
    t = _csrf(client, '/login'); client.post('/login', data={'csrf_token': t, 'identifier': 'stud2', 'password': 'password123'})
    t = _csrf(client, '/resume-analyzer')
    r = client.post('/resume-analyzer', data={'csrf_token': t, 'resume': (io.BytesIO(b'not a pdf at all'), 'x.pdf'), 'job_description': 'x' * 40}, content_type='multipart/form-data')
    assert b'not a valid PDF' in r.data
