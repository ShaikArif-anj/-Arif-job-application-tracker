# CareerTrack – Phase 1 design
Option B: Job Application Tracker. Single-user localhost learning application.
## Requirements
Add, list newest applied date first, view by ID, filter by status/partial company name, edit, delete, PDF upload/replace/view, dashboard counts. Show clear errors and never commit credentials.
## Architecture
Browser (127.0.0.1:5500) -> HTTP JSON or multipart/form-data -> FastAPI (127.0.0.1:8002) -> SQLAlchemy -> PostgreSQL (127.0.0.1:5432). PDF bytes are stored on local disk; the database stores a UUID filename and original display name. CORS allows only the two intended frontend origins. The backend has no login and must stay on localhost.
## Table
applications: id INTEGER primary key, company VARCHAR(150) NOT NULL, role VARCHAR(150) NOT NULL, date_applied DATE NOT NULL, status VARCHAR(20) NOT NULL (CHECK allowed values), job_link TEXT optional, notes TEXT optional, resume_path VARCHAR(80) optional, resume_name VARCHAR(255) optional, created_at timestamp with timezone.
## Endpoints
GET /health; POST /applications (201); GET /applications (200, filters status/company); GET /applications/{id} (200/404); PUT /applications/{id} (200/404); DELETE /applications/{id} (200/404); POST /applications/{id}/resume (200/400/404); GET /applications/{id}/resume (200/404); GET /dashboard (200).
Validation errors from Pydantic are 422; malformed, oversized, encrypted or wrong-type files return 400; unexpected database errors return 500 with a generic message.
## Eleven design answers
1. Folder storage keeps PDF binary files separate from structured data.
2. Store generated relative filename and original display name in the application record.
3. Reject files over 5 MiB, non-PDF extensions/MIME and invalid PDFs. Validate the real content using pypdf.
4. A Pydantic enum plus a database CHECK limits status to Applied, Interview, Offer, Rejected.
5. Dates in the future are rejected because a recorded application must already have been sent.
6. Each application owns its own independently named copy. Delete that copy after successful database delete or replacement. Cleanup failures are logged; crash-safe cross-system transactions are not implemented.
7. Company, role, date and status required; link, notes and PDF optional.
8. SQL GROUP BY and COUNT calculate dashboard counts; missing categories have zero counts.
9. Nonexistent IDs return 404.
10. UUID filenames prevent overwrites even when original names match.
11. Zero counts and an explicit empty list message.
## Future AI
OCR/text extraction and resume/JD matching are future work, not implemented in this phase.
