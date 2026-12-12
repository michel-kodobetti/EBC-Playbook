---
name: fastapi-mongo-api
description: Extend FastAPI and MongoDB endpoints for playbooks, questions, teams and progress.
---

# FastAPI and MongoDB API

## Purpose

Use this skill for backend routes and MongoDB persistence.

## Rules

- Keep routes under `/api`.
- Validate all externally controlled values with Pydantic.
- Convert MongoDB ObjectIds with `oid_str`.
- Remove secrets and password hashes from API responses.
- Reject invalid levels, categories, IDs and durations.
- Protect coach/admin mutations with `get_current_principal`.
- Use projections on potentially large collections.
- Use startup seeding only for initial or missing seed data.

## Example

```python
@api_router.post("/questions")
async def create_question(
    payload: QuestionCreateRequest,
    principal: dict = Depends(get_current_principal),
):
    require_role(principal, {"coach", "admin"})
```
