from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
import os

def diagram_generator_tool(file_summaries: list):
    """Generate a Mermaid.js architecture diagram from file summaries."""
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.3,
        api_key=os.getenv("OPENAI_API_KEY")
    )
    files_text = "\n".join([
        f"- {f['filename']} ({f['language']}): {f['summary'][:100]}"
        for f in file_summaries[:10]
    ])
    prompt = PromptTemplate(
        input_variables=["files_text"],
        template="""Create a Mermaid.js flowchart diagram showing the architecture of this project.

Files:
{files_text}

Requirements:
- Use graph TD (top-down) direction
- Each file is a node
- Show data flow between files
- Use proper Mermaid syntax
- Keep it readable, max 12 nodes

Return only the Mermaid code block starting with \`\`\`mermaid and ending with \`\`\`.

Diagram:"""
    )
    chain = prompt | llm
    response = chain.invoke({"files_text": files_text})
    return response.content.strip()

if __name__ == "__main__":
    result = diagram_generator_tool([
        {"filename": "main.py", "language": "Python", "summary": "Entry point"},
        {"filename": "utils.py", "language": "Python", "summary": "Helpers"}
    ])
    print(result[:200])