from banco.conexao import SessaoLocal
from banco.modelos import Aluno

def incluir_aluno(matricula, nome, turma=None):
    # Verifica e adiciona o aluno ao banco de dados
    sessao = SessaoLocal()
    try:
        # Verificar se matrícula já existe
        existe = sessao.query(Aluno).filter(Aluno.matricula == matricula).first()
        if existe:
            return False, "Matrícula já cadastrada!"
        
        novo = Aluno(matricula=matricula, nome=nome, turma=turma)
        sessao.add(novo)
        sessao.commit()
        return True, "Aluno cadastrado com sucesso!"
    except Exception as e:
        sessao.rollback() #rollback = ctrl z
        return False, f"Erro: {str(e)}"
    finally:
        sessao.close()

def listar_alunos():
    sessao = SessaoLocal()
    try:
        return sessao.query(Aluno).order_by(Aluno.nome).all()
    #retorna alunos ordenados por nome
    finally:
        sessao.close()

def buscar_aluno_por_id(id_aluno):
    # Retorna um aluno específico usando seu ID
    sessao = SessaoLocal()
    try:
        return sessao.query(Aluno).filter(Aluno.id == id_aluno).first()
        #sem chance de falhas pois filtra o id, se n der, da erro
    finally:
        sessao.close()

def buscar_aluno_por_matricula(matricula):
    # Localiza o aluno pelo identificador humano matrícula
    sessao = SessaoLocal()
    try:
        return sessao.query(Aluno).filter(Aluno.matricula == matricula).first()
    finally:
        sessao.close()

def alterar_aluno(id_aluno, nova_matricula=None, novo_nome=None, nova_turma=None):
    # Atualiza os campos do aluno selecionado
    sessao = SessaoLocal()
    try:
        aluno = sessao.query(Aluno).filter(Aluno.id == id_aluno).first() #busca pelo id
        if not aluno:
            return False, "Aluno não encontrado!"
        
        if nova_matricula:
            # Verificar se nova matrícula não existe em outro aluno
            existe = sessao.query(Aluno).filter(Aluno.matricula == nova_matricula, Aluno.id != id_aluno).first()
            if existe:
                return False, "Nova matrícula já existe!"
            aluno.matricula = nova_matricula #atulizando a matricula
        
        if novo_nome:
            aluno.nome = novo_nome
        if nova_turma is not None:  #se colocar none, ira retirar o aluho do sistemas de turmas
            aluno.turma = nova_turma
        
        sessao.commit() #salvando
        return True, "Aluno alterado com sucesso!"
    except Exception as e:
        sessao.rollback() #ctrl z em caso de excessão
        return False, f"Erro: {str(e)}"
    finally:
        sessao.close()

def excluir_aluno(id_aluno):
    # Remove o aluno e todas as notas relacionadas
    sessao = SessaoLocal()
    try:
        aluno = sessao.query(Aluno).filter(Aluno.id == id_aluno).first()
        if not aluno:
            return False, "Aluno não encontrado!"
        
        sessao.delete(aluno) #deletando a entidade aluno, seus dados irão juntos
        sessao.commit()
        return True, "Aluno excluído com sucesso!"
    except Exception as e:
        sessao.rollback()
        return False, f"Erro: {str(e)}"
    finally:
        sessao.close()