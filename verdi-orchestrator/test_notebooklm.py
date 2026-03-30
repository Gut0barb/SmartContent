import os
import sys
from dotenv import load_dotenv

sys.path.append(os.path.join(os.path.dirname(__file__), "backend"))
load_dotenv(os.path.join(os.path.dirname(__file__), "backend", ".env"))

from backend.services.notebooklm_service import generate_notebooklm_artifacts

def main():
    theme = "A Inteligência Artificial no mercado financeiro"
    article_content = "A inteligência artificial transformou a maneira como bancos e corretoras operam. Desde a detecção de fraudes em tempo real até a análise de risco de crédito, os algoritmos são capazes de processar milhões de transações por segundo. Além disso, os robôs de investimento (robo-advisors) democratizaram o acesso a portfólios diversificados para pequenos investidores, enquanto fundos quantitativos utilizam machine learning para identificar padrões e executar negociações de alta frequência (HFT) no mercado de ações."
    
    print("Testing generate_notebooklm_artifacts...")
    output_html = generate_notebooklm_artifacts(theme, article_content)
    
    with open("test_output_dashboard.html", "w", encoding="utf-8") as f:
        f.write(output_html)
        
    print("Test complete. Output written to test_output_dashboard.html.")
    print("Length of output HTML:", len(output_html))

if __name__ == "__main__":
    main()
