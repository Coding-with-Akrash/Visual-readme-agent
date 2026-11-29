import os
import sys
import yaml
import json
import argparse
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Optional, Annotated
from operator import add

from tools.repo_crawler import repo_crawler_tool
from tools.code_summarizer import code_summarizer_tool
from tools.diagram_generator import diagram_generator_tool
from tools.readme_composer import readme_composer_tool
from tools.deploy_trigger import deploy_trigger_tool

load_dotenv()

with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

class AgentState(TypedDict):
    repo_owner: str
    repo_name: str
    repo_data: dict
    file_summaries: List[dict]
    architecture_diagram: str
    visual_readme: str
    deploy_result: Optional[dict]
    messages: Annotated[list, add]

llm = ChatOpenAI(
    model=config["agent"]["model"],
    temperature=config["agent"]["temperature"],
    api_key=os.getenv("OPENAI_API_KEY")
)

def crawl_node(state: AgentState):
    """Fetch repo structure and metadata from GitHub API."""
    owner = state.get("repo_owner", "")
    name = state.get("repo_name", "")
    repo_data = repo_crawler_tool(owner, name)
    return {
        "repo_data": repo_data,
        "messages": [f"Crawled {owner}/{name} ({repo_data.get('file_count', 0)} files)"]
    }

def summarize_node(state: AgentState):
    """Summarize key code files."""
    repo_data = state.get("repo_data", [])
    summaries = []
    for f in repo_data.get("files", [])[:config["tools"]["repo_crawler"]["max_files"]]:
        summary = code_summarizer_tool(f.get("name", ""), f.get("content", ""))
        summaries.append({
            "filename": f.get("name", ""),
            "path": f.get("path", ""),
            "summary": summary,
            "language": f.get("language", "unknown")
        })
    return {
        "file_summaries": summaries,
        "messages": [f"Summarized {len(summaries)} files"]
    }

def diagram_node(state: AgentState):
    """Generate Mermaid architecture diagram."""
    file_summaries = state.get("file_summaries", [])
    diagram = diagram_generator_tool(file_summaries)
    return {
        "architecture_diagram": diagram,
        "messages": ["Architecture diagram generated"]
    }

def compose_node(state: AgentState):
    """Compose the visual README."""
    repo_data = state.get("repo_data", {})
    file_summaries = state.get("file_summaries", [])
    diagram = state.get("architecture_diagram", "")
    readme = readme_composer_tool(repo_data, file_summaries, diagram)

    output_dir = os.getenv("OUTPUT_DIR", "demo")
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme)

    return {
        "visual_readme": readme,
        "messages": [f"Visual README saved to {output_dir}/README.md"]
    }

def deploy_node(state: AgentState):
    """Optional deploy to GitHub Pages."""
    if config["tools"]["deploy_trigger"]["enabled"]:
        result = deploy_trigger_tool(state.get("repo_owner", ""), state.get("repo_name", ""))
        return {
            "deploy_result": result,
            "messages": [f"Deployed to GitHub Pages: {result.get('url', '')}"]
        }
    return {
        "deploy_result": None,
        "messages": ["Deploy disabled in config"]
    }

workflow = StateGraph(AgentState)

workflow.add_node("crawl", crawl_node)
workflow.add_node("summarize", summarize_node)
workflow.add_node("diagram", diagram_node)
workflow.add_node("compose", compose_node)
workflow.add_node("deploy", deploy_node)

workflow.set_entry_point("crawl")
workflow.add_edge("crawl", "summarize")
workflow.add_edge("summarize", "diagram")
workflow.add_edge("diagram", "compose")
workflow.add_edge("compose", "deploy")
workflow.add_edge("deploy", END)

app = workflow.compile()

def run_agent(repo_owner: str, repo_name: str):
    initial_state = {
        "repo_owner": repo_owner,
        "repo_name": repo_name,
        "repo_data": {},
        "file_summaries": [],
        "architecture_diagram": "",
        "visual_readme": "",
        "deploy_result": None,
        "messages": []
    }
    result = app.invoke(initial_state)
    for msg in result["messages"]:
        print(msg)
    return result

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True, help="Repository in owner/name format")
    args = parser.parse_args()
    parts = args.repo.split("/")
    if len(parts) != 2:
        print("Error: --repo must be in owner/name format")
        sys.exit(1)
    run_agent(parts[0], parts[1])