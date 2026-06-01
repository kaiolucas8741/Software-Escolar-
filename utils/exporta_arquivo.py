import json
import csv
import os
from banco.conexao import SessaoLocal
from banco.modelos import Aluno, Disciplina, Nota

# Definir a pasta onde os arquivos serão salvos
PASTA_EXPORT = "TXT"

def criar_pasta_se_necessario():
    if not os.path.exists(PASTA_EXPORT): #verificando se a pagina existe, se não existir, criar a pasta
        os.makedirs(PASTA_EXPORT)       # criando a pasta 
        print(f"📁 Pasta '{PASTA_EXPORT}' criada!")

def exportar_alunos_para_txt(caminho_arquivo=None):
    criar_pasta_se_necessario()
    
    if caminho_arquivo is None: #irar criar o caminho para o arquivo, caso n puxe nenhum
        caminho_arquivo = os.path.join(PASTA_EXPORT, "alunos.txt") #criando o caminho do arquivo, dentro da pasta TXT, com o nome alunos.txt
    
    sessao = SessaoLocal() #acessando banco 
    # Exporta cada aluno em formato de relatório legível
    try:
        alunos = sessao.query(Aluno).all() #puxando alunos
        
        with open(caminho_arquivo, 'w', encoding='utf-8') as arquivo:   
            arquivo.write("="*50 + "\n")
            arquivo.write("LISTA DE ALUNOS CADASTRADOS\n")
            arquivo.write("="*50 + "\n\n")
            #puxando a lista de alunos e reescrevendo no arquivo, com a formatação
            for aluno in alunos:
                arquivo.write(f"Matrícula: {aluno.matricula}\n")
                arquivo.write(f"Nome: {aluno.nome}\n")
                arquivo.write(f"Turma: {aluno.turma or 'Não informada'}\n")
                arquivo.write("-"*30 + "\n")
       
            arquivo.write(f"\nTotal de alunos: {len(alunos)}\n")
        # se salvar, ira avisar que deu certo 
        return True, f"Arquivo '{caminho_arquivo}' salvo com sucesso!"
    except Exception as e:
        return False, f"Erro ao exportar: {str(e)}"
    finally:
        sessao.close() 

def exportar_alunos_para_csv(caminho_arquivo=None):
    criar_pasta_se_necessario()
   #no caso de primeiro uso, sempre criar a pasta 
   
    if caminho_arquivo is None:
        caminho_arquivo = os.path.join(PASTA_EXPORT, "alunos.csv")
    
    sessao = SessaoLocal()
    try:
        alunos = sessao.query(Aluno).all()
        #criando e interando o arquivo csv
        with open(caminho_arquivo, 'w', encoding='utf-8', newline='') as arquivo:
            escritor = csv.writer(arquivo, delimiter=';') # exporta registro de alunos em CSV separado por ponto e vírgula
            escritor.writerow(['Matrícula', 'Nome', 'Turma'])
        #puxando alunos, e adcionando formatação    
            for aluno in alunos:
                escritor.writerow([aluno.matricula, aluno.nome, aluno.turma or ''])
        # se salvar, ira avisar que deu certo
        return True, f"Arquivo '{caminho_arquivo}' salvo com sucesso!"
    except Exception as e:
        return False, f"Erro ao exportar: {str(e)}"
    finally:
        sessao.close()

def exportar_alunos_para_json(caminho_arquivo=None):
    criar_pasta_se_necessario()
    
    if caminho_arquivo is None:
        caminho_arquivo = os.path.join(PASTA_EXPORT, "alunos.json")
    #criando o arquivo json e interando com os alunos, para depois formata o json
    # exporta alunos no formato JSON para leitura ou integração
    sessao = SessaoLocal()
    try:
        alunos = sessao.query(Aluno).all()
        
        dados = []
        for aluno in alunos:
            dados.append({
                'matricula': aluno.matricula,
                'nome': aluno.nome,
                'turma': aluno.turma
            })
        #salvando json
        with open(caminho_arquivo, 'w', encoding='utf-8') as arquivo:
            json.dump(dados, arquivo, ensure_ascii=False, indent=4)
        # se salvar, ira avisar que deu certo
        return True, f"Arquivo '{caminho_arquivo}' salvo com sucesso!"
    except Exception as e:
        return False, f"Erro ao exportar: {str(e)}"
    finally:
        sessao.close()

