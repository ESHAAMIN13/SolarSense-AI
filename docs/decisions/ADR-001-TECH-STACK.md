# ADR-001 Tech Stack

Status: Accepted (2026-12-19)

## Decision
- Frontend: React + Vite, Tailwind CSS, React Router, TanStack Query, React Hook Form + Zod
- Backend: Python + FastAPI + Pydantic
- Database: MongoDB Community Edition
- Auth: short-lived JWT + rotating refresh tokens (HttpOnly cookie), Argon2id password hashing
- Power prediction: pvlib physics baseline + ML correction layer (compare RandomForest with XGBoost/LightGBM, keep the best by measured MAE/RMSE/R2)
- Image analysis: PyTorch transfer-learning CNN (ResNet18 / MobileNet / EfficientNet) + OpenCV preprocessing
- External APIs: weather provider (to be chosen, see ADR-002), Nominatim for geocoding with caching
- Infrastructure: Docker + Nginx

## Changes from the original plan
- YOLO removed: AGPL-3.0 licence conflicts with a commercial product. Dust levels need classification, not detection.
- pvlib added: licence-clean, works for Pakistan without local training data.

## Deferred until measured need
Redis, Celery, load balancer, inverter integration, multiple FastAPI instances.
