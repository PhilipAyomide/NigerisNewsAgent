# Technical architecture

Use a modular Python backend with Supabase PostgreSQL for persistence. Start with independently runnable workers and Telegram as the primary interface. GitHub Actions is the proposed initial scheduler. Scheduled runs can be delayed. A FastAPI interface and Next.js dashboard can follow the core workflow.

The planned flow is collection, normalization, duplicate detection and story grouping, storage, research and verification, ranking, drafting and human review, then delivery. Store timestamps in UTC and display Africa/Lagos time. Keep source metadata and links, with original generated drafts and research evidence.

Separate collectors, processing, intelligence, editorial, database and notification modules as features are implemented. Prefer official RSS or APIs where available and permitted webpage extraction as a fallback. Do not bypass access restrictions. Record failed source checks and avoid duplicate notifications.

Initial implementation contains a source registry and local settings only. Supabase, Telegram, AI providers, email, scheduling and dashboard integrations remain to be implemented and tested. Choose providers after checking current availability and costs.
