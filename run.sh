#!/bin/sh
cd "$(dirname "$0")"
. .venv/bin/activate
streamlit run app.py