def exportar_notas_para_txt(caminho_arquivo=None):

    criar_pasta_se_necessario()     # Garante que a pasta de exportação exista antes de salvar o arquivo
    
    if caminho_arquivo is None:
        caminho_arquivo = os.path.join(PASTA_EXPORT, "notas.txt")
    sessao = SessaoLocal() # se o caminho n for interado, ele msm cria um para o txt
    try:
        notas = sessao.query(Nota).all()
        
        with open(caminho_arquivo, 'w', encoding='utf-8') as arquivo:
            arquivo.write("="*60 + "\n")
            arquivo.write("RELATÓRIO DE NOTAS\n")
            arquivo.write("="*60 + "\n\n")
            for nota in notas:
                aluno = sessao.query(Aluno).filter(Aluno.id == nota.aluno_id).first()
                disciplina = sessao.query(Disciplina).filter(Disciplina.id == nota.disciplina_id).first()
                # Escreve cada nota com identificação de aluno e disciplina
                arquivo.write(f"Aluno: {aluno.nome} ({aluno.matricula})\n")
                arquivo.write(f"Disciplina: {disciplina.codigo} - {disciplina.nome}\n")
                arquivo.write(f"{nota.bimestre}º Bimestre: {nota.valor}\n")
                arquivo.write("-"*40 + "\n")
            arquivo.write(f"\nTotal de notas lançadas: {len(notas)}\n")
        return True, f"Arquivo '{caminho_arquivo}' salvo com sucesso!"
    except Exception as e:
        return False, f"Erro ao exportar: {str(e)}"
    finally:
        sessao.close()


def exportar_notas_para_csv(caminho_arquivo=None):
    # Garante que a pasta exista antes de escrever o CSV
    criar_pasta_se_necessario()
    if caminho_arquivo is None:
        caminho_arquivo = os.path.join(PASTA_EXPORT, "notas.csv")
    sessao = SessaoLocal() #criação de caminho 

    try:
        notas = sessao.query(Nota).all()
        with open(caminho_arquivo, 'w', encoding='utf-8', newline='') as arquivo: #lembrar evitar as linhas em branco
            escritor = csv.writer(arquivo, delimiter=';')
            escritor.writerow(['Aluno', 'Matrícula', 'Disciplina', 'Código', 'Bimestre', 'Nota'])
            for nota in notas:
                aluno = sessao.query(Aluno).filter(Aluno.id == nota.aluno_id).first()
                disciplina = sessao.query(Disciplina).filter(Disciplina.id == nota.disciplina_id).first()
                # Escreve cada registro como linha CSV com colunas de identificação
                escritor.writerow([
                    aluno.nome,
                    aluno.matricula,
                    disciplina.nome,
                    disciplina.codigo,
                    nota.bimestre,
                    nota.valor
                ])
        return True, f"Arquivo '{caminho_arquivo}' salvo com sucesso!"
    except Exception as e:
        return False, f"Erro ao exportar: {str(e)}"
    finally:
        sessao.close()


def exportar_notas_para_json(caminho_arquivo=None):
    criar_pasta_se_necessario()
    
    if caminho_arquivo is None:
        caminho_arquivo = os.path.join(PASTA_EXPORT, "notas.json")
    sessao = SessaoLocal()

    try:
        notas = sessao.query(Nota).all()
        dados = []
        for nota in notas:
            aluno = sessao.query(Aluno).filter(Aluno.id == nota.aluno_id).first()
            disciplina = sessao.query(Disciplina).filter(Disciplina.id == nota.disciplina_id).first()
            dados.append({
                'aluno': aluno.nome,
                'matricula': aluno.matricula,
                'disciplina': disciplina.nome,
                'codigo': disciplina.codigo,
                'bimestre': nota.bimestre,
                'valor': nota.valor
            })
        with open(caminho_arquivo, 'w', encoding='utf-8') as arquivo:
            json.dump(dados, arquivo, ensure_ascii=False, indent=4)
        return True, f"Arquivo '{caminho_arquivo}' salvo com sucesso!"
    except Exception as e:
        return False, f"Erro ao exportar: {str(e)}"
    finally:
        sessao.close()