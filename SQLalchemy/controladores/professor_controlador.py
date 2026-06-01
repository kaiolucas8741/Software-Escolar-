from banco.conexao import SessaoLocal
from banco.modelos import Professor

def incluir_professor(nome, email=None, telefone=None):
    # Verifica e adiciona o professor ao banco de dados
    sessao = SessaoLocal()
    try:
        # Verificar se professor já existe
        existe = sessao.query(Professor).filter(Professor.nome == nome).first()
        if existe:
            return False, "Professor já cadastrado!" #verificando duplicação
        
        novo = Professor(nome=nome, email=email, telefone=telefone)
        sessao.add(novo)
        sessao.commit()
        return True, "Professor cadastrado com sucesso!"
    except Exception as e:
        sessao.rollback() #rollback = ctrl z
        return False, f"Erro: {str(e)}"
    finally:
        sessao.close()

def listar_professores():
    """Retorna lista de todos os professores"""
    # Busca todos os professores ordenados pelo nome
    sessao = SessaoLocal()
    try:
        return sessao.query(Professor).order_by(Professor.nome).all()
    #retorna professores ordenados por nome
    finally:
        sessao.close()

def buscar_professor_por_id(id_professor):
    # Retorna um professor específico usando seu ID
    sessao = SessaoLocal()
    try:
        return sessao.query(Professor).filter(Professor.id == id_professor).first()
        #sem chance de falhas pois filtra o id, se n der, da erro
    finally:
        sessao.close()

def buscar_professor_por_nome(nome):
    # Localiza o professor pelo identificador humano nome
    sessao = SessaoLocal()
    try:
        return sessao.query(Professor).filter(Professor.nome == nome).first()
    finally:
        sessao.close()

def alterar_professor(id_professor, novo_nome=None, novo_email=None, novo_telefone=None):
    #as variaveis iniciam nulas para substituição 
    sessao = SessaoLocal()
    try:
        professor = sessao.query(Professor).filter(Professor.id == id_professor).first() 
        if not professor: #se o id n for encontrado, da erro
            return False, "Professor não encontrado!"
        
        if novo_nome:
            # Verificar se novo nome não existe em outro professor
            existe = sessao.query(Professor).filter(Professor.nome == novo_nome, Professor.id != id_professor).first()
            if existe: # essa brincadeira foi engraçada quando me toquei, o novo nome n pode condizer com outro professor
                return False, "Nome de professor já existe!" # ai precisei de uma forma de puxar o nome mas com id diferente
            professor.nome = novo_nome                                          
                    #atualizando o nome
        if novo_email is not None:
            professor.email = novo_email
        
        if novo_telefone is not None:
            professor.telefone = novo_telefone
        
        sessao.commit() #salvando
        return True, "Professor alterado com sucesso!"
    except Exception as e:
        sessao.rollback() #ctrl z em caso de erro
        return False, f"Erro: {str(e)}"
    finally:
        sessao.close()

def excluir_professor(id_professor):
    # Remove o professor - suas disciplinas ficarão sem professor
    sessao = SessaoLocal()
    try:
        professor = sessao.query(Professor).filter(Professor.id == id_professor).first()
        if not professor:
            return False, "Professor não encontrado!"
        
        sessao.delete(professor) #deletando a entidade professor
        sessao.commit()
        return True, "Professor excluído com sucesso!"
    except Exception as e:
        sessao.rollback() #ctrl z
        return False, f"Erro: {str(e)}"
    finally:
        sessao.close()
