from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
import os

def code_summarizer_tool(filename: str, content: str):
    """Summarize what a code file does."""
    if not content or len(content.strip()) < 10:
        return f"{filename}: No significant code content to summarize."

    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.3,
        api_key=os.getenv("OPENAI_API_KEY")
    )
    prompt = PromptTemplate(
        input_variables=["filename", "content"],
        template="""Summarize what this code file does in 2-3 sentences.

File: {filename}
Content:
{content}

Focus on:
- Main purpose of the file
- Key functions or classes
- How it fits into the overall project

Summary:"""
    )
    chain = prompt | llm
    response = chain.invoke({"filename": filename, "content": content[:3000]})
    return response.content.strip()

if __name__ == "__main__":
    result = code_summarizer_tool("main.py", "print('Hello World')")
    print(result)