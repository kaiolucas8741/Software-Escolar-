from banco.conexao import SessaoLocal
from banco.modelos import Disciplina

def incluir_disciplina(codigo, nome, professor=None):
    sessao = SessaoLocal()
    try:
        existe = sessao.query(Disciplina).filter(Disciplina.codigo == codigo).first()
        if existe:
            return False, "Código já cadastrado!"
        
        nova = Disciplina(codigo=codigo, nome=nome, professor=professor)
        sessao.add(nova)
        sessao.commit()
        return True, "Disciplina cadastrada com sucesso!"
    except Exception as e:
        sessao.rollback()
        return False, f"Erro: {str(e)}"
    finally:
        sessao.close()

def listar_disciplinas():
    # Busca todas as disciplinas ordenadas pelo nome
    sessao = SessaoLocal()
    try:
        return sessao.query(Disciplina).order_by(Disciplina.nome).all()
    finally:
        sessao.close()

def buscar_disciplina_por_id(id_disciplina):
    """Busca disciplina pelo ID"""
    # Retorna uma disciplina específica usando seu ID
    sessao = SessaoLocal()
    try:
        return sessao.query(Disciplina).filter(Disciplina.id == id_disciplina).first()
    finally:
        sessao.close()

def buscar_disciplina_por_codigo(codigo):
    """Busca disciplina pelo código"""
    # Retorna a disciplina correspondente ao código único
    sessao = SessaoLocal()
    try:
        return sessao.query(Disciplina).filter(Disciplina.codigo == codigo).first()
    finally:
        sessao.close()

def alterar_disciplina(id_disciplina, novo_codigo=None, novo_nome=None, novo_professor=None):
    """Altera os dados de uma disciplina"""
    # Atualiza os valores da disciplina selecionada
    sessao = SessaoLocal()
    try:
        disciplina = sessao.query(Disciplina).filter(Disciplina.id == id_disciplina).first()
        if not disciplina:
            return False, "Disciplina não encontrada!"
        
        if novo_codigo:
            existe = sessao.query(Disciplina).filter(Disciplina.codigo == novo_codigo, Disciplina.id != id_disciplina).first()
            if existe:
                return False, "Novo código já existe!"
            disciplina.codigo = novo_codigo
        
        if novo_nome:
            disciplina.nome = novo_nome
        if novo_professor is not None: #lembrar de testar se o professor se mantem sem uma disciplina ou se e excluido 
            disciplina.professor = novo_professor
        
        sessao.commit()
        return True, "Disciplina alterada com sucesso!"
    except Exception as e:
        sessao.rollback()
        return False, f"Erro: {str(e)}"
    finally:
        sessao.close()

def excluir_disciplina(id_disciplina):
    sessao = SessaoLocal()
    try:
        disciplina = sessao.query(Disciplina).filter(Disciplina.id == id_disciplina).first()
        if not disciplina:
            return False, "Disciplina não encontrada!"
        
        sessao.delete(disciplina)
        sessao.commit()
        return True, "Disciplina excluída com sucesso!"
    except Exception as e:
        sessao.rollback()
        return False, f"Erro: {str(e)}"
    finally:
        sessao.close()