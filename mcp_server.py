from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.prompts import base
from pydantic import Field
mcp = FastMCP("DocumentMCP", log_level="ERROR")


docs = {
    "deposition.md": "This deposition covers the testimony of Angela Smith, P.E.",
    "report.pdf": "The report details the state of a 20m condenser tower.",
    "financials.docx": "These financials outline the project's budget and expenditures.",
    "outlook.pdf": "This document presents the projected future performance of the system.",
    "plan.md": "The plan outlines the steps for the project's implementation.",
    "spec.txt": "These specifications define the technical requirements for the equipment.",
}

# Tools
@mcp.tool(
    name="read_doc_content",
    description="This tool reads the content of a document and return it as a string."
)
def read_doc_content(
    doc: str = Field(description="Id of the document to read")
    )-> str:
    if doc in docs:
        return docs[doc]
    raise Exception(f"Document '{doc}' not found. Are you sure you typed it correctly?")

@mcp.tool(
    name="edit_doc_content",
    description="Edit the document by replacing a string in the content with the new string"
)
def edit_doc_content(
    doc: str            = Field(description="Id of the document to edit"),
    old_content: str    = Field(description="Old content in the document to search and replace. Must march exactly, including whitespace"),
    new_content:str     = Field(description="String to replace the old content with")
):
    if doc == "" or doc is None:
        raise ValueError(f"doc id cannot be empty. Please pass a valid argument.")
    if old_content == "" or old_content is None:
        raise ValueError(f"old_content cannot be empty. Please pass a valid argument.")
    try:
        docs[doc] = docs[doc].replace(old_content, new_content)
    except Exception as e:
        raise e    

# Resources
@mcp.resource(
    "docs://documents",
    mime_type="application/json"
)
def list_docs() -> list[str]:
    return list(docs.keys())

@mcp.resource(
    "docs://documents/{doc_id}",
    mime_type="text/plain"
)
def fetch_doc(doc_id:str) -> str:
    if doc_id not in docs:
       raise ValueError(f"Doc with id {doc_id} not found")
    return docs[doc_id]

# Prompts
@mcp.prompt(
    name="format",
    description="Rewrites the content of the document in markdown format"
)
def format_document(
    doc_id: str = Field(description="The document to format")
) -> list[base.Message]:
    prompt=f"""
        The user wants to reformat {doc_id} to markdown.
        Make sure to add appropriate titles, headers , line breaks etc as necessary.
        Use the 'edit_doc_content' tool to edit the content of the document.
        After the document has been edit, use the 'read_doc_content' tool to read the updated content.
    """
    
    return [base.UserMessage(prompt)]
# TODO: Write a prompt to summarize a doc


if __name__ == "__main__":
    mcp.run(transport="stdio")
