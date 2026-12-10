import html
import json
import time
from pathlib import Path

import pandas as pd
import requests

BASE = Path(__file__).parent
API = "https://remoteok.com/api"

# 1. LER O CONFIG
with open(BASE / "config.json", encoding="utf-8") as f:
    config = json.load(f)


# 2. BUSCAR - só RemoteOK
def buscar_vagas():
    # A API devolve só as ~100 vagas mais recentes por chamada,
    # então busca o feed geral + uma chamada por palavra-chave (tag)
    vagas = {}
    for tag in [None] + config["palavras_chave"]:
        nome = tag or "feed geral"
        try:
            r = requests.get(
                API,
                params={"tags": tag} if tag else None,
                headers={"User-Agent": "Mozilla/5.0"},
                timeout=30,
            )
            r.raise_for_status()
            # item sem "position" é o aviso legal da API, não é vaga
            achadas = [v for v in r.json() if v.get("position")]
        except (requests.RequestException, ValueError) as erro:
            print(f"RemoteOK falhou em '{nome}': {erro}")
            continue

        for v in achadas:
            vagas[v.get("id") or v.get("url")] = v  # remove repetidas
        print(f"{nome}: {len(achadas)} vagas")
        time.sleep(1)  # pra não tomar bloqueio

    print(f"Total sem repetidas: {len(vagas)}")
    # mais recentes primeiro
    return sorted(vagas.values(), key=lambda v: v.get("date") or "", reverse=True)


def formatar_salario(v):
    minimo = v.get("salary_min") or 0
    maximo = v.get("salary_max") or 0
    if minimo and maximo:
        return f"US$ {minimo} - {maximo}"
    if minimo or maximo:
        return f"US$ {minimo or maximo}"
    return v.get("salary") or "Não informado"


# 3. LIMPAR
def limpar_vagas(vagas_brutas):
    vagas_limpas = []
    for v in vagas_brutas:
        titulo = html.unescape(v.get("position") or "Sem título")
        tags = v.get("tags") or []
        texto_completo = (titulo + " " + " ".join(tags)).lower()

        # 1. Tem que ter PELO MENOS UMA palavra boa
        if not any(p.lower() in texto_completo for p in config["palavras_chave"]):
            continue

        # 2. Não pode ter NENHUMA palavra ruim no título
        if any(p.lower() in titulo.lower() for p in config.get("excluir", [])):
            continue

        vagas_limpas.append({
            "titulo": titulo,
            "empresa": html.unescape(v.get("company") or "Sem empresa"),
            "salario": formatar_salario(v),
            "link": v.get("url", ""),
            "tags": ", ".join(tags),
        })
        if len(vagas_limpas) >= config["quantas_vagas"]:
            break
    return vagas_limpas


# 4. SALVAR DENTRO DA PASTA data/
def salvar_tudo(vagas):
    pasta = BASE / "data"
    pasta.mkdir(exist_ok=True)

    with open(pasta / "vagas.json", "w", encoding="utf-8") as f:
        json.dump(vagas, f, indent=2, ensure_ascii=False)

    pd.DataFrame(vagas).to_excel(pasta / "vagas.xlsx", index=False)

    with open(pasta / "vagas.md", "w", encoding="utf-8") as f:
        f.write("# Vagas RemoteOK\n\n")
        for vaga in vagas:
            f.write(f"- **{vaga['titulo']}** - {vaga['empresa']} - {vaga['salario']} - {vaga['link']}\n")


def main():
    brutas = buscar_vagas()
    if not brutas:
        print("Nada veio da RemoteOK. Mantive os arquivos anteriores.")
        return
    limpas = limpar_vagas(brutas)
    salvar_tudo(limpas)
    print(f"Prontinho! Salvei {len(limpas)} vagas em data/")


if __name__ == "__main__":
    main()