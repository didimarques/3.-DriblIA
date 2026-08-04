"""
VIEW - Construção Gráfica da Cena 3D, Interface HUD e Malhas Geométricas com PyVista/VTK.
"""
import numpy as np
import pyvista as pv
from models.match_model import FIELD_LENGTH, FIELD_WIDTH


class Field3DView:
    """Gerencia a renderização gráfica 3D do gramado, linhas, traves, pinos e HUD."""
    LINE_THICKNESS = 0.12

    def __init__(self, window_title="Digital Twin Football 3D"):
        self.plotter = pv.Plotter(window_size=[1280, 720], title=window_title)
        self.plotter.set_background("#0B131F")

        # Câmera estática travada na visão tática 3D
        self.fixed_camera_pos = [
            (FIELD_LENGTH / 2, -55.0, 55.0),
            (FIELD_LENGTH / 2, FIELD_WIDTH / 2, 0.0),
            (0.0, 0.0, 1.0)
        ]
        self.lock_camera_position()

    def lock_camera_position(self):
        """Trava rigidamente os parâmetros da câmera (posição, ponto focal e vetor UP) contra qualquer movimentação do VTK."""
        cam = self.plotter.camera
        is_locked = False

        def enforce_camera_lock(obj, event):
            nonlocal is_locked
            if is_locked:
                return
            is_locked = True
            cam.SetPosition(FIELD_LENGTH / 2, -55.0, 55.0)
            cam.SetFocalPoint(FIELD_LENGTH / 2, FIELD_WIDTH / 2, 0.0)
            cam.SetViewUp(0.0, 0.0, 1.0)
            is_locked = False

        cam.AddObserver("ModifiedEvent", enforce_camera_lock)

    def build_field_geometry(self):
        """Desenha a estrutura física do campo 3D (gramado, linhas e traves)."""
        margin = 5.0
        pitch_ground = pv.Plane(
            center=(FIELD_LENGTH / 2, FIELD_WIDTH / 2, -0.01),
            direction=(0, 0, 1),
            i_size=FIELD_LENGTH + 2 * margin,
            j_size=FIELD_WIDTH + 2 * margin
        )
        self.plotter.add_mesh(pitch_ground, color="#1E5C22", ambient=0.3, diffuse=0.8, name="Gramado")

        # Listras do gramado
        num_stripes = 15
        stripe_width = FIELD_LENGTH / num_stripes
        for i in range(num_stripes):
            if i % 2 == 0:
                stripe = pv.Plane(
                    center=(i * stripe_width + stripe_width / 2, FIELD_WIDTH / 2, -0.005),
                    direction=(0, 0, 1),
                    i_size=stripe_width,
                    j_size=FIELD_WIDTH
                )
                self.plotter.add_mesh(stripe, color="#256D2A", ambient=0.3, diffuse=0.8, name=f"Stripe_{i}")

        # Linhas do campo
        line_color = "#FFFFFF"
        z_line = 0.01

        def add_line(p1, p2, name):
            tube = pv.Line(p1, p2).tube(radius=self.LINE_THICKNESS / 2)
            self.plotter.add_mesh(tube, color=line_color, ambient=0.5, name=name)

        def add_circle(center, radius, name, start_angle=0, end_angle=2*np.pi):
            angles = np.linspace(start_angle, end_angle, 60)
            pts = np.column_stack([
                center[0] + radius * np.cos(angles),
                center[1] + radius * np.sin(angles),
                np.full_like(angles, center[2])
            ])
            tube = pv.Spline(pts, 60).tube(radius=self.LINE_THICKNESS / 2)
            self.plotter.add_mesh(tube, color=line_color, ambient=0.5, name=name)

        # Perímetro e Centro
        add_line([0, 0, z_line], [FIELD_LENGTH, 0, z_line], "L_Bottom")
        add_line([FIELD_LENGTH, 0, z_line], [FIELD_LENGTH, FIELD_WIDTH, z_line], "L_Right")
        add_line([FIELD_LENGTH, FIELD_WIDTH, z_line], [0, FIELD_WIDTH, z_line], "L_Top")
        add_line([0, FIELD_WIDTH, z_line], [0, 0, z_line], "L_Left")

        center_x, center_y = FIELD_LENGTH / 2, FIELD_WIDTH / 2
        add_line([center_x, 0, z_line], [center_x, FIELD_WIDTH, z_line], "L_Center")
        add_circle([center_x, center_y, z_line], 9.15, "C_Circle")
        self.plotter.add_mesh(pv.Disc(center=[center_x, center_y, z_line], inner=0, outer=0.2), color=line_color, name="C_Spot")

        # Áreas e Pênaltis
        def add_penalty_area(x_start, direction, prefix):
            y1, y2 = center_y - 20.16, center_y + 20.16
            x_end = x_start + direction * 16.5
            add_line([x_start, y1, z_line], [x_end, y1, z_line], f"{prefix}_B1")
            add_line([x_end, y1, z_line], [x_end, y2, z_line], f"{prefix}_B2")
            add_line([x_end, y2, z_line], [x_start, y2, z_line], f"{prefix}_B3")

            pen_x = x_start + direction * 11.0
            if direction == 1:
                add_circle([pen_x, center_y, z_line], 9.15, f"{prefix}_Arc", -0.92, 0.92)
            else:
                add_circle([pen_x, center_y, z_line], 9.15, f"{prefix}_Arc", np.pi - 0.92, np.pi + 0.92)

            y1_s, y2_s = center_y - 9.16, center_y + 9.16
            x_end_s = x_start + direction * 5.5
            add_line([x_start, y1_s, z_line], [x_end_s, y1_s, z_line], f"{prefix}_S1")
            add_line([x_end_s, y1_s, z_line], [x_end_s, y2_s, z_line], f"{prefix}_S2")
            add_line([x_end_s, y2_s, z_line], [x_start, y2_s, z_line], f"{prefix}_S3")

            self.plotter.add_mesh(pv.Disc(center=[pen_x, center_y, z_line], inner=0, outer=0.15), color=line_color, name=f"{prefix}_Spot")

        add_penalty_area(0, 1, "PA_Left")
        add_penalty_area(FIELD_LENGTH, -1, "PA_Right")

        # Traves 3D
        def create_goal(x_pos, direction, name_prefix):
            gw, gh, gd = 7.32, 2.44, 2.0
            yb, yt = center_y - gw / 2, center_y + gw / 2
            posts = [
                pv.Line([x_pos, yb, 0], [x_pos, yb, gh]),
                pv.Line([x_pos, yt, 0], [x_pos, yt, gh]),
                pv.Line([x_pos, yb, gh], [x_pos, yt, gh]),
                pv.Line([x_pos, yb, gh], [x_pos - direction * gd, yb, 0]),
                pv.Line([x_pos, yt, gh], [x_pos - direction * gd, yt, 0]),
                pv.Line([x_pos - direction * gd, yb, 0], [x_pos - direction * gd, yt, 0])
            ]
            for idx, p in enumerate(posts):
                self.plotter.add_mesh(p.tube(radius=0.06), color="#FFFFFF", ambient=0.6, name=f"{name_prefix}_{idx}")

        create_goal(0, 1, "Goal_Left")
        create_goal(FIELD_LENGTH, -1, "Goal_Right")

    def create_player_mesh(self):
        """Gera a malha 3D estilizada do pino de jogador."""
        height = 1.6
        radius = 0.5
        cylinder = pv.Cylinder(center=(0, 0, height / 2), direction=(0, 0, 1), radius=radius, height=height)
        head = pv.Sphere(radius=0.4, center=(0, 0, height + 0.2))
        return cylinder.merge(head)

    def render_match_state(self, match_model):
        """Lê o estado do MatchModel e renderiza pinos, seleção e menu radial."""
        # Limpar atores de pinos que foram eventualmente deletados
        for team_key in ["TeamA", "TeamB"]:
            color = match_model.team_a_color if team_key == "TeamA" else match_model.team_b_color
            sec_color = match_model.team_a_secondary if team_key == "TeamA" else match_model.team_b_secondary

            # Remover pinos não mais existentes
            for pid in list(range(1, 12)):
                if pid not in match_model.players[team_key]:
                    self.plotter.remove_actor(f"Player_{team_key}_{pid}")
                    self.plotter.remove_actor(f"Ring_{team_key}_{pid}")

            # Renderizar pinos existentes
            for player_id, player in match_model.players[team_key].items():
                actor_name = f"Player_{team_key}_{player_id}"
                selection_ring_name = f"Ring_{team_key}_{player_id}"

                is_selected = (team_key == match_model.selected_team and player_id == match_model.selected_player_id)

                pin_mesh = self.create_player_mesh()
                pin_mesh.translate((player.x, player.y, player.z), inplace=True)

                player_color = sec_color if player_id == 1 else color
                self.plotter.add_mesh(
                    pin_mesh,
                    color=player_color,
                    ambient=0.4,
                    specular=0.6,
                    name=actor_name
                )

                if is_selected:
                    ring = pv.Disc(center=(player.x, player.y, 0.02), inner=0.7, outer=1.1)
                    self.plotter.add_mesh(ring, color="#FF0055", ambient=0.9, name=selection_ring_name)

                    beam = pv.Cylinder(center=(player.x, player.y, 2.5), direction=(0, 0, 1), radius=0.08, height=5.0)
                    self.plotter.add_mesh(beam, color="#FF0055", opacity=0.5, name="SelectionBeam")
                else:
                    self.plotter.remove_actor(selection_ring_name)

        self.render_action_menu(match_model)
        self.update_hud_text(match_model)
        self.plotter.camera_position = self.fixed_camera_pos

    def render_action_menu(self, match_model):
        """Desenha o arco de ações (Movimentar e Excluir) ao redor do pino selecionado."""
        for actor in ["Menu_Arc", "Menu_Btn_Move", "Menu_Btn_Delete", "Menu_Labels"]:
            self.plotter.remove_actor(actor)

        match_model.btn_move_pos = None
        match_model.btn_delete_pos = None

        selected_player = match_model.get_selected_player()
        if not match_model.menu_active or selected_player is None:
            return

        px, py = selected_player.x, selected_player.y
        radius = 3.5

        # Arco em volta do pino
        angles = np.linspace(np.radians(20), np.radians(160), 40)
        arc_pts = np.column_stack([
            px + radius * np.cos(angles),
            py + radius * np.sin(angles),
            np.full_like(angles, 0.05)
        ])
        arc_spline = pv.Spline(arc_pts, 40).tube(radius=0.08)
        self.plotter.add_mesh(arc_spline, color="#38BDF8", ambient=0.8, opacity=0.85, name="Menu_Arc")

        # Botão Movimentar (55°)
        ang_m = np.radians(55)
        mx, my = px + radius * np.cos(ang_m), py + radius * np.sin(ang_m)
        match_model.btn_move_pos = (mx, my)

        move_color = "#00E676" if match_model.active_mode == "MOVE" else "#00C853"
        btn_move_disc = pv.Disc(center=(mx, my, 0.06), inner=0, outer=0.9)
        self.plotter.add_mesh(btn_move_disc, color=move_color, ambient=0.9, specular=0.5, name="Menu_Btn_Move")

        # Botão Excluir (125°)
        ang_d = np.radians(125)
        dx, dy = px + radius * np.cos(ang_d), py + radius * np.sin(ang_d)
        match_model.btn_delete_pos = (dx, dy)

        btn_delete_disc = pv.Disc(center=(dx, dy, 0.06), inner=0, outer=0.9)
        self.plotter.add_mesh(btn_delete_disc, color="#FF1744", ambient=0.9, specular=0.5, name="Menu_Btn_Delete")

        # Rótulos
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

    def update_hud_text(self, match_model):
        """Atualiza a caixa informativa com estatísticas e instruções."""
        active_team_name = match_model.team_a_name if match_model.selected_team == "TeamA" else match_model.team_b_name
        selected_player = match_model.get_selected_player()

        if selected_player:
            pos_str = f"X = {selected_player.x:.2f} m | Y = {selected_player.y:.2f} m"
            player_str = f"SELECIONADO: {active_team_name} - Camisa #{selected_player.player_id}"
        else:
            pos_str = "Nenhum pino selecionado"
            player_str = f"TIME ATIVO: {active_team_name}"

        mode_str = " [MODO ATIVO: MOVIMENTAR EM QUALQUER DIREÇÃO]" if match_model.active_mode == "MOVE" else ""

        info_text = (
            f"=== DIGITAL TWIN FOOTBALL 3D (MVC) ===\n"
            f"Partida: {match_model.team_a_name} (Amarelo) vs {match_model.team_b_name} (Azul)\n"
            f"----------------------------------------\n"
            f"{player_str}{mode_str}\n"
            f"Posição 3D : {pos_str}\n"
            f"----------------------------------------\n"
            f"[ CONTROLES INTERATIVOS ]\n"
            f"* Clique e ARRASTE qualquer pino com o mouse para movê-lo no gramado.\n"
            f"* Arco de Opções em volta do pino selecionado:\n"
            f"   - [Movimentar] : Arraste em qualquer direção.\n"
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

    def screen_to_field_coords(self, screen_x, screen_y):
        """Raycasting do mouse (pixel da janela) para o plano Z=0 do gramado."""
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
