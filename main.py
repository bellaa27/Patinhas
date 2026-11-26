"""
DESAFIO TECH SOLUTIONS 2026
Sistema de Gestão de Resgate de Cães de Rua — "Patinhas do Bem"
Banco de Dados: MySQL
Aluno: [SEU NOME] | Turma: 3º A — Técnico em Desenvolvimento de Sistemas
"""

from datetime import datetime

import tkinter as tk
from tkinter import ttk, messagebox, filedialog

import mysql.connector
from mysql.connector import Error

import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


# =====================================================================
# 1) CONEXÃO COM O MYSQL  ←←← AJUSTE AQUI
# =====================================================================
DB_CONFIG = {
    "host":     "localhost",
    "port":     3306,
    "user":     "root",
    "password": "",          # ←←← SUA SENHA AQUI
    "database": "patinhas",
    ...
}

def conectar():
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except Error as e:
        messagebox.showerror(
            "Erro de conexão",
            f"Não foi possível conectar ao MySQL:\n\n{e}\n\n"
            "Verifique se o MySQL está rodando e se a senha em DB_CONFIG está correta."
        )
        raise


# ---- CRUD: cães -----------------------------------------------------
def inserir_cao(nome, raca, porte, idade, sexo, status, data_resgate, obs):
    conn = conectar()
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO caes
              (nome, raca, porte, idade, sexo, status, data_resgate, observacoes)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
        """, (nome, raca, porte, idade, sexo, status, data_resgate, obs))
        conn.commit()
    finally:
        conn.close()


def listar_caes(filtro=""):
    conn = conectar()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT id, nome, raca, porte, idade, sexo, status, data_resgate
            FROM caes
            WHERE nome LIKE %s OR status LIKE %s
            ORDER BY id DESC
        """, (f"%{filtro}%", f"%{filtro}%"))
        return cur.fetchall()
    finally:
        conn.close()


def atualizar_cao(id_, **campos):
    if not campos:
        return
    sets = ", ".join(f"{k}=%s" for k in campos)
    valores = list(campos.values()) + [id_]
    conn = conectar()
    try:
        cur = conn.cursor()
        cur.execute(f"UPDATE caes SET {sets} WHERE id=%s", valores)
        conn.commit()
    finally:
        conn.close()


def excluir_cao(id_):
    conn = conectar()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM caes WHERE id=%s", (id_,))
        conn.commit()
    finally:
        conn.close()


# ---- CRUD: denúncias -----------------------------------------------
def inserir_denuncia(nome, tel, local, situacao, descricao):
    conn = conectar()
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO denuncias
              (nome_denun, telefone, local, situacao, descricao)
            VALUES (%s,%s,%s,%s,%s)
        """, (nome, tel, local, situacao, descricao))
        conn.commit()
    finally:
        conn.close()


def listar_denuncias():
    conn = conectar()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT id, nome_denun, telefone, local, situacao, data_denun
            FROM denuncias ORDER BY id DESC
        """)
        return cur.fetchall()
    finally:
        conn.close()


def excluir_denuncia(id_):
    conn = conectar()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM denuncias WHERE id=%s", (id_,))
        conn.commit()
    finally:
        conn.close()


# ---- CRUD: adotantes -----------------------------------------------
def inserir_adotante(nome, telefone, email, cidade, cao_id, data_adocao):
    conn = conectar()
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO adotantes
              (nome, telefone, email, cidade, cao_id, data_adocao)
            VALUES (%s,%s,%s,%s,%s,%s)
        """, (nome, telefone, email, cidade, cao_id, data_adocao))
        cur.execute("UPDATE caes SET status='Adotado' WHERE id=%s", (cao_id,))
        conn.commit()
    finally:
        conn.close()


def listar_adotantes():
    conn = conectar()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT a.id, a.nome, a.telefone, a.cidade, c.nome, a.data_adocao
            FROM adotantes a
            LEFT JOIN caes c ON c.id = a.cao_id
            ORDER BY a.id DESC
        """)
        return cur.fetchall()
    finally:
        conn.close()


