"""
HELLO WORD - Animação de Letras Dançantes
Assinatura: HTR-2026-V1.1
Última atualização: 30/12/2026 11:20

Histórico de Melhorias:
HTR-2026-V1.0 | 30/12/2026 11:17 | Versao inicial com animacao de 5s, dropdown de estilo, botao Ajuda e rodape HTR
HTR-2026-V1.1 | 30/12/2026 11:20 | Reenvio integral do codigo para corrigir corte na linha 247 (SyntaxError)
"""

import math
import os
import sys
import time
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk

APP_VERSION = "HTR-2026-V1.1"
APP_UPDATED = "30/12/2026 11:20"
TEXTO_PADRAO = "HELLO WORD"
DURACAO_SEGUNDOS = 5.0


def obter_caminho_recurso(caminho_relativo: str) -> str:
    """Resolve caminhos de forma compatível com PyInstaller (.exe)."""
    try:
        base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        return os.path.join(base_path, caminho_relativo)
    except Exception:
        return caminho_relativo


class HelloWordApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("Teste HELLO WORD - Letras Dançantes")
        self._configurar_janela_compacta()

        self.animando = False
        self.after_id = None
        self.inicio_animacao = 0.0
        self.letras_ids: list[int] = []
        self.posicoes_base: list[tuple[float, float]] = []
        self.cores_letras = [
            "#38BDF8", "#818CF8", "#A78BFA", "#F472B6", "#FB7185",
            "#FBBF24", "#34D399", "#2DD4BF", "#60A5FA", "#F97316",
        ]

        self._montar_interface()
        self.after(200, self._desenhar_letras_estaticas)
        self.canvas.bind("<Configure>", self._ao_redimensionar_canvas)

    def _configurar_janela_compacta(self) -> None:
        """Inicia com até 1/4 da tela do Windows, centralizada e redimensionável."""
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()

        largura = min(screen_w // 2, 540)
        altura = min(screen_h // 2, 420)
        pos_x = max((screen_w - largura) // 2, 0)
        pos_y = max((screen_h - altura) // 2, 0)

        self.geometry(f"{largura}x{altura}+{pos_x}+{pos_y}")
        self.minsize(420, 320)
        self.resizable(True, True)

    def _montar_interface(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Topo
        frame_topo = ctk.CTkFrame(self, fg_color="transparent")
        frame_topo.grid(row=0, column=0, padx=14, pady=(12, 6), sticky="ew")
        frame_topo.grid_columnconfigure(0, weight=1)

        lbl_titulo = ctk.CTkLabel(
            frame_topo,
            text="HELLO WORD • Animação 5s",
            font=ctk.CTkFont(size=18, weight="bold"),
        )
        lbl_titulo.grid(row=0, column=0, sticky="w")

        btn_ajuda = ctk.CTkButton(
            frame_topo,
            text="Ajuda / ?",
            width=92,
            height=30,
            fg_color="#3B82F6",
            hover_color="#2563EB",
            command=self._abrir_ajuda,
        )
        btn_ajuda.grid(row=0, column=1, sticky="e")

        # Área central
        frame_canvas = ctk.CTkFrame(self, corner_radius=12, fg_color="#0F172A")
        frame_canvas.grid(row=1, column=0, padx=14, pady=6, sticky="nsew")
        frame_canvas.grid_columnconfigure(0, weight=1)
        frame_canvas.grid_rowconfigure(0, weight=1)

        self.canvas = tk.Canvas(
            frame_canvas,
            bg="#0F172A",
            highlightthickness=0,
            bd=0,
        )
        self.canvas.grid(row=0, column=0, padx=8, pady=8, sticky="nsew")

        # Status e progresso
        self.lbl_status = ctk.CTkLabel(
            self,
            text="Pronto para iniciar a dança das letras (5 segundos).",
            font=ctk.CTkFont(size=12),
            text_color="#CBD5E1",
        )
        self.lbl_status.grid(row=2, column=0, padx=14, pady=(2, 2), sticky="w")

        self.progresso = ctk.CTkProgressBar(self, height=10)
        self.progresso.grid(row=3, column=0, padx=14, pady=(0, 8), sticky="ew")
        self.progresso.set(0.0)

        # Controles
        frame_controles = ctk.CTkFrame(self, fg_color="transparent")
        frame_controles.grid(row=4, column=0, padx=14, pady=(0, 8), sticky="ew")
        frame_controles.grid_columnconfigure(0, weight=1)

        self.menu_estilo = ctk.CTkOptionMenu(
            frame_controles,
            values=["Onda", "Quique", "Espiral"],
            width=120,
            fg_color="#334155",
            button_color="#475569",
            button_hover_color="#64748B",
        )
        self.menu_estilo.set("Onda")
        self.menu_estilo.grid(row=0, column=0, sticky="w", padx=(0, 8))

        self.btn_iniciar = ctk.CTkButton(
            frame_controles,
            text="Dançar (5s)",
            fg_color="#10B981",
            hover_color="#059669",
            width=120,
            command=self.iniciar_animacao,
        )
        self.btn_iniciar.grid(row=0, column=1, padx=(0, 8))

        self.btn_resetar = ctk.CTkButton(
            frame_controles,
            text="Resetar",
            fg_color="#EF4444",
            hover_color="#DC2626",
            width=90,
            command=self.resetar_animacao,
        )
        self.btn_resetar.grid(row=0, column=2)

        # Rodapé obrigatório HTR
        frame_rodape = ctk.CTkFrame(self, fg_color="#1E293B", corner_radius=6)
        frame_rodape.grid(row=5, column=0, padx=14, pady=(0, 10), sticky="ew")

        lbl_rodape = ctk.CTkLabel(
            frame_rodape,
            text=f"{APP_VERSION}  |  Última atualização: {APP_UPDATED}",
            font=ctk.CTkFont(size=11),
            text_color="#94A3B8",
        )
        lbl_rodape.pack(pady=4)

    def _calcular_posicoes_base(self) -> list[tuple[float, float]]:
        largura = max(self.canvas.winfo_width(), 360)
        altura = max(self.canvas.winfo_height(), 180)
        centro_x = largura / 2
        centro_y = altura / 2

        total = len(TEXTO_PADRAO)
        espacamento = min(38, max(22, largura / (total + 3)))
        inicio_x = centro_x - ((total - 1) * espacamento) / 2

        return [(inicio_x + i * espacamento, centro_y) for i in range(total)]

    def _desenhar_letras_estaticas(self) -> None:
        try:
            self.canvas.delete("all")
            self.letras_ids.clear()
            self.posicoes_base = self._calcular_posicoes_base()

            tamanho_fonte = max(20, min(36, int(self.canvas.winfo_width() / 15)))
            fonte = ("Segoe UI", tamanho_fonte, "bold")

            for i, char in enumerate(TEXTO_PADRAO):
                x, y = self.posicoes_base[i]
                cor = self.cores_letras[i % len(self.cores_letras)]
                item_id = self.canvas.create_text(x, y, text=char, fill=cor, font=fonte)
                self.letras_ids.append(item_id)
        except Exception as erro:
            self.lbl_status.configure(text="Erro ao desenhar letras na tela.")
            messagebox.showerror("Erro de Interface", f"Não foi possível renderizar o texto.\nDetalhe: {erro}")

    def _ao_redimensionar_canvas(self, _event=None) -> None:
        if not self.animando:
            self._desenhar_letras_estaticas()

    def iniciar_animacao(self) -> None:
        try:
            if self.animando:
                return

            if not self.letras_ids:
                self._desenhar_letras_estaticas()

            self.animando = True
            self.inicio_animacao = time.monotonic()
            self.btn_iniciar.configure(state="disabled")
            self.lbl_status.configure(text="Dançando... as letras retornarão em 5,0s.")
            self._atualizar_frame()
        except Exception as erro:
            self.animando = False
            self.btn_iniciar.configure(state="normal")
            messagebox.showerror("Erro", f"Falha ao iniciar a animação.\nDetalhe: {erro}")

    def _atualizar_frame(self) -> None:
        if not self.animando:
            return

        try:
            decorrido = time.monotonic() - self.inicio_animacao
            if decorrido >= DURACAO_SEGUNDOS:
                self._finalizar_animacao()
                return

            progresso = min(decorrido / DURACAO_SEGUNDOS, 1.0)
            restante = max(0.0, DURACAO_SEGUNDOS - decorrido)
            self.progresso.set(progresso)
            self.lbl_status.configure(text=f"Dançando ({self.menu_estilo.get()})... faltam {restante:.1f}s")

            fator_retorno = math.sin(math.pi * progresso)
            estilo = self.menu_estilo.get()

            for i, item_id in enumerate(self.letras_ids):
                base_x, base_y = self.posicoes_base[i]
                fase = decorrido * 7.0 + i * 0.65

                if estilo == "Quique":
                    dx = math.sin(fase * 0.6) * 14 * fator_retorno
                    dy = -abs(math.sin(fase)) * 55 * fator_retorno
                elif estilo == "Espiral":
                    dx = math.cos(fase) * 32 * fator_retorno
                    dy = math.sin(fase) * 42 * fator_retorno
                else:
                    dx = math.sin(fase * 0.5) * 12 * fator_retorno
                    dy = math.sin(fase) * 44 * fator_retorno

                self.canvas.coords(item_id, base_x + dx, base_y + dy)

            self.after_id = self.after(16, self._atualizar_frame)
        except Exception:
            self.resetar_animacao()
            self.lbl_status.configure(text="Animação interrompida com segurança.")

    def _finalizar_animacao(self) -> None:
        self.animando = False
        if self.after_id is not None:
            self.after_cancel(self.after_id)
            self.after_id = None

        self.posicoes_base = self._calcular_posicoes_base()
        for i, item_id in enumerate(self.letras_ids):
            x, y = self.posicoes_base[i]
            self.canvas.coords(item_id, x, y)

        self.progresso.set(1.0)
        self.btn_iniciar.configure(state="normal")
        self.lbl_status.configure(text="Finalizado! Todas as letras voltaram ao lugar.")

    def resetar_animacao(self) -> None:
        self.animando = False
        if self.after_id is not None:
            self.after_cancel(self.after_id)
            self.after_id = None

        self.progresso.set(0.0)
        self.btn_iniciar.configure(state="normal")
        self._desenhar_letras_estaticas()
        self.lbl_status.configure(text="Pronto para iniciar a dança das letras (5 segundos).")

    def _abrir_ajuda(self) -> None:
        popup = ctk.CTkToplevel(self)
        popup.title("Ajuda / Como Usar")
        popup.geometry("380x260")
        popup.resizable(False, False)
        popup.grab_set()

        texto_ajuda = (
            "MANUAL RÁPIDO — HELLO WORD\n\n"
            "1. Escolha o estilo da dança no menu suspenso\n"
            "   (Onda, Quique ou Espiral).\n\n"
            "2. Clique em 'Dançar (5s)' para iniciar a animação.\n"
            "   As letras vão dançar e voltar automaticamente\n"
            "   ao centro quando o tempo acabar.\n\n"
            "3. Clique em 'Resetar' a qualquer momento para\n"
            "   interromper e reposicionar as letras.\n\n"
            "4. Você pode redimensionar a janela livremente."
        )

        lbl = ctk.CTkLabel(
            popup,
            text=texto_ajuda,
            justify="left",
            font=ctk.CTkFont(size=12),
        )
        lbl.pack(padx=20, pady=(20, 14), anchor="w")

        btn_fechar = ctk.CTkButton(popup, text="Fechar", width=100, command=popup.destroy)
        btn_fechar.pack(pady=(0, 16))


if __name__ == "__main__":
    try:
        app = HelloWordApp()
        app.mainloop()
    except Exception as exc:
        print(f"Erro inesperado ao iniciar o aplicativo: {exc}")