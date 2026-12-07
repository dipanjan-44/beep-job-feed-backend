
# Notes

- Fixed experience parsing to use the lowest number in a range.
- Made city aliases and casing normalization case-insensitive.
- Fixed duplicate detection using normalized company, title and city.
- Removed common tracking parameters when comparing job URLs.
- Added search() with city, role and fresher filters.
- Search results are sorted by newest posting date.
- Added FastAPI GET /jobs and /health endpoints.
- No tests or original job records were modified or removed.