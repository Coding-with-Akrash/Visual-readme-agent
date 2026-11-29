# Visual README Agent

An autonomous agent that scans your GitHub repositories, reads code structure and commits, and auto-generates a beautiful visual README with architecture diagrams, tech stack badges, and weekly build summaries.

## Demo

Watch the agent transform a messy repo into a visual portfolio: [Link to your Reel]

## Features

- **Repo crawler**: Fetches repo structure, README, and recent commits via GitHub API
- **Code summarizer**: LLM reads key files and explains what the project does
- **Diagram generator**: Creates Mermaid.js architecture diagrams from code structure
- **README composer**: Writes beautiful Markdown + HTML/CSS README
- **Deploy trigger**: Optional GitHub Pages deployment

## Agentic Loop

1. Crawl repo → 2. Summarize code → 3. Generate diagrams → 4. Compose README → 5. Deploy (optional)

## Quick Start

```bash
pip install -r requirements.txt
cp .env.example .env
# Add your GitHub token to .env
python src/agent.py --repo "owner/repo"
```

## Project Structure

```
src/
  agent.py          # Main agent loop
  tools/
    repo_crawler.py           # GitHub API repo scraping
    code_summarizer.py        # LLM code explanation
    diagram_generator.py      # Mermaid.js diagram creation
    readme_composer.py        # Markdown + HTML README writing
    deploy_trigger.py         # GitHub Pages deployment
prompts/
  system_prompt.txt
  summarizer_prompt.txt
  diagram_prompt.txt
  readme_prompt.txt
demo/
  sample_output.md
  example_readme.md
tests/
  test_agent.py
```

## Instagram Content Plan

- **Reel**: "Messy repo → Beautiful visual README in 60 seconds"
- **Carousel**: Before/after: code files → architecture diagram → visual README
- **Story**: "My GitHub portfolio just got a glow-up"

Follow: @yourhandle

## License

MIT