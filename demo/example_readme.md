# My Project

![Python](https://img.shields.io/badge/Python-3.11-blue)
![License: MIT](https://img.shields.io/badge/License-MIT-green)

## Description
A productivity tool that automates freelance invoicing and client management.

## Table of Contents
- [Installation](#installation)
- [Usage](#usage)
- [Architecture](#architecture)

## Installation
```bash
pip install -r requirements.txt
python main.py
```

## Usage
```python
from main import app
app.run()
```

## Architecture

```mermaid
graph TD
    A[main.py] --> B[utils.py]
    A --> C[config.yaml]
```

## File Structure
- main.py (Python)
- utils.py (Python)
- config.yaml (YAML)

## License
MIT