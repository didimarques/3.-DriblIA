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
