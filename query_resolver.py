import json
import google
from google.genai import types
from read_api import read_api_key

#Get API key from file:
API_key=read_api_key('vectorlessrag/api_key.txt')

client= google.genai.Client(api_key= API_key)

#Loading json tree:
with open('output_tree.json', 'r') as json_file:
    tree_data= json.load(json_file)

# The tricky question that usually breaks standard Vector RAG
user_query = "Can I drive my car during a Clean Air Alert?"
print(f"User Query: '{user_query}'\n")

#Tree Routing:
routing_instruction = """
You are an intelligent routing agent. Review the provided JSON structural tree map of a legal document.
Based on the user's query, determine ALL node IDs that are relevant or must be cross-referenced to provide a complete, non-contradictory answer.

Output strictly in this JSON format:
{
  "selected_nodes": ["NODE_ID_1", "NODE_ID_2"]
}
"""

print("Step A: Analyzing the structural tree map for relevant nodes...")
routing_response = client.models.generate_content(
    model='gemini-2.5-flash',
    contents=f"Tree Map:\n{json.dumps(tree_data, indent=2)}\n\nUser Query: {user_query}",
    config=types.GenerateContentConfig(
        system_instruction=routing_instruction,
        response_mime_type="application/json",
        temperature=0.0
    )
)

routing_result= json.loads(routing_response.text)
selected_nodes= routing_result.get("selected_nodes", [])
print(f"-> Gemini selected these nodes to read: {selected_nodes}\n")

#Context Grading:
gathered_context = []
for node in tree_data.get("nodes", []):
    if node.get("node_id") in selected_nodes:
        gathered_context.append(f"Section: {node['title']}\nContent: {node['exact_text']}")

full_context_text = "\n\n".join(gathered_context)

#Final Generation:
generation_instruction = """
You are a precise legal assistant. Answer the user's question using ONLY the provided document context.
Pay close attention to exceptions, conditions, or rules that override one another across different sections.
"""

print("Step B: Sending unbroken, combined context to Gemini for final answer...")
final_response = client.models.generate_content(
    model='gemini-2.5-flash',
    contents=f"Context:\n{full_context_text}\n\nQuestion: {user_query}",
    config=types.GenerateContentConfig(
        system_instruction=generation_instruction,
        temperature=0.1
    )
)

print(final_response.text)