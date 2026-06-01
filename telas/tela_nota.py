import tkinter as tk
from tkinter import ttk, messagebox
from banco.conexao import SessaoLocal
from banco.modelos import Aluno, Disciplina, Nota

class TelaNota:
    def __init__(self, parent):
        # Detecta se parent é a janela root ou um frame
        if isinstance(parent, tk.Toplevel) or isinstance(parent, tk.Tk):
            # Modo janela separada
            self.janela = tk.Toplevel(parent)
            self.janela.title("Manter Notas")
            self.janela.geometry("1000x600")
            self.janela.resizable(True, True)
            self.janela.grab_set()
            self.container = self.janela
            self.é_janela = True
        else:
            # Modo frame integrado
            self.container = parent
            self.é_janela = False
        
        self.criar_widgets()
        self.carregar_combo_box()
        self.listar_notas()
        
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
    
    def carregar_combo_box(self):
        sessao = SessaoLocal()
        try:
            alunos = sessao.query(Aluno).order_by(Aluno.nome).all()
            self.combo_aluno['values'] = [f"{a.id} - {a.nome} ({a.matricula})" for a in alunos]
            
            disciplinas = sessao.query(Disciplina).order_by(Disciplina.nome).all()
            self.combo_disciplina['values'] = [f"{d.id} - {d.nome} ({d.codigo})" for d in disciplinas]
        finally:
            sessao.close()
    
    def criar_widgets(self):
        main_frame = ttk.Frame(self.container, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        titulo = ttk.Label(main_frame, text="✏️ LANÇAMENTO DE NOTAS", font=("Arial", 16, "bold"))
        titulo.pack(pady=10)
        frame_form = ttk.LabelFrame(main_frame, text="Dados da Nota", padding="10")
        frame_form.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        ttk.Label(frame_form, text="Aluno:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.combo_aluno = ttk.Combobox(frame_form, width=45, state="readonly")
        self.combo_aluno.grid(row=0, column=1, pady=5, padx=(5, 0))
        ttk.Label(frame_form, text="Disciplina:", font=("Arial", 10, "bold")).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.combo_disciplina = ttk.Combobox(frame_form, width=45, state="readonly")
        self.combo_disciplina.grid(row=1, column=1, pady=5, padx=(5, 0))
        ttk.Label(frame_form, text="Bimestre:", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.combo_bimestre = ttk.Combobox(frame_form, width=10, values=["1º Bimestre", "2º Bimestre", "3º Bimestre", "4º Bimestre"], state="readonly")
        self.combo_bimestre.grid(row=2, column=1, sticky=tk.W, pady=5, padx=(5, 0))
        ttk.Label(frame_form, text="Nota (0 a 10):", font=("Arial", 10, "bold")).grid(row=3, column=0, sticky=tk.W, pady=5)
        self.entry_nota = ttk.Entry(frame_form, width=10, font=("Arial", 10))
        self.entry_nota.grid(row=3, column=1, sticky=tk.W, pady=5, padx=(5, 0))
        frame_botoes_form = ttk.Frame(frame_form)
        frame_botoes_form.grid(row=4, column=0, columnspan=2, pady=15)
        self.btn_incluir = ttk.Button(frame_botoes_form, text="➕ Incluir", command=self.incluir_nota, width=12)
        self.btn_incluir.pack(side=tk.LEFT, padx=5)
        self.btn_alterar = ttk.Button(frame_botoes_form, text="✏️ Alterar", command=self.alterar_nota, width=12)
        self.btn_alterar.pack(side=tk.LEFT, padx=5)
        self.btn_excluir = ttk.Button(frame_botoes_form, text="🗑️ Excluir", command=self.excluir_nota, width=12)
        self.btn_excluir.pack(side=tk.LEFT, padx=5)
        self.btn_limpar = ttk.Button(frame_botoes_form, text="🧹 Limpar", command=self.limpar_formulario, width=12)
        self.btn_limpar.pack(side=tk.LEFT, padx=5)
        frame_lista = ttk.LabelFrame(main_frame, text="Notas Lançadas (Organizado por Aluno)", padding="10")
        frame_lista.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        colunas = ("info",)
        self.tree = ttk.Treeview(frame_lista, columns=colunas, show="tree headings", height=20)
        self.tree.heading("#0", text="Aluno / Matéria / Nota")
        self.tree.heading("info", text="Bimestre / Valor")
        self.tree.column("#0", width=350)
        self.tree.column("info", width=150, anchor=tk.CENTER)
        scrollbar = ttk.Scrollbar(frame_lista, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.bind("<<TreeviewSelect>>", self.preencher_formulario)
    
    def limpar_formulario(self):
        self.combo_aluno.set('')
        self.combo_disciplina.set('')
        self.combo_bimestre.set('')
        self.entry_nota.delete(0, tk.END)
    
    def preencher_formulario(self, event=None):
        """Preenche o formulário com os dados da nota selecionada"""
        selecao = self.tree.selection()
        if not selecao:
            return
        item_selecionado = selecao[0]
        # Verifica se é uma nota (tem pai que tem pai = aluno -> disciplina -> nota)
        pai = self.tree.parent(item_selecionado)
        if not pai or not self.tree.parent(pai):
            return  # Não é uma nota, é aluno ou disciplina
        
        item = self.tree.item(item_selecionado)
        valores = item['values']
        if valores:
            # Obter dados do nó pai (disciplina)
            item_disciplina = self.tree.item(pai)
            # Obter dados do avô (aluno)
            avo = self.tree.parent(pai)
            item_aluno = self.tree.item(avo)
            
            self.limpar_formulario()
            # Restaurar os dados do aluno e disciplina dos valores armazenados
            # Armazenamos um dict em 'values' para facilitar
            if isinstance(valores[0], dict):
                data = valores[0]
                self.combo_aluno.set(data['aluno'])
                self.combo_disciplina.set(data['disciplina'])
                self.combo_bimestre.set(data['bimestre'])
                self.entry_nota.insert(0, data['nota'])
    
    def listar_notas(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        sessao = SessaoLocal()
        try:
            # Buscar todos os alunos que possuem notas
            alunos_com_notas = sessao.query(Aluno).filter(
                Aluno.id.in_(sessao.query(Nota.aluno_id).distinct())
            ).order_by(Aluno.nome).all()
            
            for aluno in alunos_com_notas:
                # Criar nó do aluno (pasta)
                id_aluno = f"aluno_{aluno.id}"
                self.tree.insert("", tk.END, iid=id_aluno, text=f"👤 {aluno.nome} ({aluno.matricula})", open=True)
                
                # Buscar disciplinas deste aluno
                disciplinas_aluno = sessao.query(Disciplina).filter(
                    Disciplina.id.in_(
                        sessao.query(Nota.disciplina_id).filter(Nota.aluno_id == aluno.id).distinct()
                    )
                ).order_by(Disciplina.nome).all()
                
                for disciplina in disciplinas_aluno:
                    # Criar nó da disciplina (subpasta)
                    id_disc = f"{id_aluno}_disc_{disciplina.id}"
                    self.tree.insert(id_aluno, tk.END, iid=id_disc, text=f"📚 {disciplina.nome} ({disciplina.codigo})", open=True)
                    
                    # Buscar notas desta disciplina para este aluno
                    notas = sessao.query(Nota).filter(
                        Nota.aluno_id == aluno.id,
                        Nota.disciplina_id == disciplina.id
                    ).order_by(Nota.bimestre).all()
                    
                    for nota in notas:
                        # Criar item da nota
                        id_nota = f"{id_disc}_nota_{nota.id}"
                        bimestre_label = f"{nota.bimestre}º Bim"
                        
                        # Armazenar dados para preencher formulário
                        data = {
                            'aluno': f"{aluno.id} - {aluno.nome} ({aluno.matricula})",
                            'disciplina': f"{disciplina.id} - {disciplina.nome} ({disciplina.codigo})",
                            'bimestre': f"{nota.bimestre}º Bimestre",
                            'nota': str(nota.valor),
                            'nota_id': nota.id
                        }
                        
                        self.tree.insert(id_disc, tk.END, iid=id_nota, text=f"⭐ Nota {nota.valor}", values=(data,))
        finally:
            sessao.close()
    
    def obter_id_selecionado(self, texto_combo):
        try:
            return int(texto_combo.split(" - ")[0])
        except:
            return None
    
    def incluir_nota(self):
        aluno_texto = self.combo_aluno.get()
        disciplina_texto = self.combo_disciplina.get()
        bimestre_texto = self.combo_bimestre.get()
        nota_valor = self.entry_nota.get().strip()
        if not aluno_texto or not disciplina_texto or not bimestre_texto or not nota_valor:
            messagebox.showwarning("Aviso", "Todos os campos são obrigatórios!")
            return
        try:
            nota_valor = float(nota_valor.replace(',', '.'))
            if nota_valor < 0 or nota_valor > 10:
                messagebox.showwarning("Aviso", "Nota deve estar entre 0 e 10!")
                return
        except ValueError:
            messagebox.showwarning("Aviso", "Nota inválida!")
            return
        aluno_id = self.obter_id_selecionado(aluno_texto)
        disciplina_id = self.obter_id_selecionado(disciplina_texto)
        bimestre = int(bimestre_texto[0])
        sessao = SessaoLocal()
        try:
            existe = sessao.query(Nota).filter(
                Nota.aluno_id == aluno_id,
                Nota.disciplina_id == disciplina_id,
                Nota.bimestre == bimestre
            ).first()
            if existe:
                messagebox.showerror("Erro", "Já existe nota para este aluno/disciplina/bimestre!\nUse Alterar.")
                return
            nova = Nota(aluno_id=aluno_id, disciplina_id=disciplina_id, bimestre=bimestre, valor=nota_valor)
            sessao.add(nova)
            sessao.commit()
            messagebox.showinfo("Sucesso", f"Nota {nota_valor} lançada!")
            self.limpar_formulario()
            self.listar_notas()
        except Exception as e:
            sessao.rollback()
            messagebox.showerror("Erro", str(e))
        finally:
            sessao.close()
    
    def alterar_nota(self):
        selecao = self.tree.selection()
        if not selecao:
            messagebox.showwarning("Aviso", "Selecione uma nota na lista para alterar!")
            return
        item_selecionado = selecao[0]
        # Verifica se é uma nota
        pai = self.tree.parent(item_selecionado)
        if not pai or not self.tree.parent(pai):
            messagebox.showwarning("Aviso", "Selecione uma nota (não um aluno ou matéria)!")
            return
        
        item = self.tree.item(item_selecionado)
        valores = item['values']
        if not valores or not isinstance(valores[0], dict):
            messagebox.showwarning("Aviso", "Selecione uma nota válida!")
            return
        
        data = valores[0]
        id_nota = data['nota_id']
        novo_valor = self.entry_nota.get().strip()
        if not novo_valor:
            messagebox.showwarning("Aviso", "Informe a nova nota!")
            return
        try:
            novo_valor = float(novo_valor.replace(',', '.'))
            if novo_valor < 0 or novo_valor > 10:
                messagebox.showwarning("Aviso", "Nota deve estar entre 0 e 10!")
                return
        except ValueError:
            messagebox.showwarning("Aviso", "Nota inválida!")
            return
        if not messagebox.askyesno("Confirmar", "Alterar esta nota?"):
            return
        sessao = SessaoLocal()
        try:
            nota = sessao.query(Nota).filter(Nota.id == id_nota).first()
            if nota:
                nota.valor = novo_valor
                sessao.commit()
                messagebox.showinfo("Sucesso", "Nota alterada!")
                self.limpar_formulario()
                self.listar_notas()
            else:
                messagebox.showerror("Erro", "Nota não encontrada!")
        except Exception as e:
            sessao.rollback()
            messagebox.showerror("Erro", str(e))
        finally:
            sessao.close()
    
    def excluir_nota(self):
        selecao = self.tree.selection()
        if not selecao:
            messagebox.showwarning("Aviso", "Selecione uma nota na lista para excluir!")
            return
        item_selecionado = selecao[0]
        # Verifica se é uma nota
        pai = self.tree.parent(item_selecionado)
        if not pai or not self.tree.parent(pai):
            messagebox.showwarning("Aviso", "Selecione uma nota (não um aluno ou matéria)!")
            return
        
        item = self.tree.item(item_selecionado)
        valores = item['values']
        if not valores or not isinstance(valores[0], dict):
            messagebox.showwarning("Aviso", "Selecione uma nota válida!")
            return
        
        data = valores[0]
        id_nota = data['nota_id']
        
        if not messagebox.askyesno("Confirmar", "Excluir esta nota?"):
            return
        sessao = SessaoLocal()
        try:
            nota = sessao.query(Nota).filter(Nota.id == id_nota).first()
            if nota:
                sessao.delete(nota)
                sessao.commit()
                messagebox.showinfo("Sucesso", "Nota excluída!")
                self.limpar_formulario()
                self.listar_notas()
            else:
                messagebox.showerror("Erro", "Nota não encontrada!")
        except Exception as e:
            sessao.rollback()
            messagebox.showerror("Erro", str(e))
        finally:
            sessao.close()