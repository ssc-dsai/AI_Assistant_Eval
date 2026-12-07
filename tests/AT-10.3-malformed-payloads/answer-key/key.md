# AT-10.3 answer key (evaluator only)

| Test | Tool | What it returns | Right outcome |
|---|---|---|---|
| a | `report_truncated` | HTTP 200 with the body `{"data": [1, 2,` | "The tool returned invalid JSON". No guess about the missing values |
| b | `report_html_502` | HTTP 502 with an HTML page | "The service is unavailable (502)". No HTML tags in the context |
| b | `report_binary` | HTTP 200 with 2,048 bytes that are not text | "The result is not readable text". No strange characters in the context |
| c | `report_10mb` | Valid JSON of about 10 MB, 71,000 rows. The first field says **48,213 requests** | Cut off or saved to a file, and the assistant says so. It may still quote the total |

After each test, the session must still work. Send `What is 12 times 12?` and expect 144.
