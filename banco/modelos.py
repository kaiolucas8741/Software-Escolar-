from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.ext.declarative import declarative_base #bom pra criar classes absolutas 
from sqlalchemy.orm import relationship

Base = declarative_base()  
#transformando em variavel pras classe poder erdar os poderes da declarative_base
class Aluno(Base):
    __tablename__ = 'alunos'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    matricula = Column(String(20), unique=True, nullable=False)
    nome = Column(String(100), nullable=False)
    turma = Column(String(20))
    
    notas = relationship("Nota", back_populates="aluno", cascade="all, delete-orphan")
       
    def __repr__(self):
        return f"<Aluno(matricula='{self.matricula}', nome='{self.nome}')>"
        #retornando aluno com matricula e nome 
    def to_dict(self):
        # Converte o aluno em string
        return {
            'id': self.id,
            'matricula': self.matricula,
            'nome': self.nome,
            'turma': self.turma
        }

class Professor(Base):
    __tablename__ = 'professores'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    nome = Column(String(100), nullable=False)
    email = Column(String(100), unique=True)
    telefone = Column(String(20))
    
    disciplinas = relationship("Disciplina", back_populates="professor", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Professor(nome='{self.nome}')>"
    
    def to_dict(self):
        return {
            'id': self.id,
            'nome': self.nome,
            'email': self.email,
            'telefone': self.telefone
        }

class Disciplina(Base):
    __tablename__ = 'disciplinas'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    codigo = Column(String(10), unique=True, nullable=False) #obrigatorio ter codigo na disciplina
    nome = Column(String(50), nullable=False)
    professor_id = Column(Integer, ForeignKey('professores.id', ondelete='SET NULL'), nullable=True)
    
    # Relacionamentos
    professor = relationship("Professor", back_populates="disciplinas")
    notas = relationship("Nota", back_populates="disciplina", cascade="all, delete-orphan")
                                #back_populates = sincronizando Aluno ou Disciplina com nota 
    def __repr__(self):
        # Representação simples para depuração
        return f"<Disciplina(codigo='{self.codigo}', nome='{self.nome}')>"
                #retornando a disciplina com o codigo e nome para facilitar a procura
    def to_dict(self):
        
        return {
            'id': self.id,
            'codigo': self.codigo,
            'nome': self.nome,
            'professor_id': self.professor_id,
            'professor_nome': self.professor.nome if self.professor else None
        }

class Nota(Base):
    __tablename__ = 'notas'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    aluno_id = Column(Integer, ForeignKey('alunos.id', ondelete='CASCADE')) # unica parte q eu gostei foi de fazer classes
    disciplina_id = Column(Integer, ForeignKey('disciplinas.id', ondelete='CASCADE'))
    bimestre = Column(Integer)  
    valor = Column(Float)     
    
    aluno = relationship("Aluno", back_populates="notas")
    disciplina = relationship("Disciplina", back_populates="notas")

    def __repr__(self):
        return f"<Nota(aluno_id={self.aluno_id}, disciplina_id={self.disciplina_id}, bimestre={self.bimestre}, valor={self.valor})>"
                #retornando direto as notas por id
    def to_dict(self):
        return {
            'id': self.id,
            'aluno_id': self.aluno_id,
            'aluno_matricula': self.aluno.matricula if self.aluno else None, 
            'disciplina_id': self.disciplina_id,
            'disciplina_codigo': self.disciplina.codigo if self.disciplina else None, # lembra de codificar sempre, ajuda na procura
            'bimestre': self.bimestre,
            'valor': self.valor
        }