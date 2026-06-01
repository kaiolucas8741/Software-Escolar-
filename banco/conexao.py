from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from .modelos import Base, Aluno, Disciplina, Nota, Professor

CAMINHO_BANCO = 'sqlite:///escola.db'

motor = create_engine(CAMINHO_BANCO, echo=False) #motor = caminho de conexão
SessaoLocal = scoped_session(sessionmaker(bind=motor)) 
#ta garantindo que crie varias sessões, mas cada um com um diret[orio "tread" diferente

def inicializar_banco(): #inicialização com prevenção de erros
    Base.metadata.create_all(bind=motor)
    print("✅ Banco de dados 'escola.db' criado!")
    
    sessao = SessaoLocal()
    
    # Criar professores se não existirem
    if sessao.query(Professor).count() == 0:
        professores_exemplo = [
            Professor(nome="Prof. Carlos", email="carlos@escola.com", telefone="11999999901"),
            Professor(nome="Profa. Ana", email="ana@escola.com", telefone="11999999902"),
            Professor(nome="Prof. Roberto", email="roberto@escola.com", telefone="11999999903"),
        ]
        sessao.add_all(professores_exemplo)
        sessao.commit()
        print("👨‍🏫 Professores adicionados!")
    
    # Criar disciplinas se não existirem
    if sessao.query(Disciplina).count() == 0:
        prof_carlos = sessao.query(Professor).filter(Professor.nome == "Prof. Carlos").first()
        prof_ana = sessao.query(Professor).filter(Professor.nome == "Profa. Ana").first()
        prof_roberto = sessao.query(Professor).filter(Professor.nome == "Prof. Roberto").first()
        
        exemplos = [
            Disciplina(codigo="MAT101", nome="Matemática", professor_id=prof_carlos.id if prof_carlos else None),
            Disciplina(codigo="POR101", nome="Português", professor_id=prof_ana.id if prof_ana else None),
            Disciplina(codigo="CIE101", nome="Ciências", professor_id=prof_roberto.id if prof_roberto else None),
        ]
        sessao.add_all(exemplos)
        sessao.commit()
        print("📚 Disciplinas adicionadas!")
    
    sessao.close()

def obter_sessao():
    sessao = SessaoLocal()
    try:
        yield sessao #wield é um return q aciona o codigo em questão, e depois para
    finally:
        sessao.close()