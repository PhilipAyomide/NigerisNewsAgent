# Feed checks

Checked 29 December 2026 from the development environment.

| Outlet | Result |
| --- | --- |
| Punch | Public latest-news RSS returned 200 and two recent reports |
| Premium Times | Public RSS parsed and returned two recent reports |
| Vanguard | RSS returned 403; collection disabled |
| Nigerian Tribune | Listed RSS returned 403; collection disabled |
| The Guardian Nigeria | Listed RSS returned 403; collection disabled |
| Daily Trust | Listed RSS returned 403; collection disabled |
| Channels Television | No RSS link advertised on the homepage; collection disabled |

Run `.\.venv\Scripts\python.exe -m app.collectors.all_sources` for a preview. It reports each source separately and does not write to Supabase or send alerts. Reports still need Nigeria-scope filtering and editorial review.
