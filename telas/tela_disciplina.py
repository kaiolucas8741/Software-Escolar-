import tkinter as tk
from tkinter import ttk, messagebox
from banco.conexao import SessaoLocal
from banco.modelos import Disciplina, Professor

class TelaDisciplina:
    def __init__(self, parent):
        # Detecta se parent é a janela root ou um frame
        if isinstance(parent, tk.Toplevel) or isinstance(parent, tk.Tk):
            # Modo janela separada
            self.janela = tk.Toplevel(parent)
            self.janela.title("Manter Disciplinas")
            self.janela.geometry("850x500")
            self.janela.resizable(True, True)
            self.janela.grab_set()
            self.container = self.janela
            self.é_janela = True
        else:
            # Modo frame integrado
            self.container = parent
            self.é_janela = False
        
        self.professores_dict = {}  # {nome: id}
        self.id_selecionado = None
        self.criar_widgets()
        self.carregar_professores()
        self.listar_disciplinas()
        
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
    
    def carregar_professores(self):
        """Carrega lista de professores do banco"""
        sessao = SessaoLocal()
        try:
            professores = sessao.query(Professor).order_by(Professor.nome).all()
            self.professores_dict = {prof.nome: prof.id for prof in professores}
            nomes_professores = [prof.nome for prof in professores]
            self.combo_professor['values'] = nomes_professores
        finally:
            sessao.close()
    
    def criar_widgets(self):
        main_frame = ttk.Frame(self.container, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        titulo = ttk.Label(main_frame, text="📚 CADASTRO DE DISCIPLINAS", font=("Arial", 16, "bold"))
        titulo.pack(pady=10)
        frame_form = ttk.LabelFrame(main_frame, text="Dados da Disciplina", padding="10")
        frame_form.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        ttk.Label(frame_form, text="Código:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.entry_codigo = ttk.Entry(frame_form, width=20, font=("Arial", 10))
        self.entry_codigo.grid(row=0, column=1, pady=5, padx=(5, 0))
        ttk.Label(frame_form, text="Nome:", font=("Arial", 10, "bold")).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.entry_nome = ttk.Entry(frame_form, width=35, font=("Arial", 10))
        self.entry_nome.grid(row=1, column=1, pady=5, padx=(5, 0))
        ttk.Label(frame_form, text="Professor(a):", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.combo_professor = ttk.Combobox(frame_form, width=33, font=("Arial", 10), state="readonly")
        self.combo_professor.grid(row=2, column=1, pady=5, padx=(5, 0))
        frame_botoes_form = ttk.Frame(frame_form)
        frame_botoes_form.grid(row=3, column=0, columnspan=2, pady=15)
        self.btn_incluir = ttk.Button(frame_botoes_form, text="➕ Incluir", command=self.incluir_disciplina, width=12)
        self.btn_incluir.pack(side=tk.LEFT, padx=5)
        self.btn_alterar = ttk.Button(frame_botoes_form, text="✏️ Alterar", command=self.alterar_disciplina, width=12)
        self.btn_alterar.pack(side=tk.LEFT, padx=5)
        self.btn_excluir = ttk.Button(frame_botoes_form, text="🗑️ Excluir", command=self.excluir_disciplina, width=12)
        self.btn_excluir.pack(side=tk.LEFT, padx=5)
        self.btn_limpar = ttk.Button(frame_botoes_form, text="🧹 Limpar", command=self.limpar_formulario, width=12)
        self.btn_limpar.pack(side=tk.LEFT, padx=5)
        frame_lista = ttk.LabelFrame(main_frame, text="Disciplinas Cadastradas", padding="10")
        frame_lista.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        colunas = ("id", "codigo", "nome", "professor")
        self.tree = ttk.Treeview(frame_lista, columns=colunas, show="headings", height=15)
        self.tree.heading("id", text="ID")
        self.tree.heading("codigo", text="Código")
        self.tree.heading("nome", text="Disciplina")
        self.tree.heading("professor", text="Professor(a)")
        self.tree.column("id", width=40, anchor=tk.CENTER)
        self.tree.column("codigo", width=80, anchor=tk.CENTER)
        self.tree.column("nome", width=200)
        self.tree.column("professor", width=180)
        scrollbar = ttk.Scrollbar(frame_lista, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.bind("<<TreeviewSelect>>", self.preencher_formulario)
    
    def limpar_formulario(self, preservar_id=False):
        self.entry_codigo.delete(0, tk.END)
        self.entry_nome.delete(0, tk.END)
        self.combo_professor.set("")
        if not preservar_id:
            self.id_selecionado = None
    
    def preencher_formulario(self, event=None):
        selecao = self.tree.selection()
        if not selecao:
            return
        item = self.tree.item(selecao[0])
        valores = item['values']
        if valores:
            self.id_selecionado = valores[0]
            self.entry_codigo.delete(0, tk.END)
            self.entry_nome.delete(0, tk.END)
            self.combo_professor.set("")
            self.entry_codigo.insert(0, valores[1])
            self.entry_nome.insert(0, valores[2])
            if valores[3]:
                self.combo_professor.set(valores[3])
    
    def listar_disciplinas(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        sessao = SessaoLocal()
        try:
            disciplinas = sessao.query(Disciplina).order_by(Disciplina.nome).all()
            for disc in disciplinas:
                nome_prof = disc.professor.nome if disc.professor else ""
                self.tree.insert("", tk.END, values=(
                    disc.id,
                    disc.codigo,
                    disc.nome,
                    nome_prof
                ))
        finally:
            sessao.close()
    
    def incluir_disciplina(self):
        codigo = self.entry_codigo.get().strip()
        nome = self.entry_nome.get().strip()
        nome_professor = self.combo_professor.get().strip()
        
        if not codigo or not nome:
            messagebox.showwarning("Aviso", "Código e nome são obrigatórios!")
            return
        
        professor_id = None
        if nome_professor:
            professor_id = self.professores_dict.get(nome_professor)
        
        sessao = SessaoLocal()
        try:
            existe = sessao.query(Disciplina).filter(Disciplina.codigo == codigo).first()
            if existe:
                messagebox.showerror("Erro", f"Código {codigo} já existe!")
                return
            nova = Disciplina(codigo=codigo, nome=nome, professor_id=professor_id)
            sessao.add(nova)
            sessao.commit()
            messagebox.showinfo("Sucesso", f"Disciplina {nome} cadastrada!")
            self.limpar_formulario()
            self.listar_disciplinas()
        except Exception as e:
            sessao.rollback()
            messagebox.showerror("Erro", str(e))
        finally:
            sessao.close()
    
    def alterar_disciplina(self):
        if not self.id_selecionado:
            messagebox.showwarning("Aviso", "Selecione uma disciplina na lista para alterar!")
            return
        
        novo_codigo = self.entry_codigo.get().strip()
        novo_nome = self.entry_nome.get().strip()
        nome_professor = self.combo_professor.get().strip()
        
        if not novo_codigo or not novo_nome:
            messagebox.showwarning("Aviso", "Código e nome são obrigatórios!")
            return
        
        professor_id = None
        if nome_professor:
            professor_id = self.professores_dict.get(nome_professor)
        
        if not messagebox.askyesno("Confirmar", "Alterar esta disciplina?"):
            return
        
        sessao = SessaoLocal()
        try:
            disciplina = sessao.query(Disciplina).filter(Disciplina.id == self.id_selecionado).first()
            if not disciplina:
                messagebox.showerror("Erro", "Disciplina não encontrada!")
                return
            
            if novo_codigo != disciplina.codigo:
                existe = sessao.query(Disciplina).filter(Disciplina.codigo == novo_codigo, Disciplina.id != self.id_selecionado).first()
                if existe:
                    messagebox.showerror("Erro", f"Código {novo_codigo} já existe!")
                    return
            
            disciplina.codigo = novo_codigo
            disciplina.nome = novo_nome
            disciplina.professor_id = professor_id
            sessao.commit()
            messagebox.showinfo("Sucesso", "Disciplina alterada!")
            self.limpar_formulario()
            self.listar_disciplinas()
        except Exception as e:
            sessao.rollback()
            messagebox.showerror("Erro", str(e))
        finally:
            sessao.close()
    
    def excluir_disciplina(self):
        if not self.id_selecionado:
            messagebox.showwarning("Aviso", "Selecione uma disciplina na lista para excluir!")
            return
        
        sessao = SessaoLocal()
        try:
            disciplina = sessao.query(Disciplina).filter(Disciplina.id == self.id_selecionado).first()
            if not disciplina:
                messagebox.showerror("Erro", "Disciplina não encontrada!")
                return
            
            nome_disciplina = disciplina.nome
            if not messagebox.askyesno("Confirmar", f"Excluir {nome_disciplina}? Todas as notas desta disciplina também serão excluídas!"):
                return
            
            sessao.delete(disciplina)
            sessao.commit()
            messagebox.showinfo("Sucesso", f"Disciplina {nome_disciplina} excluída!")
            self.limpar_formulario()
            self.listar_disciplinas()
        except Exception as e:
            sessao.rollback()
            messagebox.showerror("Erro", str(e))
        finally:
            sessao.close()