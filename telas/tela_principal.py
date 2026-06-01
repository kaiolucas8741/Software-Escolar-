import tkinter as tk
from tkinter import ttk, messagebox
import os
import csv
import json
from banco.conexao import SessaoLocal

class TelaPrincipal:
    def __init__(self, root):
        self.root = root
        self.root.title('Sistema de Cadastro de Alunos - Notas')
        self.root.geometry('1400x800')
        self.root.resizable(True, True)
        self.centralizar_janela()

        self.frame_atual = None
        self.setup_estilos()
        self.criar_layout()

    def setup_estilos(self):
        estilo = ttk.Style()
        estilo.theme_use('clam')

        self.cor_sidebar = '#003366'
        self.cor_fundo = '#f0f8ff'
        self.cor_botao_ativo = '#27ae60'
        self.cor_botao_hover = '#229954'
        self.cor_texto_sidebar = '#ffffff'
        self.cor_destaque = '#ffdd00'

    def centralizar_janela(self):
        self.root.update_idletasks()
        largura = self.root.winfo_width()
        altura = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (largura // 2)
        y = (self.root.winfo_screenheight() // 2) - (altura // 2)
        self.root.geometry(f'{largura}x{altura}+{x}+{y}')

    def criar_layout(self):
        container = tk.Frame(self.root, bg=self.cor_fundo)
        container.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=0)
        container.grid_columnconfigure(1, weight=1)

        self.criar_sidebar(container)

        self.frame_conteudo = tk.Frame(container, bg=self.cor_fundo)
        self.frame_conteudo.grid(row=0, column=1, sticky='nsew', padx=0, pady=0)
        self.frame_conteudo.grid_rowconfigure(0, weight=1)
        self.frame_conteudo.grid_columnconfigure(0, weight=1)

        self.mostrar_home()

    def criar_sidebar(self, container):
        sidebar = tk.Frame(container, bg=self.cor_sidebar, width=250)
        sidebar.grid(row=0, column=0, sticky='nsew', padx=0, pady=0)
        sidebar.grid_rowconfigure(10, weight=1)

        header = tk.Frame(sidebar, bg=self.cor_sidebar)
        header.pack(fill=tk.X, padx=15, pady=20)

        titulo_sidebar = tk.Label(
            header,
            text='📋 MENU',
            font=('Arial', 14, 'bold'),
            bg=self.cor_sidebar,
            fg=self.cor_texto_sidebar
        )
        titulo_sidebar.pack(anchor='w')

        linha = tk.Frame(sidebar, bg='#34495e', height=2)
        linha.pack(fill=tk.X, padx=15, pady=10)

        botoes = [
            ('🏠 Home', self.mostrar_home),
            ('👨‍🎓 Alunos', self.mostrar_alunos),
            ('📚 Disciplinas', self.mostrar_disciplinas),
            ('👨‍🏫 Professores', self.mostrar_professores),
            ('✏️ Notas', self.mostrar_notas),
            ('📊 Boletim', self.mostrar_boletim),
        ]

        self.botoes_sidebar = {}
        for label, comando in botoes:
            btn = tk.Button(
                sidebar,
                text=label,
                command=comando,
                font=('Arial', 11),
                bg=self.cor_sidebar,
                fg=self.cor_texto_sidebar,
                border=0,
                padx=15,
                pady=15,
                anchor='w',
                activebackground=self.cor_botao_ativo,
                activeforeground='white',
                cursor='hand2'
            )
            btn.pack(fill=tk.X, padx=0, pady=5)
            self.botoes_sidebar[label] = btn

        spacer = tk.Frame(sidebar, bg=self.cor_sidebar)
        spacer.pack(fill=tk.BOTH, expand=True)

        linha_export = tk.Frame(sidebar, bg='#00264d', height=2)
        linha_export.pack(fill=tk.X, padx=15, pady=10)

        label_export = tk.Label(
            sidebar,
            text='⬇️ EXPORTAR',
            font=('Arial', 10, 'bold'),
            bg=self.cor_sidebar,
            fg=self.cor_destaque
        )
        label_export.pack(anchor='w', padx=15, pady=(10, 5))

        botoes_export = [
            ('Alunos (TXT)', self.exportar_alunos_txt),
            ('Alunos (CSV)', self.exportar_alunos_csv),
            ('Alunos (JSON)', self.exportar_alunos_json),
            ('Notas (TXT)', self.exportar_notas_txt),
        ]

        for label, comando in botoes_export:
            btn = tk.Button(
                sidebar,
                text=label,
                command=comando,
                font=('Arial', 9),
                bg='#00264d',
                fg=self.cor_texto_sidebar,
                border=0,
                padx=15,
                pady=8,
                anchor='w',
                activebackground=self.cor_botao_ativo,
                cursor='hand2'
            )
            btn.pack(fill=tk.X, padx=0, pady=2)

        footer = tk.Label(
            sidebar,
            text='v1.0',
            font=('Arial', 8),
            bg=self.cor_sidebar,
            fg=self.cor_destaque,
            pady=15
        )
        footer.pack(side=tk.BOTTOM, fill=tk.X)

    def limpar_conteudo(self):
        if self.frame_atual:
            self.frame_atual.destroy()
            self.frame_atual = None

    def mostrar_home(self):
        self.limpar_conteudo()
        self.frame_atual = tk.Frame(self.frame_conteudo, bg=self.cor_fundo)
        self.frame_atual.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        titulo = tk.Label(
            self.frame_atual,
            text='Dashboard',
            font=('Arial', 20, 'bold'),
            bg=self.cor_fundo,
            fg='#003366'
        )
        titulo.pack(pady=(0, 30))

        container = tk.Frame(self.frame_atual, bg=self.cor_fundo)
        container.pack(fill=tk.BOTH, expand=True)

        sessao = SessaoLocal()
        try:
            from banco.modelos import Aluno, Disciplina, Professor
            total_alunos = sessao.query(Aluno).count()
            turmas_unicas = len(set([a.turma for a in sessao.query(Aluno.turma).distinct() if a.turma]))
            professores_unicos = sessao.query(Professor).count()  # Contar professores únicos da tabela Professor

            card1 = tk.Frame(container, bg='#e8f4f8', relief=tk.FLAT, bd=2, highlightbackground='#27ae60', highlightthickness=1)
            card1.pack(pady=10, padx=10, fill=tk.X, expand=True)
            lbl_turmas_titulo = tk.Label(card1, text='📚 Turmas', font=('Arial', 12, 'bold'), bg='#e8f4f8', fg='#003366')
            lbl_turmas_titulo.pack(anchor='w', padx=15, pady=(10, 5))
            lbl_turmas_valor = tk.Label(card1, text=f'{turmas_unicas} turma(s)', font=('Arial', 14, 'bold'), bg='#e8f4f8', fg='#27ae60')
            lbl_turmas_valor.pack(anchor='w', padx=15, pady=(5, 10))

            card2 = tk.Frame(container, bg='#e8f4f8', relief=tk.FLAT, bd=2, highlightbackground='#27ae60', highlightthickness=1)
            card2.pack(pady=10, padx=10, fill=tk.X, expand=True)
            lbl_profs_titulo = tk.Label(card2, text='👨‍🏫 Professores', font=('Arial', 12, 'bold'), bg='#e8f4f8', fg='#003366')
            lbl_profs_titulo.pack(anchor='w', padx=15, pady=(10, 5))
            lbl_profs_valor = tk.Label(card2, text=f'{professores_unicos} professor(es)', font=('Arial', 14, 'bold'), bg='#e8f4f8', fg='#27ae60')
            lbl_profs_valor.pack(anchor='w', padx=15, pady=(5, 10))

            card3 = tk.Frame(container, bg='#e8f4f8', relief=tk.FLAT, bd=2, highlightbackground='#27ae60', highlightthickness=1)
            card3.pack(pady=10, padx=10, fill=tk.X, expand=True)
            lbl_alunos_titulo = tk.Label(card3, text='👨‍🎓 Alunos', font=('Arial', 12, 'bold'), bg='#e8f4f8', fg='#003366')
            lbl_alunos_titulo.pack(anchor='w', padx=15, pady=(10, 5))
            lbl_alunos_valor = tk.Label(card3, text=f'{total_alunos} aluno(s)', font=('Arial', 14, 'bold'), bg='#e8f4f8', fg='#27ae60')
            lbl_alunos_valor.pack(anchor='w', padx=15, pady=(5, 10))
        finally:
            sessao.close()

    def mostrar_alunos(self):
        self.limpar_conteudo()
        self.frame_atual = tk.Frame(self.frame_conteudo, bg=self.cor_fundo)
        self.frame_atual.pack(fill=tk.BOTH, expand=True)
        from telas.tela_aluno import TelaAluno
        TelaAluno(self.frame_atual)

    def mostrar_disciplinas(self):
        self.limpar_conteudo()
        self.frame_atual = tk.Frame(self.frame_conteudo, bg=self.cor_fundo)
        self.frame_atual.pack(fill=tk.BOTH, expand=True)
        from telas.tela_disciplina import TelaDisciplina
        TelaDisciplina(self.frame_atual)

    def mostrar_professores(self):
        self.limpar_conteudo()
        self.frame_atual = tk.Frame(self.frame_conteudo, bg=self.cor_fundo)
        self.frame_atual.pack(fill=tk.BOTH, expand=True)
        from telas.tela_professor import TelaProfessor
        TelaProfessor(self.frame_atual)

    def mostrar_notas(self):
        self.limpar_conteudo()
        self.frame_atual = tk.Frame(self.frame_conteudo, bg=self.cor_fundo)
        self.frame_atual.pack(fill=tk.BOTH, expand=True)
        from telas.tela_nota import TelaNota
        TelaNota(self.frame_atual)

    def mostrar_boletim(self):
        self.limpar_conteudo()
        self.frame_atual = tk.Frame(self.frame_conteudo, bg=self.cor_fundo)
        self.frame_atual.pack(fill=tk.BOTH, expand=True)
        from telas.tela_relatorio import TelaRelatorio
        TelaRelatorio(self.frame_atual)

    def exportar_alunos_txt(self):
        os.makedirs('TXT', exist_ok=True)
        sessao = SessaoLocal()
        try:
            from banco.modelos import Aluno
            alunos = sessao.query(Aluno).order_by(Aluno.nome).all()
            if not alunos:
                messagebox.showinfo('Exportar', 'Não há alunos para exportar.')
                return
            with open('TXT/alunos.txt', 'w', encoding='utf-8') as arquivo:
                arquivo.write('matricula\tnome\tturma\n')
                for aluno in alunos:
                    arquivo.write(f"{aluno.matricula}\t{aluno.nome}\t{aluno.turma or ''}\n")
            messagebox.showinfo('Exportar', f'✅ Arquivo TXT/alunos.txt salvo com {len(alunos)} alunos!')
        except Exception as e:
            messagebox.showerror('Erro', f'❌ Erro ao exportar: {str(e)}')
        finally:
            sessao.close()

    def exportar_alunos_csv(self):
        os.makedirs('TXT', exist_ok=True)
        sessao = SessaoLocal()
        try:
            from banco.modelos import Aluno
            alunos = sessao.query(Aluno).order_by(Aluno.nome).all()
            if not alunos:
                messagebox.showinfo('Exportar', 'Não há alunos para exportar.')
                return
            with open('TXT/alunos.csv', 'w', encoding='utf-8', newline='') as arquivo:
                writer = csv.writer(arquivo)
                writer.writerow(['matricula', 'nome', 'turma'])
                for aluno in alunos:
                    writer.writerow([aluno.matricula, aluno.nome, aluno.turma or ''])
            messagebox.showinfo('Exportar', f'✅ Arquivo TXT/alunos.csv salvo com {len(alunos)} alunos!')
        except Exception as e:
            messagebox.showerror('Erro', f'❌ Erro ao exportar: {str(e)}')
        finally:
            sessao.close()

    def exportar_alunos_json(self):
        os.makedirs('TXT', exist_ok=True)
        sessao = SessaoLocal()
        try:
            from banco.modelos import Aluno
            alunos = sessao.query(Aluno).order_by(Aluno.nome).all()
            if not alunos:
                messagebox.showinfo('Exportar', 'Não há alunos para exportar.')
                return
            dados = [
                {
                    'matricula': aluno.matricula,
                    'nome': aluno.nome,
                    'turma': aluno.turma or ''
                }
                for aluno in alunos
            ]
            with open('TXT/alunos.json', 'w', encoding='utf-8') as arquivo:
                json.dump(dados, arquivo, ensure_ascii=False, indent=4)
            messagebox.showinfo('Exportar', f'✅ Arquivo TXT/alunos.json salvo com {len(alunos)} alunos!')
        except Exception as e:
            messagebox.showerror('Erro', f'❌ Erro ao exportar: {str(e)}')
        finally:
            sessao.close()

    def exportar_notas_txt(self):
        os.makedirs('TXT', exist_ok=True)
        sessao = SessaoLocal()
        try:
            from banco.modelos import Nota, Aluno, Disciplina
            notas = sessao.query(Nota).all()
            if not notas:
                messagebox.showinfo('Exportar', 'Não há notas para exportar.')
                return
            with open('TXT/notas.txt', 'w', encoding='utf-8') as arquivo:
                arquivo.write('=' * 60 + '\n')
                arquivo.write('RELATÓRIO DE NOTAS\n')
                arquivo.write('=' * 60 + '\n\n')
                for nota in notas:
                    aluno = sessao.query(Aluno).filter(Aluno.id == nota.aluno_id).first()
                    disciplina = sessao.query(Disciplina).filter(Disciplina.id == nota.disciplina_id).first()
                    arquivo.write(f'Aluno: {aluno.nome} ({aluno.matricula})\n')
                    arquivo.write(f'Disciplina: {disciplina.nome}\n')
                    arquivo.write(f'{nota.bimestre}º Bimestre: {nota.valor}\n')
                    arquivo.write('-' * 40 + '\n')
                arquivo.write(f'\nTotal de notas lançadas: {len(notas)}\n')
            messagebox.showinfo('Exportar', f'✅ Arquivo TXT/notas.txt salvo com {len(notas)} notas!')
        except Exception as e:
            messagebox.showerror('Erro', f'❌ Erro ao exportar: {str(e)}')
        finally:
            sessao.close()

    def sobre(self):
        messagebox.showinfo(
            'Sobre',
            'Sistema de Cadastro de Alunos e Notas\n'
            'Desenvolvido para disciplina de\n'
            'Desenvolvimento Rápido de Aplicações em Python\n\n'
            'Prof. Yuri R. Fialho'
        )
