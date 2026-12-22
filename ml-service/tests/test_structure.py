from pathlib import Path
def test_source_files_exist():
 r=Path(__file__).resolve().parents[2]
 for f in ['ml-service/app.py','scripts/train_model.py','frontend/package.json','README.md','backend-php/composer.json','compose.yaml',
           '.github/workflows/backend-ci.yml','.github/workflows/frontend-ci.yml','.github/workflows/integration-e2e.yml']:
  assert (r/f).exists(),f
