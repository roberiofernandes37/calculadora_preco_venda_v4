import sys
import csv
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QPushButton, QFrame, QMessageBox, QFileDialog, QScrollArea,
    QTabWidget
)
from PySide6.QtCore import QLocale, Qt

# --- ESTILOS QSS COM MELHORIA NAS ABAS ---
MAIN_STYLE = """
    /* Estilo geral da aplicação */
    QWidget {
        font-size: 11pt;
        background-color: #f0f0f0; 
        color: #333;
    }
    
    /* Estilo do painel de conteúdo das abas */
    QTabWidget::pane {
        border: 1px solid #c8c8c8;
        border-top: none;
    }
    
    /* Estilo das abas não selecionadas */
    QTabBar::tab {
        padding: 10px;
        min-width: 150px;
        font-weight: bold;
        background-color: #d3d3d3;
        color: #555;
        border: 1px solid #c8c8c8;
        border-bottom: none;
        border-top-left-radius: 6px;
        border-top-right-radius: 6px;
    }

    /* Estilo da aba selecionada para dar destaque */
    QTabBar::tab:selected {
        background-color: #f0f0f0; /* Mesma cor do fundo do painel */
        color: #000;
        border-color: #c8c8c8;
        border-bottom-color: #f0f0f0; /* Faz a borda 'desaparecer' e conectar com o painel */
        border-top: 3px solid #007bff; /* BORDA SUPERIOR COLORIDA */
    }

    QFrame#painel {
        border: none;
    }
    QLineEdit {
        border: 1px solid #ccc; border-radius: 4px; padding: 6px; background-color: #fff;
    }
    QPushButton {
        border: none; border-radius: 4px; padding: 10px; background-color: #007bff; color: white;
    }
    QPushButton:hover {
        background-color: #0056b3;
    }
    QPushButton#btn_limpar { 
        background-color: #17a2b8; 
    }
    QPushButton#btn_limpar:hover { 
        background-color: #117a8b; 
    }
    QLabel#titulo_painel {
        font-size: 16pt; font-weight: bold;
    }
    QLabel#resultado_label_custo {
        font-weight: bold; font-size: 16pt; color: #007bff;
    }
    QLabel#markup_percent_label {
        font-weight: bold; font-size: 14pt; color: #c82333;
    }
    QLabel#venda_label, QLabel#margem_resultado_label {
        font-weight: bold; font-size: 20pt; color: #28a745;
    }
    QLabel#header_label {
        font-weight: bold; padding: 4px; border-bottom: 2px solid #ccc;
    }
    QWidget#simulador_resultados {
        background-color: transparent;
    }
    QScrollArea { 
        border: none; 
    }
"""

