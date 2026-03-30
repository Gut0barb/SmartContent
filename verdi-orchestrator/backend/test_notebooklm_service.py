import os
from dotenv import load_dotenv
from services.notebooklm_service import generate_notebooklm_artifacts

load_dotenv()

theme = "Sustentabilidade na Remediação"
article_content = "O gerenciamento de áreas contaminadas deve considerar os pilares da sustentabilidade: ambiental, social e econômico. A remediação sustentável busca o melhor balanço benefício-custo."

print(f"Testing NotebookLM for theme: {theme}")
result = generate_notebooklm_artifacts(theme, article_content)

if result:
    print("SUCCESS: NotebookLM generated something.")
    if "graph TD" in result:
        print("Mermaid Mind Map found.")
    else:
        print("Mermaid Mind Map MISSING or invalid.")
    
    if "📚 Guia de Estudos e Insights" in result:
        print("Study Guide found.")
    else:
        print("Study Guide MISSING or invalid.")
    
    with open("test_notebooklm_output.html", "w", encoding="utf-8") as f:
        f.write(result)
    print("Output saved to test_notebooklm_output.html")
else:
    print("FAILURE: NotebookLM returned nothing.")
