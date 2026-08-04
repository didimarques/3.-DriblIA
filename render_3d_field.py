"""
Ponto de Entrada Principal (Main) da Aplicação Digital Twin Football 3D.
Utiliza Arquitetura MVC (Model - View - Controller).
"""

from models.match_model import MatchModel
from views.field_view import Field3DView
from controllers.field_controller import FieldController


def main():
    print("=" * 60)
    print("DIGITAL TWIN FOOTBALL - CONFIGURAÇÃO DA PARTIDA 3D (MVC)")
    print("=" * 60)

    # Indicação dos Nomes dos Times
    team_a = input("Digite o nome do Time 1 (Mandante) [Padrão: Brasil]: ").strip() or "Brasil"
    team_b = input("Digite o nome do Time 2 (Visitante) [Padrão: Argentina]: ").strip() or "Argentina"

    # Inicialização das Camadas MVC
    match_model = MatchModel(team_a_name=team_a, team_b_name=team_b)
    field_view = Field3DView(window_title=f"Digital Twin Football 3D - {team_a} vs {team_b}")
    field_controller = FieldController(model=match_model, view=field_view)

    # Iniciar Aplicação
    field_controller.start()


if __name__ == "__main__":
    main()
        dx = px + radius * np.cos(ang_d)
        dy = py + radius * np.sin(ang_d)
        self.btn_delete_pos = (dx, dy)

        btn_delete_disc = pv.Disc(center=(dx, dy, 0.06), inner=0, outer=0.9)
        self.plotter.add_mesh(btn_delete_disc, color="#FF1744", ambient=0.9, specular=0.5, name="Menu_Btn_Delete")

        # 4. Rótulos flutuantes dos Botões
        labels = ["Movimentar", "Excluir"]
        label_points = [[mx, my, 0.6], [dx, dy, 0.6]]
        self.plotter.add_point_labels(
            label_points,
            labels,
            font_size=12,
            text_color="white",
            shape="rounded_rect",
            shape_color="#0F172A",
            shape_opacity=0.9,
            name="Menu_Labels"
        )

    def update_ui_text(self):
        """Atualiza o painel textual de instruções na tela 3D."""
        active_team_name = self.team_a_name if self.selected_team == "TeamA" else self.team_b_name
        
        if self.selected_player_id in self.players[self.selected_team]:
            current_pos = self.players[self.selected_team][self.selected_player_id]
            pos_str = f"X = {current_pos['x']:.2f} m | Y = {current_pos['y']:.2f} m"
            player_str = f"SELECIONADO: {active_team_name} - Camisa #{self.selected_player_id}"
        else:
            pos_str = "Nenhum pino selecionado"
            player_str = f"TIME ATIVO: {active_team_name}"

        mode_str = " [MODO ATIVO: MOVIMENTAR EM QUALQUER DIREÇÃO]" if self.active_mode == "MOVE" else ""

        info_text = (
            f"=== DIGITAL TWIN FOOTBALL 3D ===\n"
            f"Partida: {self.team_a_name} (Amarelo) vs {self.team_b_name} (Azul)\n"
            f"----------------------------------------\n"
            f"{player_str}{mode_str}\n"
            f"Posição 3D : {pos_str}\n"
            f"----------------------------------------\n"
            f"[ CONTROLES INTERATIVOS ]\n"
            f"* Clique e ARRASTE qualquer pino com o mouse para movê-lo em tempo real.\n"
            f"* Arco de Opções em volta do pino selecionado:\n"
            f"   - [Movimentar] : Clique ou arraste em qualquer direção.\n"
            f"   - [Excluir]    : Remove o pino selecionado.\n"
            f"* Tecla 'N' : Próximo Jogador | Tecla 'T' : Alternar Time\n"
            f"* Teclas '1'-'9': Seleção Direta por Camisa"
        )

        self.plotter.add_text(
            info_text,
            position="upper_left",
            font_size=10,
            color="white",
            name="HUD_Text"
        )

    def on_field_click(self, point):
        """Callback acionado ao clicar em qualquer ponto da cena 3D."""
        x, y, _ = point

        # Validar se o clique foi dentro das margens do campo
        if not (-5.0 <= x <= FIELD_LENGTH + 5.0 and -5.0 <= y <= FIELD_WIDTH + 5.0):
            return

        # 1. Verificar clique no botão "Movimentar" do menu
        if self.btn_move_pos is not None:
            dist_m = np.hypot(x - self.btn_move_pos[0], y - self.btn_move_pos[1])
            if dist_m <= 1.5:
                self.active_mode = "MOVE"
                self.render_players()
                return

        # 2. Verificar clique no botão "Excluir" do menu
        if self.btn_delete_pos is not None:
            dist_d = np.hypot(x - self.btn_delete_pos[0], y - self.btn_delete_pos[1])
            if dist_d <= 1.5:
                if self.selected_player_id in self.players[self.selected_team]:
                    del self.players[self.selected_team][self.selected_player_id]
                self.selected_player_id = None
                self.menu_active = False
                self.active_mode = None
                self.render_players()
                return

        # 3. Verificar clique em outro jogador existente
        clicked_player = self._find_nearest_player(x, y)
        if clicked_player:
            self.selected_team, self.selected_player_id = clicked_player
            self.menu_active = True
            self.active_mode = None
            self.render_players()
            return

        # 4. Se o modo "MOVE" estiver ativo ou o pino estiver selecionado e clicou no campo
        if self.selected_player_id is not None and self.selected_player_id in self.players[self.selected_team]:
            x_clamped = max(0.0, min(FIELD_LENGTH, x))
            y_clamped = max(0.0, min(FIELD_WIDTH, y))

            self.players[self.selected_team][self.selected_player_id]["x"] = x_clamped
            self.players[self.selected_team][self.selected_player_id]["y"] = y_clamped
            self.active_mode = None
            self.menu_active = True
            self.render_players()

    def _find_nearest_player(self, x, y, threshold=2.0):
        """Verifica se o ponto clicado está perto de um jogador existente."""
        for team_key in ["TeamA", "TeamB"]:
            for pid, pos in self.players[team_key].items():
                dist = np.hypot(pos["x"] - x, pos["y"] - y)
                if dist <= threshold:
                    return team_key, pid
        return None

    def screen_to_field_coords(self, screen_x, screen_y):
        """Converte coordenadas 2D de tela (pixel) do mouse para coordenadas (X, Y) do plano 3D do campo (Z=0)."""
        renderer = self.plotter.renderer
        renderer.SetDisplayPoint(screen_x, screen_y, 0)
        renderer.DisplayToWorld()
        world_pt1 = np.array(renderer.GetWorldPoint()[:3])

        renderer.SetDisplayPoint(screen_x, screen_y, 1)
        renderer.DisplayToWorld()
        world_pt2 = np.array(renderer.GetWorldPoint()[:3])

        ray = world_pt2 - world_pt1
        if abs(ray[2]) < 1e-6:
            return None

        t = -world_pt1[2] / ray[2]
        intersection = world_pt1 + t * ray
        return intersection[0], intersection[1]

    def setup_mouse_dragging(self):
        """Configura os ouvintes de evento do mouse para permitir arrastar os pinos com o campo e a câmera 100% estáticos."""
        # Desativa a rotação/pan/zoom da câmera pelo mouse para manter o campo completamente estático
        self.plotter.iren.interactor.SetInteractorStyle(vtk.vtkInteractorStyleUser())

        iren = self.plotter.iren

        def on_left_press(obj, event):
            screen_x, screen_y = iren.get_event_position()
            coords = self.screen_to_field_coords(screen_x, screen_y)
            if coords is None:
                return
            x, y = coords

            # 1. Verificar se clicou no botão Excluir do menu
            if self.btn_delete_pos is not None:
                dist_d = np.hypot(x - self.btn_delete_pos[0], y - self.btn_delete_pos[1])
                if dist_d <= 1.5:
                    if self.selected_player_id in self.players[self.selected_team]:
                        del self.players[self.selected_team][self.selected_player_id]
                    self.selected_player_id = None
                    self.menu_active = False
                    self.active_mode = None
                    self.is_dragging = False
                    self.render_players()
                    return

            # 2. Verificar se clicou no botão Movimentar do menu
            if self.btn_move_pos is not None:
                dist_m = np.hypot(x - self.btn_move_pos[0], y - self.btn_move_pos[1])
                if dist_m <= 1.5:
                    self.active_mode = "MOVE"
                    self.is_dragging = True
                    self.render_players()
                    return

            # 3. Verificar se clicou em um jogador existente (para selecionar e arrastar)
            clicked_player = self._find_nearest_player(x, y, threshold=2.5)
            if clicked_player:
                self.selected_team, self.selected_player_id = clicked_player
                self.menu_active = True
                self.active_mode = "MOVE"
                self.is_dragging = True
                self.render_players()
                return

            # 4. Se clicar no gramado com um pino selecionado
            if self.selected_player_id is not None and self.selected_player_id in self.players[self.selected_team]:
                self.is_dragging = True
                x_clamped = max(0.0, min(FIELD_LENGTH, x))
                y_clamped = max(0.0, min(FIELD_WIDTH, y))
                self.players[self.selected_team][self.selected_player_id]["x"] = x_clamped
                self.players[self.selected_team][self.selected_player_id]["y"] = y_clamped
                self.render_players()

        def on_mouse_move(obj, event):
            if not self.is_dragging or self.selected_player_id is None:
                return
            if self.selected_player_id not in self.players[self.selected_team]:
                return

            screen_x, screen_y = iren.get_event_position()
            coords = self.screen_to_field_coords(screen_x, screen_y)
            if coords is not None:
                x, y = coords
                x_clamped = max(0.0, min(FIELD_LENGTH, x))
                y_clamped = max(0.0, min(FIELD_WIDTH, y))

                self.players[self.selected_team][self.selected_player_id]["x"] = x_clamped
                self.players[self.selected_team][self.selected_player_id]["y"] = y_clamped
                self.render_players()

        def on_left_release(obj, event):
            if self.is_dragging:
                self.is_dragging = False
                self.render_players()

        iren.add_observer("LeftButtonPressEvent", on_left_press)
        iren.add_observer("MouseMoveEvent", on_mouse_move)
        iren.add_observer("LeftButtonReleaseEvent", on_left_release)

    def setup_key_bindings(self):
        """Configura atalhos de teclado para alternar jogadores e times."""
        def next_player():
            self.selected_player_id = (self.selected_player_id % 11) + 1
            self.render_players()

        def switch_team():
            self.selected_team = "TeamB" if self.selected_team == "TeamA" else "TeamA"
            self.render_players()

        def select_number(num):
            if 1 <= num <= 11:
                self.selected_player_id = num
                self.render_players()

        self.plotter.add_key_event("n", next_player)
        self.plotter.add_key_event("t", switch_team)

        for i in range(1, 10):
            self.plotter.add_key_event(str(i), lambda num=i: select_number(num))

    def start(self):
        """Inicia a construção da cena 3D e abre a janela interativa."""
        self.build_field_geometry()
        self.render_players()

        self.setup_mouse_dragging()
        self.setup_key_bindings()

        # Posição inicial de Câmera Isométrica
        self.plotter.camera_position = [
            (FIELD_LENGTH / 2, -60.0, 50.0),
            (FIELD_LENGTH / 2, FIELD_WIDTH / 2, 0.0),
            (0.0, 0.0, 1.0)
        ]

        print("\n" + "=" * 60)
        print("CAMPO 3D CARREGADO COM SUCESSO!")
        print("Clique e ARRASTE qualquer pino com o mouse para movê-lo no gramado.")
        print("Use as teclas 'N' (próximo jogador) e 'T' (trocar time).")
        print("=" * 60 + "\n")

        self.plotter.show()


# -----------------------------------------------------
# EXECUÇÃO PRINCIPAL
# -----------------------------------------------------

if __name__ == "__main__":
    print("=" * 60)
    print("DIGITAL TWIN FOOTBALL - CONFIGURAÇÃO DA PARTIDA 3D")
    print("=" * 60)

    # Indicação dos Nomes dos Times
    team_a = input("Digite o nome do Time 1 (Mandante) [Padrão: Brasil]: ").strip() or "Brasil"
    team_b = input("Digite o nome do Time 2 (Visitante) [Padrão: Argentina]: ").strip() or "Argentina"

    field_app = FootballField3D(team_a_name=team_a, team_b_name=team_b)
    field_app.start()
