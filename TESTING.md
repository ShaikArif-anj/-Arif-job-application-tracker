# Test evidence – fill in during laptop testing
Run the automated live suite 2–3 times, then manually repeat the UI and Swagger checks. Record actual results, not expected results alone.
| Test | Expected result | Run 1 | Run 2 | Run 3 |
|---|---|---|---|---|
| POST valid application / pgAdmin SELECT | 201, new row | | | |
| Missing company | 422 | | | |
| Invalid status Maybe | 422, no row | | | |
| Get existing ID | 200 correct record | | | |
| Get missing ID | 404 | | | |
| Filter status | Matching only | | | |
| Partial company filter | Matching only | | | |
| Upload valid PDF / view | PDF opens | | | |
| Upload DOCX | 400 | | | |
| Upload oversized PDF | 400 | | | |
| Upload corrupt PDF | 400 | | | |
| Upload scanned PDF | 200 | | | |
| Same name twice | Both retained | | | |
| Update status in UI / pgAdmin | Row updated | | | |
| Delete / read deleted ID | 404 after delete | | | |
| Dashboard | Manual counts match | | | |
| Browser all operations | Correct UI and errors | | | |
## pgAdmin verification
On job_tracker_db execute SELECT * FROM applications ORDER BY id DESC; and SELECT status, COUNT(*) FROM applications GROUP BY status;
## Demo
Show app, explain design and endpoints, explain 3 design decisions, show 2 Swagger tests and a real issue fixed.
