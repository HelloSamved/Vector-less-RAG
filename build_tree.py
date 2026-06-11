import json
import re
import google
from google import genai
from google.genai import types
from read_api import read_api_key

print("--- Robust Narrative Parser Launching ---")

API_key=read_api_key('vectorlessrag/api_key.txt')

client= google.genai.Client(api_key= API_key)

# Load your massive text file
with open("sample.txt", "r", encoding="utf-8") as f:
    story_text = f.read()

# Programmatically split the text by clear markers (e.g., "Arc:" or "Chapter")
# This prevents the LLM from needing to generate the whole structure from scratch
arcs = re.split(r'(?=Arc \d+:|Chapter \d+:)', story_text)

tree_nodes = []

print(f"Detected {len(arcs)} distinct narrative segments. Processing sequentially...")

for index, arc_content in enumerate(arcs):
    if not arc_content.strip():
        continue
        
    # Take just the first 200 words to create a title/summary safely
    preview = " ".join(arc_content.split()[:200])
    
    # Quick, cheap call to get a micro-summary for this single block
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=f"Identify the Title and provide a 1-sentence summary of this section:\n\n{preview}"
    )
    
    node_id = f"ARC_{index}"
    tree_nodes.append({
        "node_id": node_id,
        "title": f"Segment {index}",
        "summary": response.text.strip(),
        "exact_text": arc_content.strip() # Keep the full text stored safely in Python memory
    })

# Save the safely constructed tree map
final_tree = {"nodes": tree_nodes}
with open("charter_tree.json", "w") as f:
    json.dump(final_tree, f, indent=4)

print("Successfully generated stable structural index without hitting output limits!")