# =====================================================================
# 2) CIÊNCIA DE DADOS
# =====================================================================
def df_caes():
    conn = conectar()
    try:
        return pd.read_sql("SELECT * FROM caes", conn)
    finally:
        conn.close()


def df_denuncias():
    conn = conectar()
    try:
        return pd.read_sql("SELECT * FROM denuncias", conn)
    finally:
        conn.close()


def df_adotantes():
    conn = conectar()
    try:
        return pd.read_sql("SELECT * FROM adotantes", conn)
    finally:
        conn.close()


def indicadores():
    caes = df_caes()
    adot = df_adotantes()
    den = df_denuncias()

    total = len(caes)
    adotados    = int((caes["status"] == "Adotado").sum()) if total else 0
    disponiveis = int((caes["status"] == "Disponível").sum()) if total else 0
    tratamento  = int((caes["status"] == "Em tratamento").sum()) if total else 0
    taxa        = (adotados / total * 100) if total else 0

    return {
        "Total de cães":          total,
        "Adotados":               adotados,
        "Disponíveis":            disponiveis,
        "Em tratamento":          tratamento,
        "Taxa de adoção (%)":     f"{taxa:.1f}",
        "Denúncias recebidas":    len(den),
        "Adotantes cadastrados":  len(adot),
    }


def exportar_relatorio_csv():
    caes = df_caes()
    if caes.empty:
        messagebox.showwarning("Aviso", "Não há dados para exportar.")
        return
    caminho = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV", "*.csv")],
        initialfile=f"relatorio_patinhas_{datetime.now():%Y%m%d_%H%M}.csv",
    )
    if not caminho:
        return
    caes.to_csv(caminho, index=False, encoding="utf-8-sig")
    messagebox.showinfo("Exportado", f"Relatório salvo em:\n{caminho}")


# =====================================================================
# 3) INTERFACE GRÁFICA
# =====================================================================
class AppPatinhas(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("🐾 Patinhas do Bem — Gestão de Resgate (MySQL)")
        self.geometry("1100x700")
        self.minsize(1000, 620)

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Treeview", rowheight=26, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        style.configure("TNotebook.Tab", padding=[14, 6])

        self._montar_menu()
        self._montar_notebook()

    def _montar_menu(self):
        barra = tk.Menu(self)

        m_arq = tk.Menu(barra, tearoff=0)
        m_arq.add_command(label="Exportar relatório CSV…",
                          command=exportar_relatorio_csv)
        m_arq.add_separator()
        m_arq.add_command(label="Sair", command=self.destroy)
        barra.add_cascade(label="Arquivo", menu=m_arq)

        m_ajuda = tk.Menu(barra, tearoff=0)
        m_ajuda.add_command(
            label="Sobre o sistema",
            command=lambda: messagebox.showinfo(
                "Sobre",
                "Patinhas do Bem v1.0 (MySQL)\n"
                "Desafio Tech Solutions 2026\n"
                "3º A — Técnico em Desenvolvimento de Sistemas"))
        barra.add_cascade(label="Ajuda", menu=m_ajuda)

        self.config(menu=barra)

    def _montar_notebook(self):
        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=8, pady=8)

        self.aba_caes      = AbaCaes(nb)
        self.aba_denuncias = AbaDenuncias(nb)
        self.aba_adotantes = AbaAdotantes(nb)
        self.aba_dashboard = AbaDashboard(nb)

        nb.add(self.aba_caes,      text="🐶 Cães")
        nb.add(self.aba_denuncias, text="📢 Denúncias")
        nb.add(self.aba_adotantes, text="🏡 Adotantes")
        nb.add(self.aba_dashboard, text="📊 Dashboard")

        nb.bind("<<NotebookTabChanged>>",
                lambda e: self.aba_dashboard.atualizar())


