# FastAPIMongoAPI

Dynamic FastAPI REST API with MongoDB Atlas. No Pydantic models; JSON is saved as-is. Entity/collection name is dynamic via the path.

## Endpoints

- `GET /{entity}`: Fetch all documents from a collection
- `GET /{entity}/{item_id}`: Fetch one document by ObjectId
- `POST /{entity}`: Save a new JSON object exactly as received
- `PUT /{entity}/{item_id}`: Update fields of a document by ObjectId

ObjectIds are serialized to strings in responses.

## Environment variables

- `MONGODB_URI`: MongoDB Atlas connection string
- `DB_NAME`: Database name

## Run locally

```bash
python -m venv .venv
. .venv/Scripts/activate  # Windows
# source .venv/bin/activate  # Linux/macOS
pip install -r requirements.txt
set MONGODB_URI="your-atlas-uri" && set DB_NAME="your-db"  # Windows PowerShell: $env:MONGODB_URI="..."; $env:DB_NAME="..."
uvicorn main:app --reload --port 8000
```

Open `http://127.0.0.1:8000/docs` for Swagger UI.

## Deploy to GitHub

```bash
git init
git add .
git commit -m "Initial commit: FastAPIMongoAPI"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```

## Deploy on PythonAnywhere

1. Create a Python virtualenv on PythonAnywhere and install deps:
   ```bash
   pip install -r /path/to/your/repo/requirements.txt
   ```
2. In the Web tab, set the WSGI configuration file to point to `pythonanywhere_wsgi.py` in your repo.
3. In the Web tab → Environment variables, set `MONGODB_URI` and `DB_NAME`.
4. Reload the web app.

Your app entry is `main:app` (ASGI). The WSGI config imports it as `application` for PythonAnywhere.

## CI/CD: GitHub Actions → PythonAnywhere

On push to `main`, a workflow deploys to PythonAnywhere via SSH.

Set the following GitHub repository secrets:

- `PA_SSH_PRIVATE_KEY`: Private key matching your PythonAnywhere authorized key
- `PA_SSH_HOST`: SSH host (e.g. `ssh.pythonanywhere.com`)
- `PA_USERNAME`: Your PythonAnywhere username
- `PA_APP_DIR`: Absolute path on PythonAnywhere to deploy into (e.g. `/home/<user>/sites/test-1`)
- `GIT_REMOTE_URL`: Repo URL (e.g. `https://github.com/<user>/test-1.git`)
- `PA_SITE`: Your PythonAnywhere webapp domain (e.g. `<user>.pythonanywhere.com`)

Workflow location: `.github/workflows/deploy.yml`.

The workflow will:
- Clone or update the repo in `PA_APP_DIR`
- Create/ensure venv at `$HOME/.virtualenvs/test-1`
- Install `requirements.txt`
- Reload the web app using `pa_reload_webapp.py`

Ensure in PythonAnywhere Web tab:
- WSGI config file points to `pythonanywhere_wsgi.py` in `PA_APP_DIR`
- Environment variables `MONGODB_URI` and `DB_NAME` are set

## Notes

- This API does not enforce schemas; data is saved exactly as sent.
- Ensure Atlas network access allows PythonAnywhere's outbound IPs.
