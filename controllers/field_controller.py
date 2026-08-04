"""
CONTROLLER - Regras de Negócio, Eventos do Mouse e Teclado.
"""
import numpy as np
import vtk
from models.match_model import FIELD_LENGTH, FIELD_WIDTH


class FieldController:
    """Intercala os eventos da View com as atualizações de estado do MatchModel."""
    def __init__(self, model, view):
        self.model = model
        self.view = view

    def setup_interactions(self):
        """Inicializa interações de mouse e atalhos de teclado."""
        self._setup_mouse_dragging()
        self._setup_key_bindings()

    def _setup_mouse_dragging(self):
        """Desativa a rotação/pan/zoom da câmera do VTK e atribui controle total ao movimento dos pinos."""
        iren = self.view.plotter.iren

        def apply_user_style(*args):
            if iren and iren.interactor:
                iren.interactor.SetInteractorStyle(vtk.vtkInteractorStyleUser())

        apply_user_style()
        iren.add_observer("InitializeEvent", apply_user_style)

        def on_left_press(obj, event):
            screen_x, screen_y = iren.get_event_position()
            coords = self.view.screen_to_field_coords(screen_x, screen_y)
            if coords is None:
                return
            x, y = coords

            # 1. Clique no Botão Excluir
            if self.model.btn_delete_pos is not None:
                dist_d = np.hypot(x - self.model.btn_delete_pos[0], y - self.model.btn_delete_pos[1])
                if dist_d <= 1.5:
                    self.model.delete_selected_player()
                    self.model.is_dragging = False
                    self.view.render_match_state(self.model)
                    return

            # 2. Clique no Botão Movimentar
            if self.model.btn_move_pos is not None:
                dist_m = np.hypot(x - self.model.btn_move_pos[0], y - self.model.btn_move_pos[1])
                if dist_m <= 1.5:
                    self.model.active_mode = "MOVE"
                    self.model.is_dragging = True
                    self.view.render_match_state(self.model)
                    return

            # 3. Clique em um Jogador Existente
            clicked_player = self.model.find_nearest_player(x, y, threshold=2.5)
            if clicked_player:
                self.model.selected_team, self.model.selected_player_id = clicked_player
                self.model.menu_active = True
                self.model.active_mode = "MOVE"
                self.model.is_dragging = True
                self.view.render_match_state(self.model)
                return

            # 4. Clique no Gramado com Pino Selecionado
            selected_player = self.model.get_selected_player()
            if selected_player:
                self.model.is_dragging = True
                selected_player.set_position(x, y)
                self.view.render_match_state(self.model)

        def on_mouse_move(obj, event):
            if not self.model.is_dragging:
                return
            selected_player = self.model.get_selected_player()
            if not selected_player:
                return

            screen_x, screen_y = iren.get_event_position()
            coords = self.view.screen_to_field_coords(screen_x, screen_y)
            if coords is not None:
                x, y = coords
                selected_player.set_position(x, y)
                self.view.render_match_state(self.model)

        def on_left_release(obj, event):
            if self.model.is_dragging:
                self.model.is_dragging = False
                self.view.render_match_state(self.model)

        iren.add_observer("LeftButtonPressEvent", on_left_press)
        iren.add_observer("MouseMoveEvent", on_mouse_move)
        iren.add_observer("LeftButtonReleaseEvent", on_left_release)

    def _setup_key_bindings(self):
        """Atalhos de teclado para controle tático."""
        plotter = self.view.plotter

        def next_player():
            self.model.selected_player_id = (self.model.selected_player_id % 11) + 1
            self.view.render_match_state(self.model)

        def switch_team():
            self.model.selected_team = "TeamB" if self.model.selected_team == "TeamA" else "TeamA"
            self.view.render_match_state(self.model)

        def select_number(num):
            if 1 <= num <= 11:
                self.model.selected_player_id = num
                self.view.render_match_state(self.model)

        plotter.add_key_event("n", next_player)
        plotter.add_key_event("t", switch_team)

        for i in range(1, 10):
            plotter.add_key_event(str(i), lambda num=i: select_number(num))

    def start(self):
        """Inicializa e exibe a aplicação 3D."""
        self.view.build_field_geometry()
        self.view.render_match_state(self.model)
        self.setup_interactions()

        print("\n" + "=" * 60)
        print("DIGITAL TWIN FOOTBALL 3D - INICIADO (ARQUITETURA MVC)")
        print("Clique e ARRASTE qualquer pino com o mouse para movê-lo no gramado.")
        print("Use as teclas 'N' (próximo jogador) e 'T' (trocar time).")
        print("=" * 60 + "\n")

        self.view.plotter.show()
