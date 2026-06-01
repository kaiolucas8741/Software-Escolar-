import tkinter as tk
from tkinter import ttk, messagebox
from banco.conexao import SessaoLocal
from banco.modelos import Aluno

class TelaAluno:
    def __init__(self, parent):
        # Detecta se parent é a janela root ou um frame
        if isinstance(parent, tk.Toplevel) or (isinstance(parent, tk.Tk)):
            # Modo janela separada
            self.janela = tk.Toplevel(parent)
            self.janela.title("Manter Alunos")
            self.janela.geometry("900x550")
            self.janela.resizable(True, True)
            self.janela.grab_set()
            self.container = self.janela
            self.é_janela = True
        else:
            # Modo frame integrado
            self.container = parent
            self.é_janela = False
        
        self.aluno_selecionado = None
        self.id_selecionado = None
        self.criar_widgets()
        self.listar_alunos()
        
        if self.é_janela:
            self.centralizar_janela()
    
    def centralizar_janela(self):
        if not self.é_janela:
            return
        self.janela.update_idletasks()
        largura = self.janela.winfo_width()
        altura = self.janela.winfo_height()
        x = (self.janela.winfo_screenwidth() // 2) - (largura // 2)
        y = (self.janela.winfo_screenheight() // 2) - (altura // 2)
        self.janela.geometry(f'{largura}x{altura}+{x}+{y}')
    
    def criar_widgets(self):
        main_frame = ttk.Frame(self.container, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        titulo = ttk.Label(
            main_frame, 
            text="📝 CADASTRO DE ALUNOS", 
            font=("Arial", 16, "bold")
        )
        titulo.pack(pady=10)
        frame_form = ttk.LabelFrame(main_frame, text="Dados do Aluno", padding="10")
        frame_form.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        ttk.Label(frame_form, text="Matrícula:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.entry_matricula = ttk.Entry(frame_form, width=25, font=("Arial", 10))
        self.entry_matricula.grid(row=0, column=1, pady=5, padx=(5, 0))
        ttk.Label(frame_form, text="Nome Completo:", font=("Arial", 10, "bold")).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.entry_nome = ttk.Entry(frame_form, width=40, font=("Arial", 10))
        self.entry_nome.grid(row=1, column=1, pady=5, padx=(5, 0))
        ttk.Label(frame_form, text="Turma:", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.entry_turma = ttk.Entry(frame_form, width=25, font=("Arial", 10))
        self.entry_turma.grid(row=2, column=1, pady=5, padx=(5, 0))
        frame_botoes_form = ttk.Frame(frame_form)
        frame_botoes_form.grid(row=3, column=0, columnspan=2, pady=15)
        self.btn_incluir = ttk.Button(
            frame_botoes_form, 
            text="➕ Incluir", 
            command=self.incluir_aluno,
            width=12
        )
        self.btn_incluir.pack(side=tk.LEFT, padx=5)
        self.btn_alterar = ttk.Button(
            frame_botoes_form, 
            text="✏️ Alterar", 
            command=self.alterar_aluno,
            width=12,
            state=tk.DISABLED
        )
        self.btn_alterar.pack(side=tk.LEFT, padx=5)
        self.btn_excluir = ttk.Button(
            frame_botoes_form, 
            text="🗑️ Excluir", 
            command=self.excluir_aluno,
            width=12,
            state=tk.DISABLED
        )
        self.btn_excluir.pack(side=tk.LEFT, padx=5)
        self.btn_limpar = ttk.Button(
            frame_botoes_form, 
            text="🧹 Limpar", 
            command=self.limpar_formulario,
            width=12
        )
        self.btn_limpar.pack(side=tk.LEFT, padx=5)
        frame_lista = ttk.LabelFrame(main_frame, text="Alunos Cadastrados", padding="10")
        frame_lista.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        colunas = ("id", "matricula", "nome", "turma")
        self.tree = ttk.Treeview(frame_lista, columns=colunas, show="headings", height=15)
        self.tree.heading("id", text="ID")
        self.tree.heading("matricula", text="Matrícula")
        self.tree.heading("nome", text="Nome")
        self.tree.heading("turma", text="Turma")
        self.tree.column("id", width=40, anchor=tk.CENTER)
        self.tree.column("matricula", width=100, anchor=tk.CENTER)
        self.tree.column("nome", width=250)
        self.tree.column("turma", width=100, anchor=tk.CENTER)
        scrollbar = ttk.Scrollbar(frame_lista, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        # Bind de seleção
        self.tree.bind("<<TreeviewSelect>>", self.on_selecionar_aluno)
    
    def limpar_formulario(self, preservar_id=False):
        """Limpa todos os campos do formulário"""
        self.entry_matricula.delete(0, tk.END)
        self.entry_nome.delete(0, tk.END)
        self.entry_turma.delete(0, tk.END)
        self.aluno_selecionado = None
        if not preservar_id:
            self.id_selecionado = None
        self.btn_incluir.config(state=tk.NORMAL)
        self.btn_alterar.config(state=tk.DISABLED)
        self.btn_excluir.config(state=tk.DISABLED)
    
    def on_selecionar_aluno(self, event):
        """Quando um aluno é selecionado na lista"""
        selecao = self.tree.selection()
        if not selecao:
            return
        item = self.tree.item(selecao[0])
        valores = item['values']
        if valores:
            self.id_selecionado = valores[0]
            self.aluno_selecionado = {
                'id': valores[0],
                'matricula': valores[1],
                'nome': valores[2],
                'turma': valores[3]
            }
            self.entry_matricula.delete(0, tk.END)
            self.entry_nome.delete(0, tk.END)
            self.entry_turma.delete(0, tk.END)
            self.entry_matricula.insert(0, valores[1])
            self.entry_nome.insert(0, valores[2])
            self.entry_turma.insert(0, valores[3] if valores[3] else "")
            self.btn_incluir.config(state=tk.DISABLED)
            self.btn_alterar.config(state=tk.NORMAL)
            self.btn_excluir.config(state=tk.NORMAL)
    
    def listar_alunos(self):
        # Limpar treeview
        for item in self.tree.get_children():
            self.tree.delete(item)
        sessao = SessaoLocal()
        try:
            alunos = sessao.query(Aluno).order_by(Aluno.nome).all()
            for aluno in alunos:
                self.tree.insert("", tk.END, values=(
                    aluno.id,
                    aluno.matricula,
                    aluno.nome,
                    aluno.turma or ""
                ))
        finally:
            sessao.close()
    
    def incluir_aluno(self):
        matricula = self.entry_matricula.get().strip()
        nome = self.entry_nome.get().strip()
        turma = self.entry_turma.get().strip()
        if not matricula:
            messagebox.showwarning("Aviso", "A matrícula é obrigatória!")
            return
        if not nome:
            messagebox.showwarning("Aviso", "O nome é obrigatório!")
            return
        sessao = SessaoLocal()
        try:
            existe = sessao.query(Aluno).filter(Aluno.matricula == matricula).first()
            if existe:
                messagebox.showerror("Erro", f"Matrícula {matricula} já cadastrada!")
                return
            novo = Aluno(matricula=matricula, nome=nome, turma=turma if turma else None)
            sessao.add(novo)
            sessao.commit()
            messagebox.showinfo("Sucesso", f"Aluno {nome} cadastrado com sucesso!")
            self.limpar_formulario()
            self.listar_alunos()
        except Exception as e:
            sessao.rollback()
            messagebox.showerror("Erro", f"Erro ao cadastrar: {str(e)}")
        finally:
            sessao.close()
    
    def alterar_aluno(self):
        if not self.id_selecionado:
            messagebox.showwarning("Aviso", "Selecione um aluno para alterar!")
            return
        nova_matricula = self.entry_matricula.get().strip()
        novo_nome = self.entry_nome.get().strip()
        nova_turma = self.entry_turma.get().strip()
        if not nova_matricula:
            messagebox.showwarning("Aviso", "A matrícula é obrigatória!")
            return
        if not novo_nome:
            messagebox.showwarning("Aviso", "O nome é obrigatório!")
            return
        if not messagebox.askyesno("Confirmar", "Deseja realmente alterar este aluno?"):
            return
        sessao = SessaoLocal()
        try:
            aluno = sessao.query(Aluno).filter(Aluno.id == self.id_selecionado).first()
            if not aluno:
                messagebox.showerror("Erro", "Aluno não encontrado!")
                return
            if nova_matricula != aluno.matricula:
                existe = sessao.query(Aluno).filter(
                    Aluno.matricula == nova_matricula, 
                    Aluno.id != self.id_selecionado
                ).first()
                if existe:
                    messagebox.showerror("Erro", f"Matrícula {nova_matricula} já existe!")
                    return
            aluno.matricula = nova_matricula
            aluno.nome = novo_nome
            aluno.turma = nova_turma if nova_turma else None
            sessao.commit()
            messagebox.showinfo("Sucesso", "Aluno alterado com sucesso!")
            self.limpar_formulario()
            self.listar_alunos()
        except Exception as e:
            sessao.rollback()
            messagebox.showerror("Erro", f"Erro ao alterar: {str(e)}")
        finally:
            sessao.close()
    
    def excluir_aluno(self):
        selecao = self.tree.selection()
        if not selecao:
            messagebox.showwarning("Aviso", "Selecione um aluno na lista para excluir!")
            return
        item = self.tree.item(selecao[0])
        valores = item['values']
        if not valores:
            messagebox.showwarning("Aviso", "Erro ao identificar o aluno selecionado!")
            return
        id_aluno = valores[0]
        nome_aluno = valores[2]
        if not messagebox.askyesno("Confirmar", f"Deseja realmente excluir o aluno {nome_aluno}?\nTodas as notas deste aluno também serão excluídas!"):
            return
        sessao = SessaoLocal()
        try:
            aluno = sessao.query(Aluno).filter(Aluno.id == id_aluno).first()
            if not aluno:
                messagebox.showerror("Erro", "Aluno não encontrado!")
                return
            sessao.delete(aluno)
            sessao.commit()
            messagebox.showinfo("Sucesso", f"Aluno {nome_aluno} excluído com sucesso!")
            self.limpar_formulario()
            self.listar_alunos()
        except Exception as e:
            sessao.rollback()
            messagebox.showerror("Erro", f"Erro ao excluir: {str(e)}")
        finally:
            sessao.close()