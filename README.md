# ConsultBae AI Automation Analyst / Developer Assignment

This repository contains the end-to-end implementation for the ConsultBae AI Automation Analyst / Developer take-home assessment.

## Project Overview

- **Task 1**: Data ingestion, normalization, entity resolution, and PostgreSQL database unification across three disparate candidate/worker datasets.
- **Task 2**: Low-code/no-code n8n workflow for automated LLM skill categorization.
- **Task 3**: Full-stack web application for audio collection and metadata extraction (duration, sample rate, bitrate, loudness).
- **Task 4**: Comprehensive Data Quality Report detailing all planted data anomalies and resolutions.
- **Task 5**: Scaling analysis and system design for high-throughput (5,000+ gig workers) production deployment.

## Repository Structure

```text
consultbae-ai-automation/
├── app/          # Audio Collection Web Application
├── data/         # Raw CSV datasets
├── database/     # Database schemas and connection logic
├── docs/         # Data Quality Report & Architecture documentation
├── n8n/          # n8n exported workflows
├── src/          # Ingestion, cleaning, matching, and ETL pipelines
├── .env          # Environment variables (ignored)
├── .gitignore    # Git ignore configuration
├── README.md     # Project overview and execution instructions
└── requirements.txt
```
