"""
MODEL - Gerenciamento de Dados do Campo, Times e Homografia 2D/3D.
"""
import numpy as np
import cv2

# Dimensões Oficiais FIFA (em metros)
FIELD_LENGTH = 105.0  # Eixo X (0 a 105)
FIELD_WIDTH = 68.0    # Eixo Y (0 a 68)


class PlayerModel:
    """Representa a entidade de um jogador/pino no campo."""
    def __init__(self, player_id, team_key, x, y, z=0.0):
        self.player_id = player_id
        self.team_key = team_key
        self.x = float(x)
        self.y = float(y)
        self.z = float(z)

    def set_position(self, x, y):
        """Atualiza a posição (X, Y) no campo limitando às dimensões oficiais."""
        self.x = max(0.0, min(FIELD_LENGTH, float(x)))
        self.y = max(0.0, min(FIELD_WIDTH, float(y)))


class MatchModel:
    """Gerencia o estado da partida (Times, Jogadores, Seleção e Modos)."""
    def __init__(self, team_a_name="Brasil", team_b_name="Argentina"):
        self.team_a_name = team_a_name
        self.team_b_name = team_b_name

        # Cores dos times
        self.team_a_color = "#FFD700"      # Amarelo
        self.team_b_color = "#00BFFF"      # Azul Claro
        self.team_a_secondary = "#008000"  # Verde (Goleiro)
        self.team_b_secondary = "#FFFFFF"  # Branco (Goleiro)

        # Inicializa as duas equipes com a formação tática 4-3-3
        self.players = {
            "TeamA": self._generate_default_formation(is_team_a=True),
            "TeamB": self._generate_default_formation(is_team_a=False)
        }

        # Estado do Menu e Seleção
        self.selected_team = "TeamA"
        self.selected_player_id = 1
        self.menu_active = True
        self.active_mode = None
        self.is_dragging = False

        # Posições dos botões do menu radial (calculadas pela View)
        self.btn_move_pos = None
        self.btn_delete_pos = None

        # Configuração da Calibração da Homografia 2D->3D
        self.H = self._calculate_default_homography()

    def _generate_default_formation(self, is_team_a=True):
        """Gera a escalação inicial 4-3-3 com 11 jogadores."""
        if is_team_a:
            coords = [
                (5.0, 34.0),    # 1: Goleiro
                (20.0, 10.0),   # 2: Lateral D
                (20.0, 26.0),   # 3: Zagueiro
                (20.0, 42.0),   # 4: Zagueiro
                (20.0, 58.0),   # 5: Lateral E
                (35.0, 18.0),   # 6: Volante
                (35.0, 34.0),   # 7: Meia
                (35.0, 50.0),   # 8: Meia
                (48.0, 12.0),   # 9: Ponta D
                (48.0, 34.0),   # 10: Centroavante
                (48.0, 56.0),   # 11: Ponta E
            ]
            team_key = "TeamA"
        else:
            coords = [
                (100.0, 34.0),  # 1: Goleiro
                (85.0, 58.0),   # 2: Lateral E
                (85.0, 42.0),   # 3: Zagueiro
                (85.0, 26.0),   # 4: Zagueiro
                (85.0, 10.0),   # 5: Lateral D
                (70.0, 50.0),   # 6: Volante
                (70.0, 34.0),   # 7: Meia
                (70.0, 18.0),   # 8: Meia
                (57.0, 56.0),   # 9: Ponta E
                (57.0, 34.0),   # 10: Centroavante
                (57.0, 12.0),   # 11: Ponta D
            ]
            team_key = "TeamB"

        return {num: PlayerModel(num, team_key, x, y) for num, (x, y) in enumerate(coords, start=1)}

    def get_selected_player(self):
        """Retorna o objeto do jogador atualmente selecionado."""
        if self.selected_player_id in self.players.get(self.selected_team, {}):
            return self.players[self.selected_team][self.selected_player_id]
        return None

    def find_nearest_player(self, x, y, threshold=2.5):
        """Busca o jogador mais próximo de uma coordenada (X, Y)."""
        for team_key in ["TeamA", "TeamB"]:
            for pid, player in self.players[team_key].items():
                dist = np.hypot(player.x - x, player.y - y)
                if dist <= threshold:
                    return team_key, pid
        return None

    def delete_selected_player(self):
        """Remove o jogador selecionado da partida."""
        if self.selected_player_id in self.players[self.selected_team]:
            del self.players[self.selected_team][self.selected_player_id]
            self.selected_player_id = None
            self.menu_active = False
            self.active_mode = None

    def _calculate_default_homography(self):
        """Calcula matriz de homografia padrão (pixel de vídeo -> metros do campo)."""
        image_points = np.array([
            [120, 50], [1160, 60], [1120, 650], [150, 660]
        ], dtype=np.float32)
        field_points = np.array([
            [0, 0], [FIELD_LENGTH, 0], [FIELD_LENGTH, FIELD_WIDTH], [0, FIELD_WIDTH]
        ], dtype=np.float32)
        H, _ = cv2.findHomography(image_points, field_points)
        return H

    def pixel_to_field_coords(self, px, py):
        """Converte ponto em pixel da transmissão de vídeo para metros no campo 3D."""
        ponto = np.array([[[px, py]]], dtype=np.float32)
        resultado = cv2.perspectiveTransform(ponto, self.H)
        return resultado[0][0][0], resultado[0][0][1]
