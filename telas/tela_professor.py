import tkinter as tk
from tkinter import ttk, messagebox
from banco.conexao import SessaoLocal
from banco.modelos import Professor

class TelaProfessor:
    def __init__(self, parent):
        # Detecta se parent é a janela root ou um frame
        if isinstance(parent, tk.Toplevel) or (isinstance(parent, tk.Tk)):
            # Modo janela separada
            self.janela = tk.Toplevel(parent)
            self.janela.title("Manter Professores")
            self.janela.geometry("950x550")
            self.janela.resizable(True, True)
            self.janela.grab_set()
            self.container = self.janela
            self.é_janela = True
        else:
            # Modo frame integrado
            self.container = parent
            self.é_janela = False
        
        self.professor_selecionado = None
        self.id_selecionado = None
        self.criar_widgets()
        self.listar_professores()
        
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
            text="👨‍🏫 CADASTRO DE PROFESSORES", 
            font=("Arial", 16, "bold")
        )
        titulo.pack(pady=10)
        frame_form = ttk.LabelFrame(main_frame, text="Dados do Professor", padding="10")
        frame_form.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        ttk.Label(frame_form, text="Nome Completo:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.entry_nome = ttk.Entry(frame_form, width=40, font=("Arial", 10))
        self.entry_nome.grid(row=0, column=1, pady=5, padx=(5, 0))
        ttk.Label(frame_form, text="Email:", font=("Arial", 10, "bold")).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.entry_email = ttk.Entry(frame_form, width=40, font=("Arial", 10))
        self.entry_email.grid(row=1, column=1, pady=5, padx=(5, 0))
        ttk.Label(frame_form, text="Telefone:", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.entry_telefone = ttk.Entry(frame_form, width=25, font=("Arial", 10))
        self.entry_telefone.grid(row=2, column=1, pady=5, padx=(5, 0), sticky=tk.W)
        frame_botoes_form = ttk.Frame(frame_form)
        frame_botoes_form.grid(row=3, column=0, columnspan=2, pady=15)
        self.btn_incluir = ttk.Button(
            frame_botoes_form, 
            text="➕ Incluir", 
            command=self.incluir_professor,
            width=12
        )
        self.btn_incluir.pack(side=tk.LEFT, padx=5)
        self.btn_alterar = ttk.Button(
            frame_botoes_form, 
            text="✏️ Alterar", 
            command=self.alterar_professor,
            width=12,
            state=tk.DISABLED
        )
        self.btn_alterar.pack(side=tk.LEFT, padx=5)
        self.btn_excluir = ttk.Button(
            frame_botoes_form, 
            text="🗑️ Excluir", 
            command=self.excluir_professor,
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
        frame_lista = ttk.LabelFrame(main_frame, text="Professores Cadastrados", padding="10")
        frame_lista.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        colunas = ("id", "nome", "email", "telefone")
        self.tree = ttk.Treeview(frame_lista, columns=colunas, show="headings", height=15)
        self.tree.heading("id", text="ID")
        self.tree.heading("nome", text="Nome")
        self.tree.heading("email", text="Email")
        self.tree.heading("telefone", text="Telefone")
        self.tree.column("id", width=40, anchor=tk.CENTER)
        self.tree.column("nome", width=250)
        self.tree.column("email", width=250)
        self.tree.column("telefone", width=150)
        scrollbar = ttk.Scrollbar(frame_lista, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        # Bind de seleção
        self.tree.bind("<<TreeviewSelect>>", self.on_selecionar_professor)
    
    def limpar_formulario(self, preservar_id=False):
        """Limpa todos os campos do formulário"""
        self.entry_nome.delete(0, tk.END)
        self.entry_email.delete(0, tk.END)
        self.entry_telefone.delete(0, tk.END)
        self.professor_selecionado = None
        if not preservar_id:
            self.id_selecionado = None
        self.btn_incluir.config(state=tk.NORMAL)
        self.btn_alterar.config(state=tk.DISABLED)
        self.btn_excluir.config(state=tk.DISABLED)
    
    def on_selecionar_professor(self, event):
        """Quando um professor é selecionado na lista"""
        selecao = self.tree.selection()
        if not selecao:
            return
        item = self.tree.item(selecao[0])
        valores = item['values']
        if valores:
            self.id_selecionado = valores[0]
            self.professor_selecionado = {
                'id': valores[0],
                'nome': valores[1],
                'email': valores[2],
                'telefone': valores[3]
            }
            self.entry_nome.delete(0, tk.END)
            self.entry_email.delete(0, tk.END)
            self.entry_telefone.delete(0, tk.END)
            self.entry_nome.insert(0, valores[1])
            self.entry_email.insert(0, valores[2] if valores[2] else "")
            self.entry_telefone.insert(0, valores[3] if valores[3] else "")
            self.btn_incluir.config(state=tk.DISABLED)
            self.btn_alterar.config(state=tk.NORMAL)
            self.btn_excluir.config(state=tk.NORMAL)
    
    def listar_professores(self):
        # Limpar treeview
        for item in self.tree.get_children():
            self.tree.delete(item)
        sessao = SessaoLocal()
        try:
            professores = sessao.query(Professor).order_by(Professor.nome).all()
            for professor in professores:
                self.tree.insert("", tk.END, values=(
                    professor.id,
                    professor.nome,
                    professor.email or "",
                    professor.telefone or ""
                ))
        finally:
            sessao.close()
    
    def incluir_professor(self):
        nome = self.entry_nome.get().strip()
        email = self.entry_email.get().strip()
        telefone = self.entry_telefone.get().strip()
        
        if not nome:
            messagebox.showwarning("Aviso", "O nome é obrigatório!")
            return
        
        sessao = SessaoLocal()
        try:
            existe = sessao.query(Professor).filter(Professor.nome == nome).first()
            if existe:
                messagebox.showerror("Erro", f"Professor {nome} já cadastrado!") #verificando duplicação
                return
            novo = Professor(nome=nome, email=email if email else None, telefone=telefone if telefone else None)
            sessao.add(novo)
            sessao.commit()
            messagebox.showinfo("Sucesso", f"Professor {nome} cadastrado com sucesso!")
            self.limpar_formulario()
            self.listar_professores()
        except Exception as e:
            sessao.rollback() #rollback = ctrl z
            messagebox.showerror("Erro", f"Erro ao cadastrar: {str(e)}")
        finally:
            sessao.close()
    
    def alterar_professor(self):
        if not self.id_selecionado:
            messagebox.showwarning("Aviso", "Selecione um professor para alterar!")
            return
        novo_nome = self.entry_nome.get().strip()
        novo_email = self.entry_email.get().strip()
        novo_telefone = self.entry_telefone.get().strip()
        
        if not novo_nome:
            messagebox.showwarning("Aviso", "O nome é obrigatório!")
            return
        
        if not messagebox.askyesno("Confirmar", "Deseja realmente alterar este professor?"):
            return
        
        sessao = SessaoLocal()
        try:
            professor = sessao.query(Professor).filter(Professor.id == self.id_selecionado).first()
            if not professor:
                messagebox.showerror("Erro", "Professor não encontrado!")
                return
            
            if novo_nome != professor.nome:
                existe = sessao.query(Professor).filter(
                    Professor.nome == novo_nome, 
                    Professor.id != self.id_selecionado
                ).first()
                if existe:
                    messagebox.showerror("Erro", f"Professor {novo_nome} já existe!")
                    return
            
            professor.nome = novo_nome
            professor.email = novo_email if novo_email else None
            professor.telefone = novo_telefone if novo_telefone else None
            sessao.commit() #salvando
            messagebox.showinfo("Sucesso", "Professor alterado com sucesso!")
            self.limpar_formulario()
            self.listar_professores()
        except Exception as e:
            sessao.rollback() #ctrl z em caso de exceção
            messagebox.showerror("Erro", f"Erro ao alterar: {str(e)}")
        finally:
            sessao.close()
    
    def excluir_professor(self):
        selecao = self.tree.selection()
        if not selecao:
            messagebox.showwarning("Aviso", "Selecione um professor na lista para excluir!")
            return
        item = self.tree.item(selecao[0])
        valores = item['values']
        if not valores:
            messagebox.showwarning("Aviso", "Erro ao identificar o professor selecionado!")
            return
        id_professor = valores[0]
        nome_professor = valores[1]
        if not messagebox.askyesno("Confirmar", f"Deseja realmente excluir {nome_professor}?\nAs disciplinas deste professor ficarão sem professor atribuído!"):
            return
        sessao = SessaoLocal()
        try:
            professor = sessao.query(Professor).filter(Professor.id == id_professor).first()
            if not professor:
                messagebox.showerror("Erro", "Professor não encontrado!")
                return
            sessao.delete(professor) #deletando a entidade professor
            sessao.commit()
            messagebox.showinfo("Sucesso", f"Professor {nome_professor} excluído com sucesso!")
            self.limpar_formulario()
            self.listar_professores()
        except Exception as e:
            sessao.rollback() #ctrl z em caso de exceção
            messagebox.showerror("Erro", f"Erro ao excluir: {str(e)}")
        finally:
            sessao.close()
