# potb-treatment-engine

Microservice for **Precision Oncology Tumor Board** (Forge REF-2159).

- GitHub: https://github.com/alekhyaakkiraju-droid/potb-treatment-engine
- Infra manifests: https://github.com/alekhyaakkiraju-droid/potb-infra
- Pipeline: shift-left (Gitleaks → Semgrep → Trivy → ACR → AKS)

## Run locally

See Dockerfile and service-specific source layout in this repo.

## Deploy

GitHub Actions workflow `.github/workflows/deploy.yml` — set `dry_run: false` and Azure secrets when ready.
