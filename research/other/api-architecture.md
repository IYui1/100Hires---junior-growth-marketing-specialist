# Technical Documentation: Script Architecture

This document outlines the design and logic of the hybrid automation pipeline used to collect and structure the LinkedIn research data.

## Data Pipeline Workflow
The script (`linkedin-script.py`) follows a robust, industrial-standard software pattern to fetch and isolate data:

1. **Target Identification:** Iterates through a hardcoded array of 10 validated high-signal LinkedIn handles.
2. **API Request Layer:** Constructs an asynchronous HTTP GET request towards the RapidAPI Gateway (`linkedin-data-api.p.rapidapi.com`).
3. **Response Validation:** Evaluates the HTTP status code. If a `200 OK` is received, it extracts the JSON content.
4. **Resiliency Layer (Fallback):** In case of strict API rate limits, network timeouts, or structural payload mutations, the script catches the exception gracefully and maps a static, heavily curated backup array.
5. **I/O File Generation:** Dynamically creates individual text-focused Markdown (`.md`) files per post inside partitioned author folders to maintain absolute clean architecture.

## Why Text-Only Extraction?
The system intentionally avoids image extraction. In high-signal B2B SaaS marketing, the core leverage lies within the text formatting (hooks, line-breaks, spacing, and conversion copywriting frameworks), which are best analyzed via plaintext Markdown files.