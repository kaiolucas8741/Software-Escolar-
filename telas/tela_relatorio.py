import tkinter as tk
from tkinter import ttk, messagebox
from banco.conexao import SessaoLocal
from banco.modelos import Aluno, Nota, Disciplina

class TelaRelatorio:
    def __init__(self, parent):
        # Detecta se parent é a janela root ou um frame
        if isinstance(parent, tk.Toplevel) or isinstance(parent, tk.Tk):
            # Modo janela separada
            self.janela = tk.Toplevel(parent)
            self.janela.title("Relatório de Notas - Boletim")
            self.janela.geometry("900x600")
            self.janela.resizable(True, True)
            self.janela.grab_set()
            self.container = self.janela
            self.é_janela = True
        else:
            # Modo frame integrado
            self.container = parent
            self.é_janela = False
        
        self.criar_widgets()
        self.carregar_alunos()
        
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
    
    def carregar_alunos(self):
        sessao = SessaoLocal()
        try:
            alunos = sessao.query(Aluno).order_by(Aluno.nome).all()
            self.lista_alunos = alunos
            self.combo_aluno['values'] = [f"{a.matricula} - {a.nome}" for a in alunos]
        finally:
            sessao.close()
    
    def criar_widgets(self):
        main_frame = ttk.Frame(self.container, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        titulo = ttk.Label(main_frame, text="📊 BOLETIM ESCOLAR", font=("Arial", 18, "bold"))
        titulo.pack(pady=10)
        frame_selecao = ttk.Frame(main_frame)
        frame_selecao.pack(fill=tk.X, pady=10)
        ttk.Label(frame_selecao, text="Selecione o Aluno:", font=("Arial", 11)).pack(side=tk.LEFT, padx=5)
        self.combo_aluno = ttk.Combobox(frame_selecao, width=50, state="readonly")
        self.combo_aluno.pack(side=tk.LEFT, padx=5)
        self.btn_buscar = ttk.Button(frame_selecao, text="🔍 Gerar Boletim", command=self.gerar_boletim)
        self.btn_buscar.pack(side=tk.LEFT, padx=10)
        ttk.Separator(main_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        self.frame_boletim = ttk.LabelFrame(main_frame, text="Boletim do Aluno", padding="10")
        self.frame_boletim.pack(fill=tk.BOTH, expand=True, pady=10)
        self.label_aluno_info = ttk.Label(self.frame_boletim, text="", font=("Arial", 12, "bold"))
        self.label_aluno_info.pack(anchor=tk.W, pady=5)
        self.label_media = ttk.Label(self.frame_boletim, text="", font=("Arial", 11))
        self.label_media.pack(anchor=tk.W, pady=5)
        self.label_situacao = ttk.Label(self.frame_boletim, text="", font=("Arial", 11, "bold"))
        self.label_situacao.pack(anchor=tk.W, pady=5)
        colunas = ("disciplina", "bim1", "bim2", "bim3", "bim4", "media")
        self.tree_notas = ttk.Treeview(self.frame_boletim, columns=colunas, show="headings", height=10)
        self.tree_notas.heading("disciplina", text="Disciplina")
        self.tree_notas.heading("bim1", text="1º Bim")
        self.tree_notas.heading("bim2", text="2º Bim")
        self.tree_notas.heading("bim3", text="3º Bim")
        self.tree_notas.heading("bim4", text="4º Bim")
        self.tree_notas.heading("media", text="Média")
        self.tree_notas.column("disciplina", width=200)
        self.tree_notas.column("bim1", width=80, anchor=tk.CENTER)
        self.tree_notas.column("bim2", width=80, anchor=tk.CENTER)
        self.tree_notas.column("bim3", width=80, anchor=tk.CENTER)
        self.tree_notas.column("bim4", width=80, anchor=tk.CENTER)
        self.tree_notas.column("media", width=80, anchor=tk.CENTER)
        scrollbar = ttk.Scrollbar(self.frame_boletim, orient=tk.VERTICAL, command=self.tree_notas.yview)
        self.tree_notas.configure(yscrollcommand=scrollbar.set)
        self.tree_notas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=10)
    
    def obter_id_aluno(self, texto_combo):
        try:
            return texto_combo.split(" - ")[0].strip()
        except:
            return None    
    def gerar_boletim(self):
        aluno_texto = self.combo_aluno.get()        
        if not aluno_texto:
            messagebox.showwarning("Aviso", "Selecione um aluno!")
            return        
        matricula_aluno = self.obter_id_aluno(aluno_texto)
        for item in self.tree_notas.get_children():
            self.tree_notas.delete(item)
        sessao = SessaoLocal()
        try:
            aluno = sessao.query(Aluno).filter(Aluno.matricula == matricula_aluno).first()
            if not aluno:
                messagebox.showerror("Erro", "Aluno não encontrado!")
                return
            self.label_aluno_info.config(text=f"Aluno: {aluno.nome} | Matrícula: {aluno.matricula} | Turma: {aluno.turma or 'Não informada'}")
            disciplinas = sessao.query(Disciplina).order_by(Disciplina.nome).all()            
            notas_por_disciplina = {}
            for disciplina in disciplinas:
                notas_por_disciplina[disciplina.id] = {
                    'nome': disciplina.nome,
                    'notas': {1: None, 2: None, 3:  None, 4: None}
                }
            notas = sessao.query(Nota).filter(Nota.aluno_id == aluno.id).all()
            for nota in notas:
                if nota.disciplina_id in notas_por_disciplina:
                    notas_por_disciplina[nota.disciplina_id]['notas'][nota.bimestre] = nota.valor
            total_notas = 0
            total_disciplinas_com_nota = 0
            for disc_id, dados in notas_por_disciplina.items():
                bim1 = dados['notas'][1]
                bim2 = dados['notas'][2]
                bim3 = dados['notas'][3]
                bim4 = dados['notas'][4]
                notas_validas = [n for n in [bim1, bim2, bim3, bim4] if n is not None]
                if notas_validas:
                    media = sum(notas_validas) / len(notas_validas)
                    total_notas += media
                    total_disciplinas_com_nota += 1
                else:
                    media = None
                self.tree_notas.insert("", tk.END, values=(
                    dados['nome'],
                    f"{bim1:.1f}" if bim1 is not None else "-",
                    f"{bim2:.1f}" if bim2 is not None else "-",
                    f"{bim3:.1f}" if bim3 is not None else "-",
                    f"{bim4:.1f}" if bim4 is not None else "-",
                    f"{media:.1f}" if media is not None else "-"
                ))
            # Calcular média geral
            if total_disciplinas_com_nota > 0:
                media_geral = total_notas / total_disciplinas_com_nota
                self.label_media.config(text=f"Média Geral: {media_geral:.1f}")
                
                if media_geral >= 7:
                    self.label_situacao.config(text="Situação: ✅ APROVADO", foreground="#27ae60")
                elif media_geral >= 5:
                    self.label_situacao.config(text="Situação: ⚠️ RECUPERAÇÃO", foreground="#f39c12")
                else:
                    self.label_situacao.config(text="Situação: ❌ REPROVADO", foreground="#c0392b")
            else:
                self.label_media.config(text="Média Geral: Sem notas lançadas")
                self.label_situacao.config(text="Situação: Sem notas lançadas", foreground="#7f8c8d")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao gerar boletim: {str(e)}")
        finally:
            sessao.close()