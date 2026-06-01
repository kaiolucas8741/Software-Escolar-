# 📚 Sistema de Cadastro de Alunos e Notas

Um sistema completo de gerenciamento escolar desenvolvido em Python com interface gráfica, permitindo cadastro, edição e exclusão de alunos, disciplinas, professores e notas.

---

## 🎯 Funcionalidades Principais

- **👨‍🎓 Gerenciamento de Alunos**
  - Cadastrar alunos com matrícula, nome e turma
  - Alterar dados do aluno
  - Excluir alunos (e suas notas automaticamente)
  - Listar alunos cadastrados

- **📚 Gerenciamento de Disciplinas**
  - Cadastrar disciplinas com código, nome e professor responsável
  - Alterar disciplinas existentes
  - Excluir disciplinas
  - Vincular disciplinas a professores

- **👨‍🏫 Gerenciamento de Professores**
  - Cadastrar professores com nome, email e telefone
  - Alterar dados de professores
  - Excluir professores
  - Visualizar professor responsável por cada disciplina

- **✏️ Lançamento de Notas**
  - Adicionar notas por aluno, disciplina e bimestre
  - Alterar notas lançadas
  - Excluir notas
  - Organizar notas por aluno e disciplina
  - Validação de duplicidade (não permite 2 notas para mesmo aluno/disciplina/bimestre)

- **📊 Exportação de Dados**
  - Exportar alunos em TXT, CSV e JSON
  - Exportar notas em TXT, CSV e JSON
  - Arquivos salvos na pasta `TXT/`

- **📈 Dashboard**
  - Visualizar estatísticas: quantidade de alunos, professores e turmas
  - Interface intuitiva e organizada

---

## 🛠️ Tecnologias Utilizadas

- **Python 3.x**
- **Tkinter** - Interface gráfica (GUI)
- **SQLAlchemy** - ORM para banco de dados
- **SQLite** - Banco de dados local (`escola.db`)
- **CSV** - Exportação de dados
- **JSON** - Exportação de dados

---

## 📂 Estrutura do Projeto

```
trabPython/
├── main.py                          # Arquivo principal
├── banco/                           # Módulo de banco de dados
│   ├── conexao.py                   # Configuração SQLite e sessão
│   ├── modelos.py                   # Modelos SQLAlchemy (Aluno, Disciplina, Nota, Professor)
│   └── __init__.py
├── SQLalchemy/                      # Controladores de negócio
│   └── controladores/
│       ├── aluno_controlador.py     # CRUD de alunos
│       ├── disciplina_controlador.py# CRUD de disciplinas
│       ├── nota_controlador.py      # CRUD de notas
│       ├── professor_controlador.py # CRUD de professores
│       └── __init__.py
├── telas/                           # Interface gráfica
│   ├── tela_principal.py            # Menu principal e dashboard
│   ├── tela_aluno.py                # Tela de gerenciamento de alunos
│   ├── tela_disciplina.py           # Tela de gerenciamento de disciplinas
│   ├── tela_professor.py            # Tela de gerenciamento de professores
│   ├── tela_nota.py                 # Tela de lançamento de notas
│   ├── tela_relatorio.py            # Tela de boletim (relatório)
│   └── __init__.py
├── utils/                           # Utilitários
│   ├── exporta_arquivo.py           # Funções de exportação
│   └── __init__.py
├── TXT/                             # Arquivos exportados
│   ├── alunos.txt
│   ├── alunos.csv
│   ├── alunos.json
│   ├── notas.txt
│   ├── notas.csv
│   └── notas.json
├── .gitignore                       # Arquivo de ignoro Git
└── README.md                        # Este arquivo
```

---

## 🚀 Como Usar

### 1. Requisitos
- Python 3.7 ou superior
- pip (gerenciador de pacotes Python)

### 2. Instalação

Clone o repositório:
```bash
git clone https://github.com/kaiolucas8741/Software-Escolar-.git
cd Software-Escolar-
```

Instale dependências (se houver arquivo `requirements.txt`):
```bash
pip install -r requirements.txt
```

### 3. Executar o Sistema

```bash
python main.py
```

A interface gráfica abrirá automaticamente.

---

## 📖 Como Usar o Sistema

### Menu Principal
Ao abrir o sistema, você verá um menu lateral com as seguintes opções:

1. **🏠 Home** - Dashboard com estatísticas
2. **👨‍🎓 Alunos** - Gerenciar alunos
3. **📚 Disciplinas** - Gerenciar disciplinas
4. **👨‍🏫 Professores** - Gerenciar professores
5. **✏️ Notas** - Lançar notas
6. **📊 Boletim** - Visualizar boletim

### Exemplo de Fluxo

1. Cadastre **Professores** primeiro
2. Cadastre **Disciplinas** e vincule aos professores
3. Cadastre **Alunos**
4. Acesse **Notas** e lance notas para alunos
5. Exporte dados em **Exportar** (no menu lateral)

---

## 🔒 Validações de Integridade

O sistema realiza validações antes de salvar dados:

- ✓ Matrícula única por aluno
- ✓ Código único por disciplina
- ✓ Nome único por professor
- ✓ Notas entre 0 e 10
- ✓ Nota única por aluno/disciplina/bimestre
- ✓ Exclusão em cascata (aluno deletado → notas também deletadas)

---

## 📊 Banco de Dados

O sistema usa SQLite com as seguintes tabelas:

### Tabela `alunos`
- `id` (INT, PRIMARY KEY)
- `matricula` (STRING, UNIQUE)
- `nome` (STRING)
- `turma` (STRING, nullable)

### Tabela `professores`
- `id` (INT, PRIMARY KEY)
- `nome` (STRING, UNIQUE)
- `email` (STRING, nullable)
- `telefone` (STRING, nullable)

### Tabela `disciplinas`
- `id` (INT, PRIMARY KEY)
- `codigo` (STRING, UNIQUE)
- `nome` (STRING)
- `professor_id` (INT, FOREIGN KEY)

### Tabela `notas`
- `id` (INT, PRIMARY KEY)
- `aluno_id` (INT, FOREIGN KEY)
- `disciplina_id` (INT, FOREIGN KEY)
- `bimestre` (INT)
- `valor` (FLOAT)

---

## 🔧 Desenvolvedores

- **Autor**: Kaio Lucas Ferreira Barbosa
- **Disciplina**: Desenvolvimento Rápido de Aplicações em Python
- **Professor**: Yuri R. Fialho
- **Data**: 14/05/2026

---

## 📝 Licença

Este projeto é educacional e está disponível para uso livre.

---

## 🐛 Bugs e Sugestões

Encontrou um bug? Tem uma sugestão? Abra uma **issue** no GitHub:
- GitHub: https://github.com/kaiolucas8741/Software-Escolar-

---

## 📚 Referências

- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Tkinter Documentation](https://docs.python.org/3/library/tkinter.html)
- [SQLite Documentation](https://www.sqlite.org/docs.html)

---

**Última atualização**: 1 de junho de 2026
