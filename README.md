# eakc-placement

    **Company:** Embedded AI Design Labs Pvt Ltd  
    **Author:** Muhammad Samiullah (Founder & CTO) · muhammadsami@embedailabs.com  
    **Product:** EAKC SaaS — LMS + Digital Product Marketplace + License Management

    ## Purpose
    Placement assistant / staffing, job posting, candidate search, corporate batches, university reports.

    ## Monorepo source
    Developed and validated locally under `eakc-saas/services/api-gateway/app/routers/placement.py` inside the EAKC portal workspace before production split.

    ## Local / staging gate
    1. Develop in monorepo `eakc-saas/`
    2. Run pytest + smoke against API gateway
    3. Promote this service repo only after local + staging validation

## API surface
```
GET /api/v1/placement/jobs
POST /api/v1/placement/apply
GET /api/v1/placement/candidates
```

    ## Related repos
    See org list: eakc-api-gateway, eakc-auth-service, eakc-license-server, eakc-payment-service,
    eakc-download-center, eakc-learning-management, eakc-certification, eakc-placement,
    eakc-admin, eakc-portal, eakc-common-sdk, eakc-documentation.