# =====================================================================
# ABA 1 — CRUD de Cães
# =====================================================================
class AbaCaes(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.id_sel = None

        form = ttk.LabelFrame(self, text="Cadastro / Edição de Cão")
        form.pack(fill="x", padx=10, pady=8)

        self.e_nome = self._campo(form, "Nome:", 0, 0)
        self.e_raca = self._campo(form, "Raça:", 0, 2)
        self.cb_porte  = self._combo(form, "Porte:", 1, 0, ("Pequeno", "Médio", "Grande"))
        self.cb_idade  = self._combo(form, "Idade:", 1, 2, ("Filhote", "Adulto", "Idoso"))
        self.cb_sexo   = self._combo(form, "Sexo:",  2, 0, ("Macho", "Fêmea"))
        self.cb_status = self._combo(form, "Status:", 2, 2,
                                     ("Disponível", "Em tratamento", "Adotado"))

        ttk.Label(form, text="Data resgate (AAAA-MM-DD):").grid(
            row=3, column=0, sticky="w", padx=5, pady=4)
        self.e_data = ttk.Entry(form, width=18)
        self.e_data.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.e_data.grid(row=3, column=1, sticky="w")

        ttk.Label(form, text="Observações:").grid(
            row=4, column=0, sticky="nw", padx=5, pady=4)
        self.e_obs = tk.Text(form, height=2, width=60)
        self.e_obs.grid(row=4, column=1, columnspan=3, sticky="we", pady=4)

        botoes = ttk.Frame(form)
        botoes.grid(row=5, column=0, columnspan=4, pady=8)
        ttk.Button(botoes, text="➕ Cadastrar",
                   command=self.cadastrar).pack(side="left", padx=4)
        ttk.Button(botoes, text="✏️ Atualizar",
                   command=self.atualizar).pack(side="left", padx=4)
        ttk.Button(botoes, text="🗑️ Excluir",
                   command=self.excluir).pack(side="left", padx=4)
        ttk.Button(botoes, text="🧹 Limpar",
                   command=self.limpar).pack(side="left", padx=4)

        filtro_frame = ttk.Frame(self)
        filtro_frame.pack(fill="x", padx=10, pady=4)
        ttk.Label(filtro_frame, text="Buscar:").pack(side="left")
        self.e_filtro = ttk.Entry(filtro_frame, width=30)
        self.e_filtro.pack(side="left", padx=5)
        self.e_filtro.bind("<KeyRelease>", lambda e: self.carregar())

        cols = ("ID", "Nome", "Raça", "Porte", "Idade", "Sexo", "Status", "Resgate")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=12)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=110, anchor="center")
        self.tree.column("Nome", width=150, anchor="w")
        self.tree.pack(fill="both", expand=True, padx=10, pady=(4, 10))
        self.tree.bind("<<TreeviewSelect>>", self.selecionar)

        self.carregar()

    def _campo(self, parent, texto, row, col):
        ttk.Label(parent, text=texto).grid(row=row, column=col, sticky="w", padx=5, pady=4)
        e = ttk.Entry(parent, width=25)
        e.grid(row=row, column=col + 1, sticky="w", padx=5)
        return e

    def _combo(self, parent, texto, row, col, valores):
        ttk.Label(parent, text=texto).grid(row=row, column=col, sticky="w", padx=5, pady=4)
        cb = ttk.Combobox(parent, values=valores, width=22, state="readonly")
        cb.grid(row=row, column=col + 1, sticky="w", padx=5)
        cb.current(0)
        return cb

    def cadastrar(self):
        try:
            inserir_cao(
                self.e_nome.get().strip(),
                self.e_raca.get().strip(),
                self.cb_porte.get(),
                self.cb_idade.get(),
                self.cb_sexo.get(),
                self.cb_status.get(),
                self.e_data.get().strip(),
                self.e_obs.get("1.0", "end").strip(),
            )
            messagebox.showinfo("OK", "Cão cadastrado com sucesso!")
            self.carregar()
            self.limpar()
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível cadastrar:\n{e}")

    def atualizar(self):
        if not self.id_sel:
            messagebox.showwarning("Aviso", "Selecione um cão na tabela.")
            return
        try:
            atualizar_cao(
                self.id_sel,
                nome=self.e_nome.get().strip(),
                raca=self.e_raca.get().strip(),
                porte=self.cb_porte.get(),
                idade=self.cb_idade.get(),
                sexo=self.cb_sexo.get(),
                status=self.cb_status.get(),
                data_resgate=self.e_data.get().strip(),
                observacoes=self.e_obs.get("1.0", "end").strip(),
            )
            messagebox.showinfo("OK", "Cão atualizado!")
            self.carregar()
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao atualizar:\n{e}")

    def excluir(self):
        if not self.id_sel:
            messagebox.showwarning("Aviso", "Selecione um cão na tabela.")
            return
        if not messagebox.askyesno("Confirmar", "Excluir este cão?"):
            return
        try:
            excluir_cao(self.id_sel)
            messagebox.showinfo("OK", "Cão excluído.")
            self.carregar()
            self.limpar()
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao excluir:\n{e}")

    def limpar(self):
        self.id_sel = None
        self.e_nome.delete(0, "end")
        self.e_raca.delete(0, "end")
        self.e_data.delete(0, "end")
        self.e_data.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.e_obs.delete("1.0", "end")
        self.cb_porte.current(0)
        self.cb_idade.current(0)
        self.cb_sexo.current(0)
        self.cb_status.current(0)

    def carregar(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for r in listar_caes(self.e_filtro.get()):
            self.tree.insert("", "end", values=r)

    def selecionar(self, _event):
        sel = self.tree.selection()
        if not sel:
            return
        v = self.tree.item(sel[0], "values")
        self.id_sel = int(v[0])
        self.e_nome.delete(0, "end"); self.e_nome.insert(0, v[1])
        self.e_raca.delete(0, "end"); self.e_raca.insert(0, v[2])
        self.cb_porte.set(v[3])
        self.cb_idade.set(v[4])
        self.cb_sexo.set(v[5])
        self.cb_status.set(v[6])
        self.e_data.delete(0, "end"); self.e_data.insert(0, v[7])


# =====================================================================
# ABA 2 — Denúncias
# =====================================================================
class AbaDenuncias(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)

        form = ttk.LabelFrame(self, text="Registrar denúncia de cão em situação de rua")
        form.pack(fill="x", padx=10, pady=8)

        ttk.Label(form, text="Seu nome:").grid(row=0, column=0, sticky="w", padx=5, pady=4)
        self.e_nome = ttk.Entry(form, width=30); self.e_nome.grid(row=0, column=1, padx=5)

        ttk.Label(form, text="Telefone:").grid(row=0, column=2, sticky="w", padx=5)
        self.e_tel = ttk.Entry(form, width=20); self.e_tel.grid(row=0, column=3, padx=5)

        ttk.Label(form, text="Local:").grid(row=1, column=0, sticky="w", padx=5, pady=4)
        self.e_local = ttk.Entry(form, width=64)
        self.e_local.grid(row=1, column=1, columnspan=3, padx=5, sticky="w")

        ttk.Label(form, text="Situação:").grid(row=2, column=0, sticky="w", padx=5)
        self.cb_sit = ttk.Combobox(form, values=(
            "Ferido", "Desnutrido", "Abandonado", "Atropelado", "Maus-tratos", "Outro"),
            state="readonly", width=20)
        self.cb_sit.grid(row=2, column=1, padx=5, sticky="w"); self.cb_sit.current(0)

        ttk.Label(form, text="Descrição:").grid(row=3, column=0, sticky="nw", padx=5, pady=4)
        self.e_desc = tk.Text(form, height=3, width=64)
        self.e_desc.grid(row=3, column=1, columnspan=3, padx=5, pady=4)

        ttk.Button(form, text="📨 Enviar denúncia",
                   command=self.salvar).grid(row=4, column=1, pady=6, sticky="w")

        cols = ("ID", "Denunciante", "Telefone", "Local", "Situação", "Data")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=12)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=140, anchor="center")
        self.tree.column("Local", width=280, anchor="w")
        self.tree.pack(fill="both", expand=True, padx=10, pady=(4, 6))

        ttk.Button(self, text="🗑️ Excluir denúncia selecionada",
                   command=self.excluir).pack(pady=(0, 10))

        self.carregar()

    def salvar(self):
        try:
            inserir_denuncia(
                self.e_nome.get().strip(),
                self.e_tel.get().strip(),
                self.e_local.get().strip(),
                self.cb_sit.get(),
                self.e_desc.get("1.0", "end").strip(),
            )
            messagebox.showinfo("OK", "Denúncia registrada!")
            self.e_nome.delete(0, "end")
            self.e_tel.delete(0, "end")
            self.e_local.delete(0, "end")
            self.e_desc.delete("1.0", "end")
            self.carregar()
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def excluir(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Aviso", "Selecione uma denúncia.")
            return
        if not messagebox.askyesno("Confirmar", "Excluir denúncia?"):
            return
        id_ = int(self.tree.item(sel[0], "values")[0])
        excluir_denuncia(id_)
        self.carregar()

    def carregar(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for r in listar_denuncias():
            self.tree.insert("", "end", values=r)


# =====================================================================
# ABA 3 — Adotantes
# =====================================================================
class AbaAdotantes(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)

        form = ttk.LabelFrame(self, text="Nova adoção")
        form.pack(fill="x", padx=10, pady=8)

        ttk.Label(form, text="Nome:").grid(row=0, column=0, sticky="w", padx=5, pady=4)
        self.e_nome = ttk.Entry(form, width=30); self.e_nome.grid(row=0, column=1, padx=5)

        ttk.Label(form, text="Telefone:").grid(row=0, column=2, sticky="w", padx=5)
        self.e_tel = ttk.Entry(form, width=20); self.e_tel.grid(row=0, column=3, padx=5)

        ttk.Label(form, text="E-mail:").grid(row=1, column=0, sticky="w", padx=5)
        self.e_email = ttk.Entry(form, width=30); self.e_email.grid(row=1, column=1, padx=5)

        ttk.Label(form, text="Cidade:").grid(row=1, column=2, sticky="w", padx=5)
        self.e_cidade = ttk.Entry(form, width=20); self.e_cidade.grid(row=1, column=3, padx=5)

        ttk.Label(form, text="Cão adotado:").grid(row=2, column=0, sticky="w", padx=5)
        self.cb_cao = ttk.Combobox(form, state="readonly", width=40)
        self.cb_cao.grid(row=2, column=1, columnspan=2, padx=5, sticky="w")

        ttk.Label(form, text="Data:").grid(row=2, column=3, sticky="w", padx=5)
        self.e_data = ttk.Entry(form, width=20)
        self.e_data.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.e_data.grid(row=2, column=4, padx=5)

        ttk.Button(form, text="🏡 Registrar adoção",
                   command=self.salvar).grid(row=3, column=1, pady=8, sticky="w")

        cols = ("ID", "Adotante", "Telefone", "Cidade", "Cão", "Data")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=14)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=150, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=10, pady=(4, 10))

        self.carregar()

    def carregar(self):
        caes_disp = [r for r in listar_caes() if r[6] != "Adotado"]
        self.cb_cao["values"] = [f"{r[0]} - {r[1]}" for r in caes_disp]
        if caes_disp:
            self.cb_cao.current(0)

        for row in self.tree.get_children():
            self.tree.delete(row)
        for r in listar_adotantes():
            self.tree.insert("", "end", values=r)

    def salvar(self):
        try:
            cao_txt = self.cb_cao.get()
            if not cao_txt:
                messagebox.showwarning("Aviso", "Nenhum cão disponível para adoção.")
                return
            cao_id = int(cao_txt.split(" - ")[0])
            inserir_adotante(
                self.e_nome.get().strip(),
                self.e_tel.get().strip(),
                self.e_email.get().strip(),
                self.e_cidade.get().strip(),
                cao_id,
                self.e_data.get().strip(),
            )
            messagebox.showinfo("OK", "Adoção registrada! 🐾")
            self.carregar()
        except Exception as e:
            messagebox.showerror("Erro", str(e))


