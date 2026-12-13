import os, json, datetime
import markdown
from weasyprint import HTML
from google import genai

# 1. Identificar dia da semana em Brasilia (UTC-3)
brt = datetime.timezone(datetime.timedelta(hours=-3))
hoje = datetime.datetime.now(brt)
dias = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
dia_semana = dias[hoje.weekday()]

with open("dados_academicos.json", "r", encoding="utf-8") as f:
    db = json.load(f)

aulas_hoje = [d for d in db["disciplinas"] if dia_semana in d["dias"]]
if not aulas_hoje:
    print(f"Sem aulas cadastradas para {dia_semana}. Encerrando.")
    exit(0)

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

prompt = f"""
Você é um assistente acadêmico sênior. Gere a preparação aprofundada para {dia_semana}, {hoje.strftime('%d/%m/%Y')}.
NÃO omita argumentos nem invente citações ou páginas.
Para cada disciplina abaixo, estruture obrigatoriamente em:
- Revisão do conteúdo anterior (usando o histórico real)
- Introdução ao conteúdo de hoje
- Análise aprofundada dos textos (tese, argumentos, conceitos, citações literais com página)
- Dúvidas e pontos de discussão com o professor
- Objetivos de aprendizagem (3 a 5 pontos)

Dados das disciplinas e textos:
{json.dumps(aulas_hoje, ensure_ascii=False)}
"""

resp = client.models.generate_content(
    model="gemini-2.5-pro",
    contents=prompt
)

html_body = markdown.markdown(resp.text)
html_completo = f"<html><body style='font-family:Georgia,serif;line-height:1.6'>{html_body}</body></html>"

os.makedirs("pdfs", exist_ok=True)
arquivo_pdf = f"pdfs/preparacao_{hoje.strftime('%Y-%m-%d')}.pdf"
HTML(string=html_completo).write_pdf(arquivo_pdf)
print("PDF gerado com sucesso:", arquivo_pdf)
