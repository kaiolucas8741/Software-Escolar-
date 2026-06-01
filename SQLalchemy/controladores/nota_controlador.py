from banco.conexao import SessaoLocal
from banco.modelos import Nota, Aluno, Disciplina

def incluir_nota(aluno_id, disciplina_id, bimestre, valor):
    sessao = SessaoLocal()
    try:
        existe = sessao.query(Nota).filter( #previnindo erros de nota duplicada
            Nota.aluno_id == aluno_id,
            Nota.disciplina_id == disciplina_id,
            Nota.bimestre == bimestre
        ).first()
        
        if existe:
            return False, "Já existe nota para este aluno/disciplina/bimestre! Use Alterar."
        
        nova = Nota(aluno_id=aluno_id, disciplina_id=disciplina_id, bimestre=bimestre, valor=valor)
        sessao.add(nova)
        sessao.commit()
        return True, "Nota lançada com sucesso!"
    except Exception as e:
        sessao.rollback()
        return False, f"Erro: {str(e)}" #se der algum erro o rollback volta e da false
    finally:
        sessao.close()

def listar_notas():
    sessao = SessaoLocal()
    try:
        return sessao.query(Nota).all()#puxando todos os itens da classe nota
    finally:
        sessao.close()

def listar_notas_por_aluno(aluno_id):
    sessao = SessaoLocal()
    try:  #puxando as notas pelo id do aluno, assim vira tudo de uma vez
        return sessao.query(Nota).filter(Nota.aluno_id == aluno_id).all()
    finally:
        sessao.close()

def listar_notas_por_disciplina(disciplina_id):
    sessao = SessaoLocal()
    try: #msm coisa com disciplina, puxando tudo de uma vez
        return sessao.query(Nota).filter(Nota.disciplina_id == disciplina_id).all()
    finally:
        sessao.close()

def buscar_nota_por_id(id_nota):

    sessao = SessaoLocal()
    try:        
        return sessao.query(Nota).filter(Nota.id == id_nota).first()
    finally:
        sessao.close()

def buscar_nota_por_aluno_disciplina_bimestre(aluno_id, disciplina_id, bimestre):

    sessao = SessaoLocal()
    try:
        return sessao.query(Nota).filter(
            Nota.aluno_id == aluno_id,
            Nota.disciplina_id == disciplina_id,
            Nota.bimestre == bimestre
        ).first()
    finally:
        sessao.close()

def buscar_nota_por_matricula_codigo_bimestre(matricula, codigo, bimestre):

    # mostra a nota do aluno, de um semestre e materia especifica, usando a matricula dele               
    sessao = SessaoLocal()
    try:
        aluno = sessao.query(Aluno).filter(Aluno.matricula == matricula).first()
        if not aluno:#puxando aluno
            return None
        disciplina = sessao.query(Disciplina).filter(Disciplina.codigo == codigo).first()
        if not disciplina: #puxando disciplina
            return None
        return sessao.query(Nota).filter(
            Nota.aluno_id == aluno.id,
            Nota.disciplina_id == disciplina.id,
            Nota.bimestre == bimestre
        ).first() #aqui usa o resultado dos dois para puxar a nota
    finally:
        sessao.close()

def incluir_nota_por_matricula_codigo(matricula, codigo, bimestre, valor):
    # Verifica existência de aluno e disciplina antes de criar a nota
    sessao = SessaoLocal()
    try:
        aluno = sessao.query(Aluno).filter(Aluno.matricula == matricula).first()
        if not aluno:
            return False, "Aluno não encontrado!"
        disciplina = sessao.query(Disciplina).filter(Disciplina.codigo == codigo).first()
        if not disciplina:
            return False, "Disciplina não encontrada!"

        existe = sessao.query(Nota).filter(
            Nota.aluno_id == aluno.id,
            Nota.disciplina_id == disciplina.id,
            Nota.bimestre == bimestre
        ).first()
        if existe:
            return False, "Já existe nota para este aluno/disciplina/bimestre! Use Alterar."

        nova = Nota(aluno_id=aluno.id, disciplina_id=disciplina.id, bimestre=bimestre, valor=valor)
        sessao.add(nova)
        sessao.commit()
        return True, "Nota lançada com sucesso!"
    except Exception as e:
        sessao.rollback()
        return False, f"Erro: {str(e)}"
    finally:
        sessao.close()

def listar_notas_com_detalhes():
    """Retorna notas com detalhes de aluno e disciplina"""
    # Retorna todas as notas já convertidas para dicionário legível
    sessao = SessaoLocal()
    try:
        notas = sessao.query(Nota).all()
        return [nota.to_dict() for nota in notas]
    finally:
        sessao.close()

def alterar_nota(id_nota, novo_valor):
    """Altera o valor de uma nota"""
    sessao = SessaoLocal()
    try:
        nota = sessao.query(Nota).filter(Nota.id == id_nota).first()
        if not nota:
            return False, "Nota não encontrada!"
        
        nota.valor = novo_valor
        sessao.commit()
        return True, "Nota alterada com sucesso!"
    except Exception as e:
        sessao.rollback()
        return False, f"Erro: {str(e)}"
    finally:
        sessao.close()

def excluir_nota(id_nota):
    """Exclui uma nota"""
    sessao = SessaoLocal()
    try:
        nota = sessao.query(Nota).filter(Nota.id == id_nota).first()
        if not nota:
            return False, "Nota não encontrada!"
        
        sessao.delete(nota)
        sessao.commit()
        return True, "Nota excluída com sucesso!"
    except Exception as e:
        sessao.rollback()
        return False, f"Erro: {str(e)}"
    finally:
        sessao.close()

def calcular_media_aluno(aluno_id):
    """Calcula a média de todas as notas de um aluno"""
    notas = listar_notas_por_aluno(aluno_id)
    if not notas:
        return 0
    soma = sum(n.valor for n in notas)
    return soma / len(notas)