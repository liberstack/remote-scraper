# test_jobs.py - O fiscal do seu projeto

from main import limpar_vagas

# A gente cria umas vagas FAKES, igual as que a API manda,
# pra testar sem precisar de internet

def test_filtra_so_por_palavra_chave():
    # O config.json tá com "python", então ele só pode deixar passar Python
    vagas_fakes = [
        {"position": "Dev Python Jr", "company": "Empresa X", "salary": "5000", "url": "link1", "tags": ["python"]},
        {"position": "Dev Java Pleno", "company": "Empresa Y", "salary": "6000", "url": "link2", "tags": ["java"]},
    ]

    resultado = limpar_vagas(vagas_fakes)

    # Tem que sobrar SÓ 1, a de Python. A de Java tem que ser jogada fora
    assert len(resultado) == 1
    assert resultado[0]["titulo"] == "Dev Python Jr"

def test_salario_vazio_vira_nao_informado():
    # Aqui a gente cria a LACUNA de propósito: vaga sem salário
    vagas_fakes = [
        {"position": "Dev Python Jr", "company": "Empresa X", "salary": "", "url": "link1", "tags": []},
        {"position": "Dev Python Jr", "company": "Empresa Z", "salary": None, "url": "link2", "tags": []},
    ]

    resultado = limpar_vagas(vagas_fakes)

    # Ele NÃO pode travar, tem que transformar em "Não informado"
    assert resultado[0]["salario"] == "Não informado"
    assert resultado[1]["salario"] == "Não informado"

def test_nao_trava_quando_vem_vaga_incompleta():
    # Outra lacuna: vaga sem empresa, sem tags
    vagas_fakes = [
        {"position": "Dev Python Jr"},
    ]

    resultado = limpar_vagas(vagas_fakes)

    # Tem que passar mesmo assim
    assert len(resultado) == 1
    assert resultado[0]["empresa"] == "Sem empresa"