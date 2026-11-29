from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
import os

def readme_composer_tool(repo_data: dict, file_summaries: list, diagram: str):
    """Compose a visual README with badges, diagrams, and file summaries."""
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.5,
        api_key=os.getenv("OPENAI_API_KEY")
    )
    prompt = PromptTemplate(
        input_variables=["repo_name", "description", "language", "stars", "forks", "files_list", "diagram"],
        template="""Write a professional GitHub README.md for this repository.

Repo: {repo_name}
Description: {description}
Language: {language}
Stars: {stars}
Forks: {forks}

Files:
{files_list}

Architecture Diagram:
{diagram}

Include:
1. Project title and badges (language, license, stars)
2. Description paragraph
3. Table of contents
4. Installation instructions
5. Usage examples
6. Architecture section with Mermaid diagram
7. File structure overview
8. Contributing guidelines
9. License

Write complete Markdown content:"""
    )
    chain = prompt | llm
    response = chain.invoke({
        "repo_name": repo_data.get("name", "repository"),
        "description": repo_data.get("description", "A cool project"),
        "language": repo_data.get("language", "Python"),
        "stars": repo_data.get("stars", 0),
        "forks": repo_data.get("forks", 0),
        "files_list": "\n".join([f"- {f['filename']} ({f['language']})" for f in file_summaries[:10]]),
        "diagram": diagram
    })
    return response.content.strip()

if __name__ == "__main__":
    result = readme_composer_tool(
        {"name": "TestRepo", "description": "A test", "language": "Python", "stars": 10, "forks": 2},
        [{"filename": "main.py", "language": "Python"}],
        "```mermaid\ngraph TD\nA[main] --> B[utils]\n```"
    )
    print(result[:200])