class CalculadoraPrincipal(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Calculadoras de Preço de Venda")
        self.locale = QLocale(QLocale.Portuguese, QLocale.Brazil)
        
        self.clipboard_data = {}

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)

        header_layout = QHBoxLayout()
        main_title = QLabel("Calculadoras Fiscais e de Preço")
        main_title.setStyleSheet("font-size: 18pt; font-weight: bold;")
        header_layout.addWidget(main_title)
        header_layout.addStretch()
        self.main_layout.addLayout(header_layout)

        self.tabs = QTabWidget()
        self.main_layout.addWidget(self.tabs)

        tab1 = self._criar_painel_simulador_por_margem()
        tab2 = self._criar_painel_calculo_por_preco()
        tab3 = self._criar_painel_simulador_com_impostos()
        tab4 = self._criar_painel_calculo_margem_com_impostos()
        tab5 = self._criar_painel_custo_medio()
        tab6 = self._criar_painel_custo_medio_pis_cofins()
        tab7 = self._criar_painel_quimicos()
        
        self.tabs.addTab(tab1, "Simulador por Margem")
        self.tabs.addTab(tab2, "Calcular Margem (Simples)")
        self.tabs.addTab(tab3, "Simulador com Impostos")
        self.tabs.addTab(tab4, "Calcular Margem (c/ Impostos)")
        self.tabs.addTab(tab5, "Calcular com Custo Médio")
        self.tabs.addTab(tab6, "Calcular com Custo Médio Pis Cofins")
        self.tabs.addTab(tab7, "Calcular Produtos Químicos")

        self.setStyleSheet(MAIN_STYLE)
        self.showMaximized()

    # --- ABA 1: SIMULADOR DE PREÇOS POR MARGEM ---
    def _criar_painel_simulador_por_margem(self):
        painel = QFrame(); painel.setObjectName("painel")
        layout = QVBoxLayout(painel); layout.setContentsMargins(20, 20, 20, 20)
        
        entradas_layout = QGridLayout()
        labels = ["Preço Líquido (R$):", "% IPI:", "% Frete:", "% ST:"]
        self.entries_margem, ordered_widgets = self._criar_campos_entrada(labels, entradas_layout)
        layout.addLayout(entradas_layout)

        botoes_layout = QHBoxLayout()
        self.btn_simular_margem = QPushButton("Simular Preços")
        btn_limpar_margem = QPushButton("Limpar"); btn_limpar_margem.setObjectName("btn_limpar")
        btn_copiar = QPushButton("Copiar"); btn_colar = QPushButton("Colar")
        botoes_layout.addWidget(self.btn_simular_margem); botoes_layout.addStretch()
        botoes_layout.addWidget(btn_copiar); botoes_layout.addWidget(btn_colar); botoes_layout.addWidget(btn_limpar_margem)
        layout.addLayout(botoes_layout)
        
        self.custo_label_margem = QLabel("Custo Total: R$ 0,00"); self.custo_label_margem.setObjectName("resultado_label_custo")
        layout.addWidget(self.custo_label_margem)
        scroll_area = QScrollArea(); scroll_area.setWidgetResizable(True)
        scroll_content = QWidget(); scroll_content.setObjectName("simulador_resultados")
        self.results_layout_margem = QGridLayout(scroll_content); self.results_layout_margem.setAlignment(Qt.AlignTop)
        scroll_area.setWidget(scroll_content)
        layout.addWidget(scroll_area)
        
        self.btn_simular_margem.clicked.connect(self._simular_precos_por_margem)
        btn_limpar_margem.clicked.connect(self._limpar_campos_margem)
        btn_copiar.clicked.connect(lambda: self._copiar_dados(self.entries_margem))
        btn_colar.clicked.connect(lambda: self._colar_dados(self.entries_margem))
        self._conectar_enter(ordered_widgets, self.btn_simular_margem)
        return painel

    # --- ABA 2: CÁLCULO POR PREÇO DE VENDA ---
    def _criar_painel_calculo_por_preco(self):
        painel = QFrame(); painel.setObjectName("painel")
        layout = QVBoxLayout(painel); layout.setContentsMargins(20, 20, 20, 20)
        entradas_layout = QGridLayout()
        labels = ["Preço Líquido (R$):", "% IPI:", "% Frete:", "% ST:", "Preço de Venda (R$):"]
        self.entries_preco, ordered_widgets = self._criar_campos_entrada(labels, entradas_layout)
        layout.addLayout(entradas_layout)
        botoes_layout = QHBoxLayout()
        self.btn_calcular_preco = QPushButton("Calcular Margens")
        btn_limpar_preco = QPushButton("Limpar"); btn_limpar_preco.setObjectName("btn_limpar")
        btn_copiar = QPushButton("Copiar"); btn_colar = QPushButton("Colar")
        botoes_layout.addWidget(self.btn_calcular_preco); botoes_layout.addStretch()
        botoes_layout.addWidget(btn_copiar); botoes_layout.addWidget(btn_colar); botoes_layout.addWidget(btn_limpar_preco)
        layout.addLayout(botoes_layout)
        self.custo_label_preco = QLabel("Custo Total: R$ 0,00"); self.custo_label_preco.setObjectName("resultado_label_custo")
        self.markup_label_preco = QLabel("Markup Percentual: 0.00%"); self.markup_label_preco.setObjectName("markup_percent_label")
        self.margem_resultado_label = QLabel("% Margem Contrib.: 0.00%"); self.margem_resultado_label.setObjectName("margem_resultado_label")
        layout.addWidget(self.custo_label_preco); layout.addWidget(self.markup_label_preco); layout.addWidget(self.margem_resultado_label)
        layout.addStretch()
        self.btn_calcular_preco.clicked.connect(self._calcular_margens_por_preco)
        btn_limpar_preco.clicked.connect(self._limpar_campos_preco)
        btn_copiar.clicked.connect(lambda: self._copiar_dados(self.entries_preco))
        btn_colar.clicked.connect(lambda: self._colar_dados(self.entries_preco))
        self._conectar_enter(ordered_widgets, self.btn_calcular_preco)
        return painel

    # --- ABA 3: SIMULADOR COM IMPOSTOS ---
    def _criar_painel_simulador_com_impostos(self):
        painel = QFrame(); painel.setObjectName("painel")
        layout = QVBoxLayout(painel); layout.setContentsMargins(20, 20, 20, 20)
        entradas_layout = QGridLayout()
        labels = ["Preço Líquido (R$):", "% IPI:", "% Frete:", "% ST:", "% Crédito ICMS:", "% PIS:", "% COFINS:"]
        self.entries_impostos, ordered_widgets = self._criar_campos_entrada(labels, entradas_layout)
        layout.addLayout(entradas_layout)
        botoes_layout = QHBoxLayout()
        self.btn_simular_impostos = QPushButton("Simular Preços com Impostos")
        btn_limpar_impostos = QPushButton("Limpar"); btn_limpar_impostos.setObjectName("btn_limpar")
        btn_copiar = QPushButton("Copiar"); btn_colar = QPushButton("Colar")
        botoes_layout.addWidget(self.btn_simular_impostos); botoes_layout.addStretch()
        botoes_layout.addWidget(btn_copiar); botoes_layout.addWidget(btn_colar); botoes_layout.addWidget(btn_limpar_impostos)
        layout.addLayout(botoes_layout)
        self.custo_label_impostos = QLabel("Custo Total (c/ Créditos): R$ 0,00"); self.custo_label_impostos.setObjectName("resultado_label_custo")
        layout.addWidget(self.custo_label_impostos)
        scroll_area = QScrollArea(); scroll_area.setWidgetResizable(True)
        scroll_content = QWidget(); scroll_content.setObjectName("simulador_resultados")
        self.results_layout_impostos = QGridLayout(scroll_content); self.results_layout_impostos.setAlignment(Qt.AlignTop)
        scroll_area.setWidget(scroll_content)
        layout.addWidget(scroll_area)
        self.btn_simular_impostos.clicked.connect(self._simular_precos_com_impostos)
        btn_limpar_impostos.clicked.connect(self._limpar_campos_impostos)
        btn_copiar.clicked.connect(lambda: self._copiar_dados(self.entries_impostos))
        btn_colar.clicked.connect(lambda: self._colar_dados(self.entries_impostos))
        self._conectar_enter(ordered_widgets, self.btn_simular_impostos)
        return painel

    # --- ABA 4: CALCULAR MARGEM COM IMPOSTOS ---
    def _criar_painel_calculo_margem_com_impostos(self):
        painel = QFrame(); painel.setObjectName("painel")
        layout = QVBoxLayout(painel); layout.setContentsMargins(20, 20, 20, 20)
        entradas_layout = QGridLayout()
        labels = ["Preço Líquido (R$):", "% IPI:", "% Frete:", "% ST:", "% Crédito ICMS:", "% PIS:", "% COFINS:", "Preço de Venda (R$):"]
        self.entries_rev_impostos, ordered_widgets = self._criar_campos_entrada(labels, entradas_layout)
        layout.addLayout(entradas_layout)
        botoes_layout = QHBoxLayout()
        self.btn_calcular_rev_impostos = QPushButton("Calcular Margens com Impostos")
        btn_limpar_rev_impostos = QPushButton("Limpar"); btn_limpar_rev_impostos.setObjectName("btn_limpar")
        btn_copiar = QPushButton("Copiar"); btn_colar = QPushButton("Colar")
        botoes_layout.addWidget(self.btn_calcular_rev_impostos); botoes_layout.addStretch()
        botoes_layout.addWidget(btn_copiar); botoes_layout.addWidget(btn_colar); botoes_layout.addWidget(btn_limpar_rev_impostos)
        layout.addLayout(botoes_layout)
        self.custo_label_rev_impostos = QLabel("Custo Total (c/ Créditos): R$ 0,00"); self.custo_label_rev_impostos.setObjectName("resultado_label_custo")
        self.markup_label_rev_impostos = QLabel("Markup Percentual: 0.00%"); self.markup_label_rev_impostos.setObjectName("markup_percent_label")
        self.margem_label_rev_impostos = QLabel("% Margem Contrib.: 0.00%"); self.margem_label_rev_impostos.setObjectName("margem_resultado_label")
        layout.addWidget(self.custo_label_rev_impostos); layout.addWidget(self.markup_label_rev_impostos); layout.addWidget(self.margem_label_rev_impostos)
        layout.addStretch()
        self.btn_calcular_rev_impostos.clicked.connect(self._calcular_margem_com_impostos)
        btn_limpar_rev_impostos.clicked.connect(self._limpar_campos_rev_impostos)
        btn_copiar.clicked.connect(lambda: self._copiar_dados(self.entries_rev_impostos))
        btn_colar.clicked.connect(lambda: self._colar_dados(self.entries_rev_impostos))
        self._conectar_enter(ordered_widgets, self.btn_calcular_rev_impostos)
        return painel

    # --- ABA 5: CALCULAR COM CUSTO MÉDIO ---
    def _criar_painel_custo_medio(self):
        painel = QFrame(); painel.setObjectName("painel")
        layout = QVBoxLayout(painel); layout.setContentsMargins(20, 20, 20, 20)
        entradas_layout = QGridLayout()
        labels = ["Custo Médio (R$):"]
        self.entries_custo_medio, ordered_widgets = self._criar_campos_entrada(labels, entradas_layout)
        layout.addLayout(entradas_layout)
        botoes_layout = QHBoxLayout()
        self.btn_simular_custo_medio = QPushButton("Simular Preços por Custo Médio")
        btn_limpar_custo_medio = QPushButton("Limpar"); btn_limpar_custo_medio.setObjectName("btn_limpar")
        btn_copiar = QPushButton("Copiar"); btn_colar = QPushButton("Colar")
        botoes_layout.addWidget(self.btn_simular_custo_medio); botoes_layout.addStretch()
        botoes_layout.addWidget(btn_copiar); botoes_layout.addWidget(btn_colar); botoes_layout.addWidget(btn_limpar_custo_medio)
        layout.addLayout(botoes_layout)
        scroll_area = QScrollArea(); scroll_area.setWidgetResizable(True)
        scroll_content = QWidget(); scroll_content.setObjectName("simulador_resultados")
        self.results_layout_custo_medio = QGridLayout(scroll_content); self.results_layout_custo_medio.setAlignment(Qt.AlignTop)
        scroll_area.setWidget(scroll_content)
        layout.addWidget(scroll_area)
        self.btn_simular_custo_medio.clicked.connect(self._simular_precos_custo_medio)
        btn_limpar_custo_medio.clicked.connect(self._limpar_campos_custo_medio)
        btn_copiar.clicked.connect(lambda: self._copiar_dados(self.entries_custo_medio))
        btn_colar.clicked.connect(lambda: self._colar_dados(self.entries_custo_medio))
        self._conectar_enter(ordered_widgets, self.btn_simular_custo_medio)
        return painel

    # --- ABA 6: CALCULAR COM CUSTO MÉDIO E PIS/COFINS ---
    def _criar_painel_custo_medio_pis_cofins(self):
        painel = QFrame(); painel.setObjectName("painel")
        layout = QVBoxLayout(painel); layout.setContentsMargins(20, 20, 20, 20)
        entradas_layout = QGridLayout()
        labels = ["Custo Médio (R$):", "% PIS:", "% COFINS:"]
        self.entries_custo_medio_pc, ordered_widgets = self._criar_campos_entrada(labels, entradas_layout)
        layout.addLayout(entradas_layout)
        botoes_layout = QHBoxLayout()
        self.btn_simular_custo_medio_pc = QPushButton("Simular Preços por Custo Médio e Impostos")
        btn_limpar_custo_medio_pc = QPushButton("Limpar"); btn_limpar_custo_medio_pc.setObjectName("btn_limpar")
        btn_copiar = QPushButton("Copiar"); btn_colar = QPushButton("Colar")
        botoes_layout.addWidget(self.btn_simular_custo_medio_pc); botoes_layout.addStretch()
        botoes_layout.addWidget(btn_copiar); botoes_layout.addWidget(btn_colar); botoes_layout.addWidget(btn_limpar_custo_medio_pc)
        layout.addLayout(botoes_layout)
        scroll_area = QScrollArea(); scroll_area.setWidgetResizable(True)
        scroll_content = QWidget(); scroll_content.setObjectName("simulador_resultados")
        self.results_layout_custo_medio_pc = QGridLayout(scroll_content); self.results_layout_custo_medio_pc.setAlignment(Qt.AlignTop)
        scroll_area.setWidget(scroll_content)
        layout.addWidget(scroll_area)
        self.btn_simular_custo_medio_pc.clicked.connect(self._simular_precos_custo_medio_pc)
        btn_limpar_custo_medio_pc.clicked.connect(self._limpar_campos_custo_medio_pc)
        btn_copiar.clicked.connect(lambda: self._copiar_dados(self.entries_custo_medio_pc))
        btn_colar.clicked.connect(lambda: self._colar_dados(self.entries_custo_medio_pc))
        self._conectar_enter(ordered_widgets, self.btn_simular_custo_medio_pc)
        return painel
    
    # --- ABA 7: CALCULAR PRODUTOS QUÍMICOS ---
    def _criar_painel_quimicos(self):
        painel = QFrame(); painel.setObjectName("painel")
        layout = QVBoxLayout(painel); layout.setContentsMargins(20, 20, 20, 20)
        entradas_layout = QGridLayout()
        labels = ["Preço Líquido (R$):", "% IPI:", "% Frete:", "% MVA ST:", "% Crédito ICMS:", "% PIS:", "% COFINS:"]
        self.entries_quimicos, ordered_widgets = self._criar_campos_entrada(labels, entradas_layout)
        layout.addLayout(entradas_layout)
        botoes_layout = QHBoxLayout()
        self.btn_simular_quimicos = QPushButton("Simular Preços de Químicos")
        btn_limpar_quimicos = QPushButton("Limpar"); btn_limpar_quimicos.setObjectName("btn_limpar")
        btn_copiar = QPushButton("Copiar"); btn_colar = QPushButton("Colar")
        botoes_layout.addWidget(self.btn_simular_quimicos); botoes_layout.addStretch()
        botoes_layout.addWidget(btn_copiar); botoes_layout.addWidget(btn_colar); botoes_layout.addWidget(btn_limpar_quimicos)
        layout.addLayout(botoes_layout)
        self.custo_label_quimicos = QLabel("Custo Final: R$ 0,00"); self.custo_label_quimicos.setObjectName("resultado_label_custo")
        layout.addWidget(self.custo_label_quimicos)
        scroll_area = QScrollArea(); scroll_area.setWidgetResizable(True)
        scroll_content = QWidget(); scroll_content.setObjectName("simulador_resultados")
        self.results_layout_quimicos = QGridLayout(scroll_content); self.results_layout_quimicos.setAlignment(Qt.AlignTop)
        scroll_area.setWidget(scroll_content)
        layout.addWidget(scroll_area)
        self.btn_simular_quimicos.clicked.connect(self._simular_precos_quimicos)
        btn_limpar_quimicos.clicked.connect(self._limpar_campos_quimicos)
        btn_copiar.clicked.connect(lambda: self._copiar_dados(self.entries_quimicos))
        btn_colar.clicked.connect(lambda: self._colar_dados(self.entries_quimicos))
        self._conectar_enter(ordered_widgets, self.btn_simular_quimicos)
        return painel

    # --- FUNÇÕES DE LÓGICA E CÁLCULO (COM CORREÇÃO PARA .values()) ---
    def _simular_precos_por_margem(self):
        try:
            inputs = [self._parse_input(entry.text()) for entry in self.entries_margem.values()]
            preco_liquido, p_ipi, p_frete, p_st = inputs
            custo_total = self._calcular_custo_simples(preco_liquido, p_ipi, p_frete, p_st)
            if custo_total is None: return
            self.custo_label_margem.setText(f"Custo Total: {self.locale.toCurrencyString(custo_total)}")
            self._limpar_tabela_resultados(self.results_layout_margem)
            headers = ["% Margem", "Preço Venda", "% Markup"]
            for col, text in enumerate(headers):
                h1 = QLabel(text); h1.setObjectName("header_label"); self.results_layout_margem.addWidget(h1, 0, col)
                h2 = QLabel(text); h2.setObjectName("header_label"); self.results_layout_margem.addWidget(h2, 0, col + 4)
            sep = QFrame(); sep.setFrameShape(QFrame.VLine); sep.setFrameShadow(QFrame.Sunken); self.results_layout_margem.addWidget(sep, 0, 3, -1, 1)
            for i in range(21):
                row = i + 1
                bg_color = "#FFFFE0" if i % 2 == 0 else "#D3D3D3"
                style = f"font-weight: bold; background-color: {bg_color}; padding: 4px;"
                p_margem_esq = 15 + i
                if p_margem_esq <= 35:
                    f_esq = (100 - p_margem_esq - 5.18) / 100
                    if f_esq > 0:
                        pv_esq = custo_total / f_esq; m_esq = ((pv_esq / custo_total) - 1) * 100 if custo_total > 0 else 0
                        l1, l2, l3 = QLabel(f"{p_margem_esq:.2f}%"), QLabel(self.locale.toCurrencyString(pv_esq)), QLabel(f"{m_esq:.2f}%")
                        for l in (l1, l2, l3): l.setStyleSheet(style)
                        self.results_layout_margem.addWidget(l1, row, 0); self.results_layout_margem.addWidget(l2, row, 1); self.results_layout_margem.addWidget(l3, row, 2)
                p_margem_dir = 36 + i
                if p_margem_dir <= 50:
                    f_dir = (100 - p_margem_dir - 5.18) / 100
                    if f_dir > 0:
                        pv_dir = custo_total / f_dir; m_dir = ((pv_dir / custo_total) - 1) * 100 if custo_total > 0 else 0
                        l4, l5, l6 = QLabel(f"{p_margem_dir:.2f}%"), QLabel(self.locale.toCurrencyString(pv_dir)), QLabel(f"{m_dir:.2f}%")
                        for l in (l4, l5, l6): l.setStyleSheet(style)
                        self.results_layout_margem.addWidget(l4, row, 4); self.results_layout_margem.addWidget(l5, row, 5); self.results_layout_margem.addWidget(l6, row, 6)
        except (ValueError, ZeroDivisionError) as e: QMessageBox.critical(self, "Erro de Cálculo", str(e))

    def _calcular_margens_por_preco(self):
        try:
            inputs = [self._parse_input(entry.text()) for entry in self.entries_preco.values()]
            preco_liquido, p_ipi, p_frete, p_st, preco_venda = inputs
            custo_total = self._calcular_custo_simples(preco_liquido, p_ipi, p_frete, p_st)
            if custo_total is None: return
            if preco_venda <= 0: QMessageBox.warning(self, "Atenção", "O Preço de Venda final deve ser maior que zero."); return
            markup_percent = ((preco_venda / custo_total) - 1) * 100 if custo_total > 0 else 0
            margem_contrib = 100 - 5.18 - ((custo_total / preco_venda) * 100) if preco_venda > 0 else 0
            self.custo_label_preco.setText(f"Custo Total: {self.locale.toCurrencyString(custo_total)}")
            self.markup_label_preco.setText(f"Markup Percentual: {markup_percent:.2f}%")
            self.margem_resultado_label.setText(f"% Margem Contrib.: {margem_contrib:.2f}%")
        except (ValueError, ZeroDivisionError) as e: QMessageBox.critical(self, "Erro de Cálculo", str(e))

    def _simular_precos_com_impostos(self):
        try:
            inputs = [self._parse_input(entry.text()) for entry in self.entries_impostos.values()]
            preco_liq, ipi, frete, st, cred_icms, pis, cofins = inputs
            custo_final = self._calcular_custo_com_impostos(preco_liq, ipi, frete, st, cred_icms, pis, cofins)
            if custo_final is None: return
            self.custo_label_impostos.setText(f"Custo Total (c/ Créditos): {self.locale.toCurrencyString(custo_final)}")
            self._limpar_tabela_resultados(self.results_layout_impostos)
            headers = ["% Margem", "Preço Venda", "% Markup"]
            for col, text in enumerate(headers):
                h1 = QLabel(text); h1.setObjectName("header_label"); self.results_layout_impostos.addWidget(h1, 0, col)
                h2 = QLabel(text); h2.setObjectName("header_label"); self.results_layout_impostos.addWidget(h2, 0, col + 4)
            sep = QFrame(); sep.setFrameShape(QFrame.VLine); sep.setFrameShadow(QFrame.Sunken); self.results_layout_impostos.addWidget(sep, 0, 3, -1, 1)
            for i in range(21):
                row = i + 1
                bg_color = "#FFFFE0" if i % 2 == 0 else "#D3D3D3"
                style = f"font-weight: bold; background-color: {bg_color}; padding: 4px;"
                p_margem_esq = 15 + i
                if p_margem_esq <= 35:
                    fator = (100 - p_margem_esq - 5.18 - (pis * 0.8) - (cofins * 0.8)) / 100
                    if fator > 0:
                        pv = custo_final / fator; markup = ((pv / custo_final) - 1) * 100 if custo_final > 0 else 0
                        l1, l2, l3 = QLabel(f"{p_margem_esq:.2f}%"), QLabel(self.locale.toCurrencyString(pv)), QLabel(f"{markup:.2f}%")
                        for l in (l1, l2, l3): l.setStyleSheet(style)
                        self.results_layout_impostos.addWidget(l1, row, 0); self.results_layout_impostos.addWidget(l2, row, 1); self.results_layout_impostos.addWidget(l3, row, 2)
                p_margem_dir = 36 + i
                if p_margem_dir <= 50:
                    fator = (100 - p_margem_dir - 5.18 - (pis * 0.8) - (cofins * 0.8)) / 100
                    if fator > 0:
                        pv = custo_final / fator; markup = ((pv / custo_final) - 1) * 100 if custo_final > 0 else 0
                        l4, l5, l6 = QLabel(f"{p_margem_dir:.2f}%"), QLabel(self.locale.toCurrencyString(pv)), QLabel(f"{markup:.2f}%")
                        for l in (l4, l5, l6): l.setStyleSheet(style)
                        self.results_layout_impostos.addWidget(l4, row, 4); self.results_layout_impostos.addWidget(l5, row, 5); self.results_layout_impostos.addWidget(l6, row, 6)
        except (ValueError, ZeroDivisionError) as e: QMessageBox.critical(self, "Erro de Cálculo", str(e))

    def _calcular_margem_com_impostos(self):
        try:
            inputs = [self._parse_input(entry.text()) for entry in self.entries_rev_impostos.values()]
            preco_liq, ipi, frete, st, cred_icms, pis, cofins, preco_venda = inputs
            custo_final = self._calcular_custo_com_impostos(preco_liq, ipi, frete, st, cred_icms, pis, cofins)
            if custo_final is None: return
            if preco_venda <= 0: QMessageBox.warning(self, "Atenção", "O Preço de Venda final deve ser maior que zero."); return
            markup = ((preco_venda / custo_final) - 1) * 100 if custo_final > 0 else 0
            margem = 100 - 5.18 - (pis * 0.8) - (cofins * 0.8) - ((custo_final / preco_venda) * 100) if preco_venda > 0 else 0
            self.custo_label_rev_impostos.setText(f"Custo Total (c/ Créditos): {self.locale.toCurrencyString(custo_final)}")
            self.markup_label_rev_impostos.setText(f"Markup Percentual: {markup:.2f}%")
            self.margem_label_rev_impostos.setText(f"% Margem Contrib.: {margem:.2f}%")
        except (ValueError, ZeroDivisionError) as e: QMessageBox.critical(self, "Erro de Cálculo", str(e))

    def _simular_precos_custo_medio(self):
        try:
            custo_total = self._parse_input(self.entries_custo_medio["Custo Médio (R$):"].text())
            if custo_total <= 0: QMessageBox.warning(self, "Atenção", "O Custo Médio deve ser maior que zero."); return
            self._limpar_tabela_resultados(self.results_layout_custo_medio)
            headers = ["% Margem", "Preço Venda", "% Markup"]
            for col, text in enumerate(headers):
                h1=QLabel(text);h1.setObjectName("header_label");self.results_layout_custo_medio.addWidget(h1,0,col)
                h2=QLabel(text);h2.setObjectName("header_label");self.results_layout_custo_medio.addWidget(h2,0,col+4)
            sep=QFrame();sep.setFrameShape(QFrame.VLine);sep.setFrameShadow(QFrame.Sunken);self.results_layout_custo_medio.addWidget(sep,0,3,-1,1)
            for i in range(21):
                row = i + 1
                bg_color = "#FFFFE0" if i % 2 == 0 else "#D3D3D3"
                style = f"font-weight: bold; background-color: {bg_color}; padding: 4px;"
                p_margem_esq = 15 + i
                if p_margem_esq <= 35:
                    f_esq = (100 - p_margem_esq - 5.18) / 100
                    if f_esq > 0:
                        pv_esq = custo_total / f_esq; m_esq = ((pv_esq / custo_total) - 1) * 100 if custo_total > 0 else 0
                        l1, l2, l3 = QLabel(f"{p_margem_esq:.2f}%"), QLabel(self.locale.toCurrencyString(pv_esq)), QLabel(f"{m_esq:.2f}%")
                        for l in (l1, l2, l3): l.setStyleSheet(style)
                        self.results_layout_custo_medio.addWidget(l1,row,0);self.results_layout_custo_medio.addWidget(l2,row,1);self.results_layout_custo_medio.addWidget(l3,row,2)
                p_margem_dir = 36 + i
                if p_margem_dir <= 50:
                    f_dir = (100 - p_margem_dir - 5.18) / 100
                    if f_dir > 0:
                        pv_dir = custo_total / f_dir; m_dir = ((pv_dir / custo_total) - 1) * 100 if custo_total > 0 else 0
                        l4, l5, l6 = QLabel(f"{p_margem_dir:.2f}%"), QLabel(self.locale.toCurrencyString(pv_dir)), QLabel(f"{m_dir:.2f}%")
                        for l in (l4, l5, l6): l.setStyleSheet(style)
                        self.results_layout_custo_medio.addWidget(l4,row,4);self.results_layout_custo_medio.addWidget(l5,row,5);self.results_layout_custo_medio.addWidget(l6,row,6)
        except (ValueError, ZeroDivisionError) as e: QMessageBox.critical(self, "Erro de Cálculo", str(e))

    def _simular_precos_custo_medio_pc(self):
        try:
            inputs = [self._parse_input(entry.text()) for entry in self.entries_custo_medio_pc.values()]
            custo_total, pis, cofins = inputs
            if custo_total <= 0: QMessageBox.warning(self, "Atenção", "O Custo Médio deve ser maior que zero."); return
            self._limpar_tabela_resultados(self.results_layout_custo_medio_pc)
            headers = ["% Margem", "Preço Venda", "% Markup"]
            for col, text in enumerate(headers):
                h1=QLabel(text);h1.setObjectName("header_label");self.results_layout_custo_medio_pc.addWidget(h1,0,col)
                h2=QLabel(text);h2.setObjectName("header_label");self.results_layout_custo_medio_pc.addWidget(h2,0,col+4)
            sep=QFrame();sep.setFrameShape(QFrame.VLine);sep.setFrameShadow(QFrame.Sunken);self.results_layout_custo_medio_pc.addWidget(sep,0,3,-1,1)
            for i in range(21):
                row = i + 1
                bg_color = "#FFFFE0" if i % 2 == 0 else "#D3D3D3"
                style = f"font-weight: bold; background-color: {bg_color}; padding: 4px;"
                p_margem_esq = 15 + i
                if p_margem_esq <= 35:
                    fator = (100 - p_margem_esq - 5.18 - (pis * 0.8) - (cofins * 0.8)) / 100
                    if fator > 0:
                        pv=custo_total/fator; markup=((pv/custo_total)-1)*100 if custo_total>0 else 0
                        l1, l2, l3 = QLabel(f"{p_margem_esq:.2f}%"), QLabel(self.locale.toCurrencyString(pv)), QLabel(f"{markup:.2f}%")
                        for l in (l1, l2, l3): l.setStyleSheet(style)
                        self.results_layout_custo_medio_pc.addWidget(l1,row,0);self.results_layout_custo_medio_pc.addWidget(l2,row,1);self.results_layout_custo_medio_pc.addWidget(l3,row,2)
                p_margem_dir = 36 + i
                if p_margem_dir <= 50:
                    fator = (100 - p_margem_dir - 5.18 - (pis * 0.8) - (cofins * 0.8)) / 100
                    if fator > 0:
                        pv=custo_total/fator; markup=((pv/custo_total)-1)*100 if custo_total>0 else 0
                        l4, l5, l6 = QLabel(f"{p_margem_dir:.2f}%"), QLabel(self.locale.toCurrencyString(pv)), QLabel(f"{markup:.2f}%")
                        for l in (l4, l5, l6): l.setStyleSheet(style)
                        self.results_layout_custo_medio_pc.addWidget(l4,row,4);self.results_layout_custo_medio_pc.addWidget(l5,row,5);self.results_layout_custo_medio_pc.addWidget(l6,row,6)
        except (ValueError, ZeroDivisionError) as e: QMessageBox.critical(self, "Erro de Cálculo", str(e))

    def _simular_precos_quimicos(self):
        try:
            inputs = [self._parse_input(entry.text()) for entry in self.entries_quimicos.values()]
            preco_liq, p_ipi, p_frete, p_mva_st, p_cred_icms, p_pis, p_cofins = inputs

            if preco_liq <= 0:
                QMessageBox.warning(self, "Atenção", "O Preço Líquido deve ser maior que zero.")
                return
            
            valor_ipi = preco_liq * (p_ipi / 100)
            valor_frete = preco_liq * (p_frete / 100)
            valor_credito_icms = preco_liq * (p_cred_icms / 100)
            
            base_pis_cofins = preco_liq - valor_credito_icms
            valor_pis = base_pis_cofins * (p_pis / 100)
            valor_cofins = base_pis_cofins * (p_cofins / 100)
            
            base_mva = preco_liq + valor_ipi + valor_frete
            icms_destacado_st = (base_mva * (1 + p_mva_st / 100)) * 0.20
            valor_mva_st = icms_destacado_st - valor_credito_icms
            if valor_mva_st < 0: valor_mva_st = 0

            custo_final = (preco_liq + valor_ipi + valor_frete + valor_mva_st) - (valor_pis + valor_cofins)

            self.custo_label_quimicos.setText(f"Custo Final: {self.locale.toCurrencyString(custo_final)}")
            self._limpar_tabela_resultados(self.results_layout_quimicos)

            headers = ["% Margem", "Preço Venda", "% Markup"]
            for col, text in enumerate(headers):
                h1 = QLabel(text); h1.setObjectName("header_label"); self.results_layout_quimicos.addWidget(h1, 0, col)
                h2 = QLabel(text); h2.setObjectName("header_label"); self.results_layout_quimicos.addWidget(h2, 0, col + 4)
            sep = QFrame(); sep.setFrameShape(QFrame.VLine); sep.setFrameShadow(QFrame.Sunken); self.results_layout_quimicos.addWidget(sep, 0, 3, -1, 1)

            for i in range(21):
                row = i + 1
                bg_color = "#FFFFE0" if i % 2 == 0 else "#D3D3D3"
                style = f"font-weight: bold; background-color: {bg_color}; padding: 4px;"
                
                p_margem_esq = 15 + i
                if p_margem_esq <= 35:
                    fator = (100 - p_margem_esq - 5.18 - (p_pis * 0.8) - (p_cofins * 0.8)) / 100
                    if fator > 0:
                        pv = custo_final / fator; markup = ((pv / custo_final) - 1) * 100 if custo_final > 0 else 0
                        l1, l2, l3 = QLabel(f"{p_margem_esq:.2f}%"), QLabel(self.locale.toCurrencyString(pv)), QLabel(f"{markup:.2f}%")
                        for l in (l1, l2, l3): l.setStyleSheet(style)
                        self.results_layout_quimicos.addWidget(l1, row, 0); self.results_layout_quimicos.addWidget(l2, row, 1); self.results_layout_quimicos.addWidget(l3, row, 2)
                
                p_margem_dir = 36 + i
                if p_margem_dir <= 50:
                    fator = (100 - p_margem_dir - 5.18 - (p_pis * 0.8) - (p_cofins * 0.8)) / 100
                    if fator > 0:
                        pv = custo_final / fator; markup = ((pv / custo_final) - 1) * 100 if custo_final > 0 else 0
                        l4, l5, l6 = QLabel(f"{p_margem_dir:.2f}%"), QLabel(self.locale.toCurrencyString(pv)), QLabel(f"{markup:.2f}%")
                        for l in (l4, l5, l6): l.setStyleSheet(style)
                        self.results_layout_quimicos.addWidget(l4, row, 4); self.results_layout_quimicos.addWidget(l5, row, 5); self.results_layout_quimicos.addWidget(l6, row, 6)
        except (ValueError, ZeroDivisionError) as e:
            QMessageBox.critical(self, "Erro de Cálculo", str(e))

    # --- FUNÇÕES AUXILIARES ---
    def _limpar_tabela_resultados(self, layout):
        while layout.count():
            child = layout.takeAt(0)
            if child.widget(): child.widget().deleteLater()

    def _calcular_custo_simples(self, preco_liquido, p_ipi, p_frete, p_st):
        if preco_liquido <= 0: QMessageBox.warning(self, "Atenção", "O Preço Líquido deve ser maior que zero."); return None
        preco_com_ipi = preco_liquido * (1 + p_ipi / 100)
        preco_com_frete = preco_com_ipi * (1 + p_frete / 100)
        return preco_com_frete * (1 + p_st / 100)
    
    def _calcular_custo_com_impostos(self, preco_liq, ipi, frete, st, cred_icms, pis, cofins):
        custo_bruto = self._calcular_custo_simples(preco_liq, ipi, frete, st)
        if custo_bruto is None: return None
        base_pis_cofins = preco_liq * (1 + frete / 100)
        base_com_cred_icms = base_pis_cofins * (1 - cred_icms / 100)
        custo_final = custo_bruto - (base_com_cred_icms * (pis / 100)) - (base_com_cred_icms * (cofins / 100))
        return custo_final

    def _limpar_campos_margem(self):
        for entry in self.entries_margem.values(): entry.clear()
        self.custo_label_margem.setText("Custo Total: R$ 0,00"); self._limpar_tabela_resultados(self.results_layout_margem)
    
    def _limpar_campos_preco(self):
        for entry in self.entries_preco.values(): entry.clear()
        self.custo_label_preco.setText("Custo Total: R$ 0,00"); self.markup_label_preco.setText("Markup Percentual: 0.00%"); self.margem_resultado_label.setText("% Margem Contrib.: 0.00%")

    def _limpar_campos_impostos(self):
        for entry in self.entries_impostos.values(): entry.clear()
        self.custo_label_impostos.setText("Custo Total (c/ Créditos): R$ 0,00"); self._limpar_tabela_resultados(self.results_layout_impostos)

    def _limpar_campos_rev_impostos(self):
        for entry in self.entries_rev_impostos.values(): entry.clear()
        self.custo_label_rev_impostos.setText("Custo Total (c/ Créditos): R$ 0,00")
        self.markup_label_rev_impostos.setText("Markup Percentual: 0.00%")
        self.margem_label_rev_impostos.setText("% Margem Contrib.: 0.00%")

    def _limpar_campos_custo_medio(self):
        for entry in self.entries_custo_medio.values(): entry.clear()
        self._limpar_tabela_resultados(self.results_layout_custo_medio)
    
    def _limpar_campos_custo_medio_pc(self):
        for entry in self.entries_custo_medio_pc.values(): entry.clear()
        self._limpar_tabela_resultados(self.results_layout_custo_medio_pc)
    
    def _limpar_campos_quimicos(self):
        for entry in self.entries_quimicos.values(): entry.clear()
        self.custo_label_quimicos.setText("Custo Final: R$ 0,00")
        self._limpar_tabela_resultados(self.results_layout_quimicos)
        
    def _criar_campos_entrada(self, labels, layout):
        entries_dict = {}
        ordered_widgets = []
        for i, text in enumerate(labels):
            label = QLabel(text); entry = QLineEdit()
            layout.addWidget(label, i, 0); layout.addWidget(entry, i, 1)
            entries_dict[text] = entry
            ordered_widgets.append(entry)
        return entries_dict, ordered_widgets

    def _conectar_enter(self, ordered_entries, final_button):
        for i, entry in enumerate(ordered_entries):
            is_last = (i == len(ordered_entries) - 1)
            next_target = final_button.click if is_last else ordered_entries[i+1].setFocus
            entry.returnPressed.connect(next_target)

    def _parse_input(self, text):
        return float(text.replace(',', '.')) if text else 0.0

    def _copiar_dados(self, entries_dict):
        self.clipboard_data.clear()
        for label, widget in entries_dict.items():
            self.clipboard_data[label] = widget.text()
        QMessageBox.information(self, "Copiado", "Os dados foram copiados para a área de transferência do programa.")

    def _colar_dados(self, entries_dict):
        if not self.clipboard_data:
            QMessageBox.warning(self, "Atenção", "Nenhum dado para colar. Use o botão 'Copiar' primeiro.")
            return
        for label, widget in entries_dict.items():
            if label in self.clipboard_data:
                widget.setText(self.clipboard_data[label])

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = CalculadoraPrincipal()
    window.show()
    sys.exit(app.exec())

    ### Última versão 30 10 2025 melhorada e com inclusão de cálculo de químicos (ICMS não considerado na base de pis e cofins)