# =====================================================================
# ABA 4 — Dashboard
# =====================================================================
class AbaDashboard(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)

        self.kpi_frame = ttk.Frame(self)
        self.kpi_frame.pack(fill="x", padx=10, pady=8)

        self.fig = plt.Figure(figsize=(10, 4.5), dpi=90)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=8)

        barra = ttk.Frame(self)
        barra.pack(fill="x", pady=(0, 8))
        ttk.Button(barra, text="🔄 Atualizar dashboard",
                   command=self.atualizar).pack(side="left", padx=10)
        ttk.Button(barra, text="📤 Exportar CSV",
                   command=exportar_relatorio_csv).pack(side="left")

        self.atualizar()

    def _card(self, parent, titulo, valor):
        f = tk.Frame(parent, bg="#fff7ed", highlightbackground="#f97316",
                     highlightthickness=2, padx=14, pady=8)
        tk.Label(f, text=titulo, bg="#fff7ed", fg="#6b7280",
                 font=("Segoe UI", 9)).pack()
        tk.Label(f, text=str(valor), bg="#fff7ed", fg="#ea580c",
                 font=("Segoe UI", 18, "bold")).pack()
        return f

    def atualizar(self):
        for w in self.kpi_frame.winfo_children():
            w.destroy()
        kpis = indicadores()
        for titulo, valor in kpis.items():
            self._card(self.kpi_frame, titulo, valor).pack(
                side="left", padx=6, pady=4, fill="y")

        self.fig.clear()
        caes = df_caes()
        den = df_denuncias()

        ax1 = self.fig.add_subplot(1, 3, 1)
        if not caes.empty:
            caes["status"].value_counts().plot(
                kind="pie", ax=ax1, autopct="%1.0f%%",
                colors=["#f97316", "#fbbf24", "#22c55e"])
            ax1.set_ylabel("")
        else:
            ax1.text(0.5, 0.5, "Sem dados", ha="center")
        ax1.set_title("Status dos cães")

        ax2 = self.fig.add_subplot(1, 3, 2)
        if not caes.empty:
            caes["porte"].value_counts().plot(kind="bar", ax=ax2, color="#f97316")
            ax2.tick_params(axis="x", rotation=0)
        else:
            ax2.text(0.5, 0.5, "Sem dados", ha="center")
        ax2.set_title("Cães por porte")

        ax3 = self.fig.add_subplot(1, 3, 3)
        if not den.empty:
            den["data_denun"] = pd.to_datetime(den["data_denun"])
            serie = den.groupby(den["data_denun"].dt.date).size()
            serie.plot(kind="line", marker="o", ax=ax3, color="#ea580c")
        else:
            ax3.text(0.5, 0.5, "Sem dados", ha="center")
        ax3.set_title("Denúncias por dia")
        ax3.tick_params(axis="x", rotation=45)

        self.fig.tight_layout()
        self.canvas.draw()


# =====================================================================
# EXECUÇÃO
# =====================================================================
if __name__ == "__main__":
    app = AppPatinhas()
    app.mainloop()