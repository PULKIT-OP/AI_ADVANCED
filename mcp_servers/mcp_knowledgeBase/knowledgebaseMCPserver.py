from fastmcp import FastMCP
import requests
from mcp_rag import search
import logging

logger = logging.getLogger(__name__)

mcp = FastMCP("KnowledgeBase Server")

@mcp.tool()
def search_knowledge_base(query):
    """Searches the Zorvex Technologies company knowledge base: leave, medical, HR, hiring, tech, incident reports and travel expense policies. Tse it for any question about company policies or documents.returns the most relevant passages with their source."""
    result = search(query, top_k=3)
    
    logger.info(f"📚  Knowledge Base Search: {query}")
    for r in result:
        logger.info(f"  ↳ Score: {r['score']:.2f} - {r['source']} - #{r['chunk_id']}")
    
    blocks = []
    for r in result:
        sourceFileName = r["source"]
        chunkID = r["chunk_id"]
        chunkText = r["text"]
        
        header = f"[{sourceFileName} - #{chunkID}]"
        block = f"{header}\n{chunkText}"
        
        blocks.append(block)

    return "\n\n".join(blocks)



mcp.run(show_banner=False)
