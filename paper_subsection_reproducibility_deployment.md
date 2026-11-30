# Reproducibility and Deployment

*(Suggested placement: last subsection of Methodology / Experimental Setup, before Results. Replace "Figure X" with your paper's figure numbers. Screenshot key: S1 and S2 local run, S3 `docker compose ps`, S4 Compose logs, S5 containerized prediction, S6 `docker images`, S7 green CI runs, S8 repository page.)*

**Software architecture.** The prototype is a two-tier web application. An Angular 22 frontend (TypeScript, Node.js 24) provides a form for loading or entering an 83-feature network flow record and forwards requests to a Flask 3.1.3 REST API (Python 3.12) through a development-server proxy. The API exposes `/health`, `/schema`, `/sample`, and `/predict`, and serves a scikit-learn 1.9.1 pipeline consisting of preprocessing, ANOVA-based feature selection, and a Random Forest classifier trained on the IoTID20 dataset. The deployed model is a Random Forest baseline. It does not reproduce the CNN-GRU-attention architecture of the reference study.

**Container configuration.** Each tier has its own Dockerfile. The backend image is built from `python:3.12-slim` and installs exactly pinned dependencies, so the container loads the saved model with the same library versions that produced it. The frontend image is built from `node:24-alpine` and runs the Angular development server on `0.0.0.0:4200` with a container-specific proxy file that forwards `/api` requests to the Compose service name `backend`. A `compose.yaml` file defines both services, publishes ports 5000 and 4200 on the host, and mounts the trained model and the sample record into the backend as read-only volumes. The model is deliberately excluded from the images and from version control because it is a generated artifact. `.dockerignore` files keep virtual environments, `node_modules`, caches, and generated files out of the build contexts. The built images were 479 MB (backend) and 438 MB (frontend) (Figure X).

**Repository and continuous integration.** All source code and deployment files are kept in a single GitHub repository (https://github.com/Huzaif072/iotid20-intrusion-detection). Three GitHub Actions workflows run on pushes and pull requests to the main branch: (1) a full-stack workflow that runs the pytest suite against a mock model and builds the Angular application; (2) a Docker workflow that validates the Compose file and builds both images on a clean GitHub-hosted runner; and (3) a Pages workflow that deploys a static build of the frontend.

**Verification evidence.** The application was first run locally without containers (Figures X and X). It was then started with `docker compose up --build`; both containers were reported as running on the expected ports (Figures X and X), and a prediction was returned through the containerized frontend and backend (Figure X). The CI runs completed successfully (Figures X and X).

**Scope of the containers.** The Docker services serve the trained Random Forest baseline. The planned evaluation experiments on duplicate records and identifier-based features are run separately from the containers and are described in the experimental design.

**Limitations.** A successful Docker build shows that the images build from the committed files. It does not show model accuracy, reproduction of the reference study, production readiness, or continuous deployment. CI uses a mock model for API tests and does not retrain or load the trained model. The Compose setup uses the Angular development server and Flask's built-in server, which are suitable for local demonstration but not for a hardened production deployment. The static GitHub Pages site cannot perform predictions because it has no backend. The reported accuracy comes from a stratified record-level random split and may be optimistic.

---

## Appendix: Issues Encountered and Resolutions

| Issue | Cause | Resolution |
|---|---|---|
| Docker Desktop failed with "unable to install its distros" | Corrupted Docker WSL distribution | Ran `wsl --shutdown`, unregistered the `docker-desktop` distribution, and restarted Docker Desktop |
| Backend unreachable from outside its container | Flask was bound to `127.0.0.1` | Changed `app.run` to `host="0.0.0.0"` |
| Frontend container could not reach the API | Dev-server proxy pointed to `127.0.0.1` | Added `proxy.conf.docker.json` targeting `http://backend:5000` |
| Trained model not available in the image | Model file is generated locally and Git-ignored | Mounted `backend/models` and `test_payload.json` as read-only volumes |
| Risk of model and library version mismatch | Version ranges in `requirements.txt` | Pinned exact versions (scikit-learn 1.9.1 and others) |
